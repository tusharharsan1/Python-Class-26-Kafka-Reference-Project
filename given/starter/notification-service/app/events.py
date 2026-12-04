from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class UserRegistered(BaseModel):
    """Our own copy of the event. The two services share no code, only the shape of the JSON."""
    event_id: UUID
    occurred_at: datetime
    user_id: int
    email: str
