from typing import Dict
from models.session import Session

# In-memory storage for MVP
sessions_db: Dict[str, Session] = {}

def get_session(session_id: str) -> Session | None:
    return sessions_db.get(session_id)

def create_session(session: Session) -> Session:
    sessions_db[session.id] = session
    return session
