import jwt
import requests
from utility.config import JWT_SECRET_KEY, USER_SERVICE_URL

def extract_username_from_jwt(token: str) -> str:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=["HS256"])
        return payload.get("sub", "")  # 'sub' is the subject (username)
    except:
        return ""

def validate_jwt(token: str) -> bool:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=["HS256"])
        # Optionally validate issuer
        if payload.get("iss") != "MyApp":
            return False
        return True
    except:
        return False

def fetch_user_info_from_backend(username: str, jwt_token: str) -> dict:
    try:
        headers = {"Authorization": f"Bearer {jwt_token}"}
        response = requests.get(f"{USER_SERVICE_URL}/users/username/{username}", headers=headers)
        response.raise_for_status()
        user_data = response.json()
        # Map backend UserDTO to expected format
        return {
            "user_id": user_data.get("username", ""),  # Use username as user_id
            "username": user_data.get("username", ""),
            "email": user_data.get("email", ""),
            "role": user_data.get("role", ""),
            "id": user_data.get("id", "")  # Keep actual DB id for reference
        }
    except:
        return {}

def is_user_authenticated(token: str) -> bool:
    """Check if user is authenticated with valid JWT"""
    return bool(token and validate_jwt(token))

def get_guest_user_info() -> dict:
    """Return guest user info for unauthenticated users"""
    return {
        "user_id": "guest",
        "username": "guest",
        "role": "guest",
        "is_authenticated": False
    }

def extract_user_info_from_jwt(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=["HS256"])
        username = payload.get("sub", "")
        
        # Fetch complete user info from backend
        user_info = fetch_user_info_from_backend(username, token)
        if user_info:
            user_info["is_authenticated"] = True
            return user_info
        
        # Fallback to JWT claims if backend call fails
        return {
            "username": username,
            "user_id": username,
            "role": payload.get("role", ""),
            "issuer": payload.get("iss", ""),
            "is_authenticated": True
        }
    except:
        return get_guest_user_info()