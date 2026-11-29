import json
import os

from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """
You are an automated Civic Grievance Triage & Routing Engine for a municipal corporation.
Analyze the citizen complaint and return ONLY a valid JSON object matching this exact schema:
{
  "department": "Roads & Infrastructure | Sanitation & Waste | Water Supply & Sewerage | Electricity & Streetlights | Parks & Horticulture | General / Unclassified",
  "sub_category": "Concise 2-4 word issue label",
  "priority": "Low | Medium | High | Critical",
  "priority_reason": "1 short sentence justifying priority based on safety/location",
  "estimated_sla_hours": 4 | 24 | 72 | 168,
  "clean_summary": "Neutral 1-sentence summary for field engineers"
}
Rules:
- Critical (4h): Live wires, open manholes, major pipe bursts, or severe hazards near schools/hospitals.
- High (24h): Deep potholes on busy roads, overflowing sewage, fallen trees, locality outages.
- Medium (72h): Uncollected garbage, broken residential streetlights, minor leaks.
- Low (168h): Park maintenance, faded markings.
"""


def _rule_based_fallback(description: str) -> dict:
    """Offline heuristic classifier so the demo runs without an API key."""
    text = description.lower()

    if any(word in text for word in ["wire", "electric", "streetlight", "pole", "transformer", "spark", "dark"]):
        department, sub_category = "Electricity & Streetlights", "Electrical / Lighting Hazard"
    elif any(word in text for word in ["water", "pipe", "sewage", "drain", "manhole", "flood", "leak"]):
        department, sub_category = "Water Supply & Sewerage", "Water / Drainage Issue"
    elif any(word in text for word in ["pothole", "road", "footpath", "asphalt", "tree", "traffic"]):
        department, sub_category = "Roads & Infrastructure", "Road / Path Damage"
    elif any(word in text for word in ["garbage", "trash", "waste", "dump", "bin", "smell", "clean"]):
        department, sub_category = "Sanitation & Waste", "Garbage Accumulation"
    elif any(word in text for word in ["park", "garden", "grass", "bench", "swing"]):
        department, sub_category = "Parks & Horticulture", "Park Maintenance"
    else:
        department, sub_category = "General / Unclassified", "General Civic Grievance"

    high_risk_zones = any(
        word in text
        for word in ["school", "hospital", "clinic", "highway", "main road"]
    )
    critical_hazards = any(
        phrase in text
        for phrase in ["live wire", "spark", "open manhole", "burst", "accident", "slipped"]
    )

    if critical_hazards or (
        high_risk_zones
        and any(word in text for word in ["pothole", "wire", "manhole", "sewage"])
    ):
        priority, sla = "Critical", 4
        reason = "Immediate safety hazard detected near high-footfall or sensitive zone."
    elif high_risk_zones or any(
        word in text for word in ["overflow", "blocked", "huge", "deep", "no water"]
    ):
        priority, sla = "High", 24
        reason = "Significant disruption or accident risk requiring prompt field intervention."
    elif any(word in text for word in ["garbage", "streetlight", "leak", "days"]):
        priority, sla = "Medium", 72
        reason = "Standard civic maintenance issue affecting neighborhood livability."
    else:
        priority, sla = "Low", 168
        reason = "Routine upkeep request with minimal immediate safety impact."

    return {
        "department": department,
        "sub_category": sub_category,
        "priority": priority,
        "priority_reason": reason,
        "estimated_sla_hours": sla,
        "clean_summary": description.strip()[:120]
        + ("..." if len(description) > 120 else ""),
    }


def classify_complaint(description: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY")
    demo_mode = os.getenv("DEMO_MODE", "true").lower() == "true"

    if demo_mode or not api_key or api_key == "your_api_key_here":
        return _rule_based_fallback(description)

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Citizen Complaint: {description}",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )
        return json.loads(response.text)
    except Exception as error:
        print(f"[Fallback triggered] LLM error: {error}")
        return _rule_based_fallback(description)