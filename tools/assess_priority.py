import re
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class AssessPriorityInput(BaseModel):
    ticket_description: str = Field(..., description="The full ticket description text")
    ticket_subject: str = Field(default="", description="The ticket subject line")
    sentiment: str = Field(default="", description="Customer sentiment if already analyzed")


class AssessPriorityTool(BaseTool):
    name: str = "assess_priority"
    description: str = (
        "Determines the urgency level of a support ticket. Returns one of: "
        "Low, Medium, High, Critical. Also flags if escalation is needed."
    )
    args_schema: type[BaseModel] = AssessPriorityInput

    def _run(self, ticket_description: str, ticket_subject: str = "", sentiment: str = "") -> str:
        text = f"{ticket_subject} {ticket_description}".lower()
        urgency_score = 0

        critical_phrases = [
            "account locked", "data loss", "security breach", "unauthorized",
            "service down", "system outage", "cannot access", "payment failed",
            "urgent", "immediately", "asap", "emergency"
        ]
        high_phrases = [
            "not working", "broken", "crash", "error", "failed",
            "frustrated", "angry", "unacceptable", "terrible",
            "third time", "multiple times", "still not resolved", "nobody"
        ]
        medium_phrases = [
            "issue", "problem", "help", "assist", "question",
            "how to", "need", "want", "looking for"
        ]
        low_phrases = [
            "suggestion", "feature request", "would be nice",
            "just wondering", "curious", "feedback", "someday"
        ]

        for phrase in critical_phrases:
            if phrase in text:
                urgency_score += 4
        for phrase in high_phrases:
            if phrase in text:
                urgency_score += 2
        for phrase in medium_phrases:
            if phrase in text:
                urgency_score += 1

        low_count = sum(1 for p in low_phrases if p in text)
        if low_count > 0 and urgency_score < 3:
            urgency_score = max(urgency_score - 1, 0)

        exclamation_count = text.count("!")
        caps_words = len(re.findall(r"\b[A-Z]{2,}\b", f"{ticket_subject} {ticket_description}"))
        urgency_score += min(exclamation_count, 3)
        urgency_score += min(caps_words, 2)

        if "frustrated" in sentiment.lower() or "angry" in sentiment.lower():
            urgency_score += 3

        if urgency_score >= 10:
            priority = "Critical"
        elif urgency_score >= 6:
            priority = "High"
        elif urgency_score >= 3:
            priority = "Medium"
        else:
            priority = "Low"

        escalation = priority == "Critical" or (
            priority == "High" and ("frustrated" in sentiment.lower() or "angry" in sentiment.lower())
        )

        result = f"Priority: {priority} (score: {urgency_score})"
        if escalation:
            result += " | ESCALATION REQUIRED"
        return result
