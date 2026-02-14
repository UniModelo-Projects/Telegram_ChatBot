from typing import Dict
from datetime import datetime

# In-memory session store
user_sessions: Dict[int, dict] = {}


def create_empty_session() -> dict:
    return {
        "data": {
            "fecha": None,
            "hora": None,
            "titulo": None,
            "personas": None,
        },
        "awaiting_confirmation": False,
        "history": [],
        "created_at": datetime.utcnow(),
        "last_updated_fields": [],
    }


def get_session(user_id: int) -> dict:
    if user_id not in user_sessions:
        user_sessions[user_id] = create_empty_session()
    return user_sessions[user_id]


def update_data(user_id: int, new_data: dict):
    session = get_session(user_id)
    session["last_updated_fields"] = []  # Reset it first
    for key, value in new_data.items():
        if value is not None:
            # Check if the value is actually different from the one in the session
            if session["data"].get(key) != value:
                session["data"][key] = value
                session["last_updated_fields"].append(key)


def set_confirmation(user_id: int, value: bool):
    session = get_session(user_id)
    session["awaiting_confirmation"] = value


def add_to_history(user_id: int, role: str, message: str):
    session = get_session(user_id)
    session["history"].append({
        "role": role,
        "content": message
    })
    # Keep the last 10 messages
    session["history"] = session["history"][-10:]


def reset_session(user_id: int):
    user_sessions[user_id] = create_empty_session()
