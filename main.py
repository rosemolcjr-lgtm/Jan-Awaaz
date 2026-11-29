import json
import random
from contextlib import asynccontextmanager
from pathlib import Path
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from app.schemas import ComplaintRequest, TicketResponse
from app.classifier import classify_complaint
from app.deduplicator import check_duplicate


@asynccontextmanager
async def lifespan(_app: FastAPI):
    seed_sample_data()
    yield


app = FastAPI(
    title="Civic Complaint Sorter API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

TICKETS: List[TicketResponse] = []

DEPARTMENT_UNITS = {
    "Roads & Infrastructure": "Zone-4 Engineering Wing",
    "Sanitation & Waste": "Solid Waste Management Cell",
    "Water Supply & Sewerage": "Water Works & Drainage Board",
    "Electricity & Streetlights": "Electrical Maintenance Division",
    "Parks & Horticulture": "Urban Forestry & Parks Dept",
    "General / Unclassified": "Central Municipal Helpdesk",
}


def process_complaint(req: ComplaintRequest) -> TicketResponse:
    ai_result = classify_complaint(req.description)
    dept = ai_result["department"]

    is_dup, dup_id = check_duplicate(req.latitude, req.longitude, dept, TICKETS)
    ticket_id = f"TKT-2026-{random.randint(1000, 9999)}"

    ticket = TicketResponse(
        ticket_id=ticket_id,
        citizen_name=req.citizen_name,
        description=req.description,
        latitude=req.latitude,
        longitude=req.longitude,
        department=dept,
        sub_category=ai_result["sub_category"],
        priority=ai_result["priority"],
        priority_reason=ai_result["priority_reason"],
        estimated_sla_hours=ai_result["estimated_sla_hours"],
        clean_summary=ai_result["clean_summary"],
        is_duplicate=is_dup,
        duplicate_of=dup_id,
        routed_to_unit=DEPARTMENT_UNITS.get(dept, "Central Municipal Helpdesk"),
    )
    TICKETS.insert(0, ticket)
    return ticket


def seed_sample_data():
    sample_path = Path("data/sample_complaints.json")
    if sample_path.exists():
        samples = json.loads(sample_path.read_text(encoding="utf-8"))
        for item in samples:
            process_complaint(ComplaintRequest(**item))


@app.get("/login", response_class=HTMLResponse)
def serve_login():
    html_path = Path("frontend/login.html")
    return html_path.read_text(encoding="utf-8")


@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    html_path = Path("frontend/index.html")
    return html_path.read_text(encoding="utf-8")


@app.get("/api/v1/tickets", response_model=List[TicketResponse])
def get_tickets():
    return TICKETS


@app.post("/api/v1/complaints/sort", response_model=TicketResponse)
def sort_complaint(complaint: ComplaintRequest):
    return process_complaint(complaint)