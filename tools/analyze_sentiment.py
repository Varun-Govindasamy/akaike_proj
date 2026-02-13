import re
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class AnalyzeSentimentInput(BaseModel):
    ticket_description: str = Field(..., description="The full ticket description text")
    ticket_subject: str = Field(default="", description="The ticket subject line")


class AnalyzeSentimentTool(BaseTool):
    name: str = "analyze_sentiment"
    description: str = (
        "Detects the emotional tone and sentiment of a customer support ticket. "
        "Returns one of: Frustrated, Neutral, Satisfied, Angry, Anxious."
    )
    args_schema: type[BaseModel] = AnalyzeSentimentInput

    def _run(self, ticket_description: str, ticket_subject: str = "") -> str:
        text = f"{ticket_subject} {ticket_description}"
        lower = text.lower()

        frustrated_indicators = [
            "frustrated", "annoyed", "ridiculous", "unacceptable", "terrible",
            "awful", "horrible", "worst", "hate", "useless", "waste of time",
            "still not", "again", "nth time", "third time", "multiple times",
            "nobody", "no one", "cares", "incompetent", "pathetic"
        ]
        angry_indicators = [
            "furious", "outraged", "disgusted", "livid", "fed up",
            "sick of", "tired of", "enough", "demand", "sue", "lawyer",
            "legal action", "report", "complaint", "scam"
        ]
        anxious_indicators = [
            "worried", "concerned", "urgent", "asap", "emergency",
            "critical", "important", "need help", "please help",
            "desperate", "lost", "stuck"
        ]
        satisfied_indicators = [
            "thank", "thanks", "great", "excellent", "wonderful",
            "appreciate", "love", "happy", "pleased", "good job",
            "well done", "helpful", "amazing"
        ]

        frustrated_count = sum(1 for ind in frustrated_indicators if ind in lower)
        angry_count = sum(1 for ind in angry_indicators if ind in lower)
        anxious_count = sum(1 for ind in anxious_indicators if ind in lower)
        satisfied_count = sum(1 for ind in satisfied_indicators if ind in lower)

        exclamations = text.count("!")
        caps_ratio = len(re.findall(r"[A-Z]", text)) / max(len(text), 1)
        all_caps_words = len(re.findall(r"\b[A-Z]{3,}\b", text))

        if exclamations >= 3:
            frustrated_count += 2
            angry_count += 1
        if caps_ratio > 0.3 or all_caps_words >= 3:
            angry_count += 2

        scores = {
            "Angry": angry_count,
            "Frustrated": frustrated_count,
            "Anxious": anxious_count,
            "Satisfied": satisfied_count,
        }

        top_sentiment = max(scores, key=scores.get)
        if scores[top_sentiment] == 0:
            top_sentiment = "Neutral"

        intensity = scores.get(top_sentiment, 0)
        if intensity >= 4:
            level = "Very"
        elif intensity >= 2:
            level = "Moderately"
        else:
            level = "Slightly"

        if top_sentiment == "Neutral":
            return "Sentiment: Neutral"

        return f"Sentiment: {top_sentiment} ({level})"
