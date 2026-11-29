import math
from typing import List, Optional, Tuple

from app.schemas import TicketResponse


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great-circle distance between two GPS coordinates in meters."""
    earth_radius_meters = 6371000
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    return 2 * earth_radius_meters * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def check_duplicate(
    lat: float,
    lon: float,
    department: str,
    existing_tickets: List[TicketResponse],
    radius_meters: float = 50.0,
) -> Tuple[bool, Optional[str]]:
    """Check for an active ticket for the same department within the given radius."""
    for ticket in existing_tickets:
        if ticket.department == department and not ticket.is_duplicate:
            distance = haversine_meters(lat, lon, ticket.latitude, ticket.longitude)
            if distance <= radius_meters:
                return True, ticket.ticket_id
    return False, None