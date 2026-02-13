from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class ClassifyDepartmentInput(BaseModel):
    ticket_description: str = Field(..., description="The full ticket description text")
    ticket_subject: str = Field(default="", description="The ticket subject line")
    ticket_type: str = Field(default="", description="The ticket type if available")


class ClassifyDepartmentTool(BaseTool):
    name: str = "classify_department"
    description: str = (
        "Routes a customer support ticket to the appropriate department based on "
        "the ticket content. Returns one of: Technical, Billing, Sales, General. "
        "Also flags if multiple departments might be relevant."
    )
    args_schema: type[BaseModel] = ClassifyDepartmentInput

    def _run(self, ticket_description: str, ticket_subject: str = "", ticket_type: str = "") -> str:
        text = f"{ticket_subject} {ticket_description} {ticket_type}".lower()

        billing_signals = [
            "payment", "invoice", "billing", "charge", "refund", "subscription",
            "cancel", "price", "cost", "fee", "overcharged", "credit card",
            "transaction", "receipt", "renewal", "plan", "upgrade", "downgrade",
            "discount", "coupon", "promo"
        ]

        technical_signals = [
            "crash", "bug", "error", "not working", "broken", "fix", "issue",
            "install", "setup", "configure", "update", "slow", "freeze",
            "login", "password", "locked out", "access", "permission",
            "display", "load", "connect", "sync", "compatibility", "version",
            "feature", "export", "import", "data loss", "backup", "restore"
        ]

        sales_signals = [
            "pricing", "enterprise", "demo", "trial", "compare", "options",
            "buy", "purchase", "quote", "proposal", "users", "volume",
            "licensing", "seats", "team plan", "business plan", "custom plan"
        ]

        billing_score = sum(1 for kw in billing_signals if kw in text)
        technical_score = sum(1 for kw in technical_signals if kw in text)
        sales_score = sum(1 for kw in sales_signals if kw in text)

        scores = {
            "Billing": billing_score,
            "Technical": technical_score,
            "Sales": sales_score,
        }

        primary = max(scores, key=scores.get)
        if scores[primary] == 0:
            primary = "General"

        secondary_flags = [dept for dept, s in scores.items() if s > 0 and dept != primary]

        result = f"Department: {primary}"
        if secondary_flags:
            result += f" | Secondary flags: {', '.join(secondary_flags)}"

        return result
