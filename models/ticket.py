from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TicketType(str, Enum):
    BUG = "bug"
    FEATURE = "feature"
    SUPPORT = "support"
    OTHER = "other"


class TicketStatus(str, Enum):
    PENDING = "pending"
    ANALYSED = "analysed"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


class Ticket(BaseModel):
    id: Optional[int] = None
    ticket_ref: str
    title: str
    description: str = ""
    type: TicketType = TicketType.OTHER
    status: TicketStatus = TicketStatus.PENDING
    analysis_notes: str = ""
    resolution: str = ""
    tags: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    analysed_at: Optional[datetime] = None
