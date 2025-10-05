from fastapi import APIRouter, HTTPException, Query, Header
from repos.graph import async_memory
from utility.auth_util import validate_jwt, extract_user_info_from_jwt
from utility.config import aclient

router = APIRouter()

@router.get("/latest")
async def get_latest_checkpoint(session_id: str = Query(...), authorization: str = Header(None)):
    """Returns the Latest Checkpoint with session_id"""
    print(f"Raw authorization header: {authorization}")
    jwt_token = authorization.replace("Bearer ", "") if authorization else ""
    print(f"Extracted token: {jwt_token[:20] if jwt_token else 'None'}...")
    is_valid = validate_jwt(jwt_token)
    print(f"Token validation result: {is_valid}")
    if not is_valid:
        raise HTTPException(status_code=401, detail="Invalid or missing JWT token")
    try:
        config = {"configurable": {"thread_id": session_id}}
        checkpoint = await async_memory.aget(config)
        return checkpoint
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/messages")
async def get_filtered_messages(session_id: str = Query(...), authorization: str = Header(None)):
    """Get Filtered Messages"""
    jwt_token = authorization.replace("Bearer ", "") if authorization else ""
    if not validate_jwt(jwt_token):
        raise HTTPException(status_code=401, detail="Invalid or missing JWT token")
    try:
        config = {"configurable": {"thread_id": session_id}}
        checkpoint = await async_memory.aget(config)
        if checkpoint and "channel_values" in checkpoint:
            messages = checkpoint["channel_values"].get("messages", [])
            return {"messages": messages}
        return {"messages": []}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/checkpoint-structure")
async def get_checkpoint_structure(session_id: str = Query(...), authorization: str = Header(None)):
    """Get raw checkpoint data from LangGraph checkpointer."""
    jwt_token = authorization.replace("Bearer ", "") if authorization else ""
    if not validate_jwt(jwt_token):
        raise HTTPException(status_code=401, detail="Invalid or missing JWT token")
    config = {"configurable": {"thread_id": session_id}}
    
    try:
        if async_memory:
            async for checkpoint_tuple in async_memory.alist(config):
                if checkpoint_tuple is None:
                    continue
                checkpoint_data = checkpoint_tuple[1]
                return checkpoint_data
                
        return {"error": "No checkpoint data found"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/session/{session_id}")
async def delete_by_session_id(session_id: str, authorization: str = Header(None)):
    jwt_token = authorization.replace("Bearer ", "") if authorization else ""
    if not validate_jwt(jwt_token):
        raise HTTPException(status_code=401, detail="Invalid or missing JWT token")
    try:
        db = aclient["multiagent_checkpointer"]
        checkpoints_collection = db["checkpoints_aio"]
        writes_collection = db["checkpoints_write_aio"]

        filter_query = {"thread_id": session_id}

        delete_checkpoints_result = await checkpoints_collection.delete_many(filter_query)
        delete_writes_result = await writes_collection.delete_many(filter_query)

        return {
            "message": f"Session {session_id} deleted successfully",
            "deleted_checkpoints": delete_checkpoints_result.deleted_count,
            "deleted_writes": delete_writes_result.deleted_count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))