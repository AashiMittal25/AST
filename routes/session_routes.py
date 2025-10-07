from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from pydantic import BaseModel
from repos.graph import graph
from utility.config import kb_collection
from utility.auth_util import extract_user_info_from_jwt, validate_jwt, is_user_authenticated, get_guest_user_info
from utility.faq_loader import search_faqs
from models.session import Session
import uuid

router = APIRouter()

class ChatQuery(BaseModel):
    query: str
    session_id: Optional[str] = None


async def process_query(user_id, query, session_id):
    # Prepare the state for LangGraph
    state = {
        "configurable": {"thread_id": session_id},
        "messages": [{"type": "human", "content": query}],
        "user_id": user_id
    }
    # Run the async graph
    result = await async_graph.ainvoke(state)
    # Extract answer and sources
    answer = ""
    sources = []
    for msg in result["messages"]:
        if msg.type == "ai":
            answer = msg.content
        if msg.type == "tool":
            sources.extend(getattr(msg, "artifact", []))
    return {"answer": answer, "sources": sources}

@router.post("/api/chat/query")
async def chat_query(
    query_data: ChatQuery,
    authorization: str = Header(None)
):
    """
    Handles a chat query from the user, processes it through the RAG pipeline,
    and returns the answer and sources. If no session_id is provided, a new session is created.
    """
    try:
        # Validate query
        if not query_data.query or not query_data.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty.")

        # Extract JWT token and handle guest users
        jwt_token = authorization.replace("Bearer ", "") if authorization else ""
        
        if is_user_authenticated(jwt_token):
            user_info = extract_user_info_from_jwt(jwt_token)
        else:
            # Guest user - allow access with limited functionality
            user_info = get_guest_user_info()
            jwt_token = ""  # Clear invalid token
        
        # Get or create session (handle guest users)
        if query_data.session_id:
            if user_info["is_authenticated"]:
                session_obj = Session.find_by_id(query_data.session_id)
                if not session_obj or session_obj.user_id != user_info["user_id"]:
                    raise HTTPException(status_code=404, detail="session not found")
            else:
                # Guest session - use provided session_id or create temporary one
                session_id = query_data.session_id
        else:
            if user_info["is_authenticated"]:
                session_obj = Session(user_info["user_id"])
                session_obj.save()
            else:
                # Create temporary session for guest
                session_id = f"guest_{str(uuid.uuid4())[:8]}"

        # Prepare state for LangGraph RAG pipeline
        state = {
            "messages": [{"type": "human", "content": query_data.query}],
            "user_info": user_info
        }
        # Handle session ID for both authenticated and guest users
        thread_id = session_obj.session_id if user_info["is_authenticated"] else session_id
        
        config = {
            "configurable": {
                "thread_id": thread_id,
                "jwt_token": jwt_token
            }
        }
        
        # Check if user has any documents
        doc_count = kb_collection.count_documents({"user_id": user_info["user_id"]}) if kb_collection is not None else 0
        print(f"USER HAS {doc_count} DOCUMENT CHUNKS IN KB")
        
        # Check what's actually in the database
        if kb_collection is not None:
            sample_doc = kb_collection.find_one({"user_id": user_info["user_id"]})
            if sample_doc:
                print(f"SAMPLE DOCUMENT KEYS: {list(sample_doc.keys())}")
                print(f"HAS EMBEDDING: {'embedding' in sample_doc}")
                if 'content' in sample_doc:
                    print(f"CONTENT PREVIEW: {sample_doc['content'][:100]}...")
        
        print("STATE SENT TO LANGGRAPH:", state)
        print("CONFIG SENT TO LANGGRAPH:", config)
        # Run the async graph (RAG pipeline)
        result = await graph.ainvoke(state, config)
        print("RESULT FROM LANGGRAPH:", result)

        # Extract answer and sources
        answer = ""
        raw_sources = []
        for msg in result["messages"]:
            if msg.type == "ai":
                answer = msg.content
            if msg.type == "tool":
                artifact = getattr(msg, "artifact", [])
                if artifact:
                    raw_sources.extend(artifact)
        
        # Simplify sources to just document names
        sources = []
        for source in raw_sources:
            if hasattr(source, 'metadata'):
                # Document object
                doc_name = source.metadata.get("document_name", "Unknown")
            elif isinstance(source, dict) and 'metadata' in source:
                # Dict object
                doc_name = source['metadata'].get("document_name", "Unknown")
            else:
                doc_name = "Unknown"
            sources.append(doc_name)
        sources = list(set(sources))  # Remove duplicates
        
        print(f"EXTRACTED ANSWER: {answer}")

        # Save the session messages (only for authenticated users)
        if user_info["is_authenticated"]:
            session_obj.add_message('user', query_data.query)
            session_obj.add_message('assistant', answer, sources)
            session_obj.save()
            return_session_id = session_obj.session_id
        else:
            return_session_id = session_id

        return {
            "answer": answer,
            "sources": sources,
            "session_id": return_session_id
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

@router.post("/api/chat/sessions/new")
async def create_session(authorization: str = Header(None)):
    try:
        jwt_token = authorization.replace("Bearer ", "") if authorization else ""
        
        if is_user_authenticated(jwt_token):
            user_info = extract_user_info_from_jwt(jwt_token)
            session_obj = Session(user_info["user_id"])
            session_obj.save()
            return {
                "session_id": session_obj.session_id,
                "message": "New session created"
            }
        else:
            # Guest session
            guest_session_id = f"guest_{str(uuid.uuid4())[:8]}"
            return {
                "session_id": guest_session_id,
                "message": "Guest session created"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/chat/sessions")
async def get_sessions(authorization: str = Header(None)):
    try:
        jwt_token = authorization.replace("Bearer ", "") if authorization else ""
        if not is_user_authenticated(jwt_token):
            raise HTTPException(status_code=401, detail="Login required to access session history")
        
        user_info = extract_user_info_from_jwt(jwt_token)
        sessions = Session.find_by_user(user_info["user_id"])
        return {
            "sessions": [
                {
                    "id": conv.session_id,
                    "session_id": conv.session_id,
                    "created_at": conv.created_at.isoformat(),
                    "message_count": len(conv.messages),
                    "last_message": conv.messages[-1]['content'][:50] + '...' if conv.messages and len(conv.messages) > 0 else 'New session'
                }
                for conv in sessions
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/api/chat/sessions/{session_id}")
async def get_session(session_id: str, authorization: str = Header(None)):
    try:
        # Validate session ID format
        if not session_id.replace('-', '').replace('_', '').isalnum():
            raise HTTPException(status_code=400, detail="Invalid session ID format")
        
        jwt_token = authorization.replace("Bearer ", "") if authorization else ""
        
        # Guest sessions don't have persistent storage
        if session_id.startswith("guest_"):
            raise HTTPException(status_code=404, detail="Guest sessions are not stored")
        
        if not is_user_authenticated(jwt_token):
            raise HTTPException(status_code=401, detail="Login required to access session history")
        
        user_info = extract_user_info_from_jwt(jwt_token)
        session_obj = Session.find_by_id(session_id)
        if not session_obj or session_obj.user_id != user_info["user_id"]:
            raise HTTPException(status_code=404, detail="session not found")
        
        return {
            "session": {
                "id": session_obj.session_id,
                "messages": session_obj.messages,
                "created_at": session_obj.created_at.isoformat()
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/api/chat/sessions/{session_id}")
async def delete_session(session_id: str, authorization: str = Header(None)):
    try:
        # Validate session ID format
        if not session_id.replace('-', '').replace('_', '').isalnum():
            raise HTTPException(status_code=400, detail="Invalid session ID format")
        
        # Guest sessions don't need deletion
        if session_id.startswith("guest_"):
            return {"message": "Guest session cleared"}
        
        jwt_token = authorization.replace("Bearer ", "") if authorization else ""
        if not is_user_authenticated(jwt_token):
            raise HTTPException(status_code=401, detail="Login required to delete sessions")
        
        user_info = extract_user_info_from_jwt(jwt_token)
        print(f"Attempting to delete session: {session_id} for user: {user_info['user_id']}")
        
        session_obj = Session.find_by_id(session_id)
        if not session_obj or session_obj.user_id != user_info["user_id"]:
            raise HTTPException(status_code=404, detail="session not found")
        
        print(f"Found session, proceeding with deletion")
        
        # Delete from session collection
        session_obj.delete()
        print(f"session deleted from main collection")
        
        # Delete LangGraph checkpoint
        from utility.config import aclient
        if aclient is not None:
            try:
                async def delete_checkpoint():
                    checkpoints_collection = aclient["rag_checkpointer"]["checkpoints"]
                    result = await checkpoints_collection.delete_many({"thread_id": session_id})
                    print(f"Checkpoint deletion result: {result.deleted_count} documents deleted")
                
                await delete_checkpoint()
            except Exception as checkpoint_error:
                print(f"Error deleting checkpoint: {checkpoint_error}")
        
        return {"message": "session deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Delete session error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
