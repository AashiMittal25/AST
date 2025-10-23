import uuid
from datetime import datetime
from utility.config import sessions_collection

class Session:
    def __init__(self, user_id: str, session_id: str = None):
        self.session_id = session_id or str(uuid.uuid4())
        self.user_id = user_id
        self.messages = []
        self.created_at = datetime.utcnow()
    
    def add_message(self, role: str, content: str, sources: list = None):
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow(),
            "sources": sources or []
        }
        self.messages.append(message)
    
    def save(self):
        if sessions_collection is not None:
            sessions_collection.update_one(
                {"session_id": self.session_id},
                {"$set": self.to_dict()},
                upsert=True
            )
    
    def delete(self):
        if sessions_collection is not None:
            sessions_collection.delete_one({"session_id": self.session_id})
    
    def to_dict(self):
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "messages": self.messages,
            "created_at": self.created_at
        }
    
    @classmethod
    def find_by_id(cls, session_id: str):
        if sessions_collection is None:
            return None
        data = sessions_collection.find_one({"session_id": session_id})
        if data:
            session = cls(data["user_id"], data["session_id"])
            session.messages = data.get("messages", [])
            session.created_at = data.get("created_at", datetime.utcnow())
            return session
        return None
    
    @classmethod
    def find_by_user(cls, user_id: str):
        if sessions_collection is None:
            return []
        sessions = []
        for data in sessions_collection.find({"user_id": user_id}):
            session = cls(data["user_id"], data["session_id"])
            session.messages = data.get("messages", [])
            session.created_at = data.get("created_at", datetime.utcnow())
            sessions.append(session)
        return sessions