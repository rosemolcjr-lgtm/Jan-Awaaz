from typing import Optional

from pydantic import BaseModel, Field


class ComplaintRequest(BaseModel):
    citizen_name: str = Field(..., example="Ananya R.")
    description: str = Field(..., example="Huge pothole right outside the Government Primary School gate.")
    latitude: float = Field(..., example=17.4486)
    longitude: float = Field(..., example=78.3908)


class TicketResponse(BaseModel):
    ticket_id: str
    citizen_name: str
    description: str
    latitude: float
    longitude: float
    department: str
    sub_category: str
    priority: str
    priority_reason: str
    estimated_sla_hours: int
    clean_summary: str
    is_duplicate: bool
    duplicate_of: Optional[str] = None
    routed_to_unit: str