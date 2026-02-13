import re
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class ExtractEntitiesInput(BaseModel):
    ticket_description: str = Field(..., description="The full ticket description text")
    product_purchased: str = Field(default="", description="Product associated with the ticket if known")


class ExtractEntitiesTool(BaseTool):
    name: str = "extract_entities"
    description: str = (
        "Extracts key entities from a support ticket including product names, "
        "error codes, account IDs, version numbers, dates, monetary amounts, "
        "and email addresses."
    )
    args_schema: type[BaseModel] = ExtractEntitiesInput

    def _run(self, ticket_description: str, product_purchased: str = "") -> str:
        text = ticket_description
        entities = {}

        error_codes = re.findall(r"[A-Z]{2,5}-\d{3,6}", text)
        if error_codes:
            entities["error_codes"] = error_codes

        version_numbers = re.findall(r"v?\d+\.\d+(?:\.\d+)?", text)
        if version_numbers:
            entities["versions"] = version_numbers

        account_ids = re.findall(r"(?:account|acct|id)[#:\s]*(\w{4,12})", text, re.IGNORECASE)
        if account_ids:
            entities["account_ids"] = account_ids

        order_ids = re.findall(r"(?:order|ORD)[#:\s-]*(\w{4,15})", text, re.IGNORECASE)
        if order_ids:
            entities["order_ids"] = order_ids

        amounts = re.findall(r"\$[\d,]+\.?\d*", text)
        if amounts:
            entities["monetary_amounts"] = amounts

        emails = re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
        if emails:
            entities["emails"] = emails

        dates = re.findall(
            r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}-\d{2}-\d{2}|"
            r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\s+\d{1,2},?\s*\d{4}",
            text, re.IGNORECASE
        )
        if dates:
            entities["dates"] = dates

        file_sizes = re.findall(r"\d+\s*(?:MB|GB|TB|KB|mb|gb|tb|kb)", text)
        if file_sizes:
            entities["file_sizes"] = file_sizes

        if product_purchased:
            entities["product"] = product_purchased

        issue_keywords = {
            "payment_failure": ["payment failed", "payment error", "charge failed", "declined"],
            "account_access": ["locked out", "cannot access", "login issue", "password reset"],
            "crash": ["crash", "crashes", "crashing", "freeze", "frozen"],
            "performance": ["slow", "lag", "loading", "timeout"],
            "cancellation": ["cancel", "cancellation", "unsubscribe"],
            "refund": ["refund", "money back", "reimburse", "reimbursement"],
            "setup": ["setup", "install", "configure", "configuration"],
        }

        detected_issues = []
        lower_text = text.lower()
        for issue, keywords in issue_keywords.items():
            if any(kw in lower_text for kw in keywords):
                detected_issues.append(issue)

        if detected_issues:
            entities["issue_types"] = detected_issues

        if not entities:
            return "No specific entities extracted from this ticket."

        result_parts = []
        for key, value in entities.items():
            if isinstance(value, list):
                result_parts.append(f"{key}: {', '.join(str(v) for v in value)}")
            else:
                result_parts.append(f"{key}: {value}")

        return "Extracted Entities:\n" + "\n".join(result_parts)
