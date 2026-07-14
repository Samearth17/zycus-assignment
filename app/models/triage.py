from pydantic import BaseModel
from typing import Literal


class TriageLLMOutput(BaseModel):
    product_area: str
    issue_category: Literal[
        "Bug",
        "Feature Request",
        "How-To",
        "Performance",
        "Billing",
        "Integration",
        "Onboarding",
        "Data Loss",
    ]
    urgency: Literal["P1", "P2", "P3", "P4"]
    reasoning: str
    recommended_team: str
    draft_response: str