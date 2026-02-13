import json
from datetime import datetime, timezone
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class LogDecisionInput(BaseModel):
    ticket_id: str = Field(..., description="The ticket ID being processed")
    department: str = Field(..., description="The department the ticket was routed to")
    priority: str = Field(..., description="The assessed priority level")
    sentiment: str = Field(..., description="The detected sentiment")
    reasoning: str = Field(..., description="Explanation of why these decisions were made")
    escalation_required: bool = Field(default=False, description="Whether escalation is needed")
    entities: str = Field(default="", description="Extracted entities summary")


class LogDecisionTool(BaseTool):
    name: str = "log_decision"
    description: str = (
        "Logs the classification reasoning and decisions for audit purposes. "
        "Creates a structured record of why the agent made specific routing decisions."
    )
    args_schema: type[BaseModel] = LogDecisionInput

    def _run(
        self,
        ticket_id: str,
        department: str,
        priority: str,
        sentiment: str,
        reasoning: str,
        escalation_required: bool = False,
        entities: str = "",
    ) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "ticket_id": ticket_id,
            "decisions": {
                "department": department,
                "priority": priority,
                "sentiment": sentiment,
                "escalation_required": escalation_required,
            },
            "entities_found": entities,
            "reasoning": reasoning,
        }

        log_str = json.dumps(log_entry, indent=2)
        return f"Decision logged successfully:\n{log_str}"
