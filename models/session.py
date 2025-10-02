from datetime import datetime
from bson import ObjectId
from config import sessions_collection
import pymongo.errors
import logging

logger = logging.getLogger(__name__)

class Session:
    def __init__(self, user_id, messages=None, session_id=None, created_at=None):
        self.session_id = session_id or str(ObjectId())
        self.user_id = user_id
        self.messages = messages or []
        self.created_at = created_at or datetime.utcnow()
    
    def add_message(self, role, content, sources=None):
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow(),
            "sources": sources or []
        }
        self.messages.append(message)
    
    def save(self):
        if sessions_collection is None:
            return
            
        session_data = {
            "_id": self.session_id,
            "user_id": self.user_id,
            "messages": self.messages,
            "created_at": self.created_at,
            "updated_at": datetime.utcnow()
        }
        try:
            sessions_collection.replace_one(
                {"_id": self.session_id}, 
                session_data, 
                upsert=True
            )
        except pymongo.errors.PyMongoError as e:
            logger.error(f"Database error saving session: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error saving session: {str(e)}")
    
    @staticmethod
    def find_by_user(user_id, limit=10):
        if sessions_collection is None:
            return []
            
        try:
            sessions = sessions_collection.find(
                {"user_id": user_id}
            ).sort("updated_at", -1).limit(limit)
            
            return [
                session(
                    session_id=conv["_id"],
                    user_id=conv["user_id"],
                    messages=conv["messages"],
                    created_at=conv["created_at"]
                ) for conv in sessions
            ]
        except pymongo.errors.PyMongoError as e:
            logger.error(f"Database error finding sessions: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error finding sessions: {str(e)}")
            return []
    
    @staticmethod
    def find_by_id(session_id):
        if sessions_collection is None:
            return None
            
        try:
            conv_data = sessions_collection.find_one({"_id": session_id})
            if conv_data:
                return session(
                    session_id=conv_data["_id"],
                    user_id=conv_data["user_id"],
                    messages=conv_data["messages"],
                    created_at=conv_data["created_at"]
                )
        except pymongo.errors.PyMongoError as e:
            logger.error(f"Database error finding session: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error finding session: {str(e)}")
        return None
    
    def delete(self):
        if sessions_collection is not None:
            try:
                sessions_collection.delete_one({"_id": self.session_id})
            except pymongo.errors.PyMongoError as e:
                logger.error(f"Database error deleting session: {str(e)}")
                raise RuntimeError("Failed to delete session")
            except Exception as e:
                logger.error(f"Unexpected error deleting session: {str(e)}")
                raise RuntimeError("Failed to delete session")