# Jan-Awaaz
An AI powered civic complaint sorter
## Summary

**Civic Complaint Sorter** is an AI-powered municipal grievance triage and routing system that transforms unstructured citizen complaints into structured, actionable work orders. Built with the platform automates three core bottlenecks in public service delivery:

1. **Automated Department Routing:** Uses NLP to classify raw text descriptions into specific municipal wings (Roads, Sanitation, Water/Sewerage, Electricity, Parks) with clean engineering summaries.
2. **Context-Aware Priority Scoring:** Evaluates safety hazards and proximity to sensitive zones (schools, hospitals) to assign urgency tiers from `Low` (7-day SLA) to `Critical` (4-hour SLA).
3. **Geospatial Deduplication:** Applies Haversine GPS distance matching (50m radius) to cluster duplicate reports of the same incident into a single master ticket, preventing redundant field dispatches
