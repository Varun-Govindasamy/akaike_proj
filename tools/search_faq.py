from crewai.tools import BaseTool
from pydantic import BaseModel, Field


FAQ_KNOWLEDGE_BASE = {
    "payment_failure": {
        "keywords": ["payment", "failed", "declined", "charge", "transaction", "error"],
        "title": "Payment Processing Issues",
        "solution": (
            "1. Verify your card details are up to date in Account Settings > Payment Methods. "
            "2. Check with your bank for any holds or blocks on the transaction. "
            "3. Try an alternative payment method. "
            "4. If error persists, note the error code and contact billing support for manual processing."
        ),
    },
    "account_locked": {
        "keywords": ["locked", "access", "login", "cannot sign in", "password", "blocked"],
        "title": "Account Access & Login Issues",
        "solution": (
            "1. Use the 'Forgot Password' link on the login page to reset credentials. "
            "2. Check for any account verification emails in your spam folder. "
            "3. If security-locked, wait 30 minutes before retrying. "
            "4. For persistent lockouts, contact support with your registered email for identity verification."
        ),
    },
    "product_setup": {
        "keywords": ["setup", "install", "configure", "getting started", "first time"],
        "title": "Product Setup & Installation",
        "solution": (
            "1. Refer to the Quick Start guide included with your product or available at support.example.com/setup. "
            "2. Ensure your device meets minimum system requirements. "
            "3. Download the latest version of the software from our downloads page. "
            "4. Run the installer with administrator privileges if on desktop."
        ),
    },
    "crash_bug": {
        "keywords": ["crash", "bug", "freeze", "not responding", "error", "broken", "glitch"],
        "title": "Application Crashes & Bugs",
        "solution": (
            "1. Update to the latest version of the application. "
            "2. Clear cache and restart the application. "
            "3. Check if the issue persists in safe mode. "
            "4. Collect crash logs (Settings > Diagnostics > Export Logs) and submit to our technical team."
        ),
    },
    "refund_cancellation": {
        "keywords": ["refund", "cancel", "cancellation", "money back", "return", "unsubscribe"],
        "title": "Refunds & Cancellations",
        "solution": (
            "1. Cancellations can be processed through Account Settings > Subscription > Cancel Plan. "
            "2. Refunds for charges within the last 30 days are processed within 5-7 business days. "
            "3. Prorated refunds apply for annual plans cancelled mid-cycle. "
            "4. Contact billing support for disputed charges."
        ),
    },
    "performance_slow": {
        "keywords": ["slow", "lag", "loading", "performance", "timeout", "speed"],
        "title": "Performance & Speed Issues",
        "solution": (
            "1. Check your internet connection speed at speedtest.net. "
            "2. Close unnecessary background tabs and applications. "
            "3. Clear browser cache and cookies. "
            "4. Try a different browser or device to isolate the issue. "
            "5. Check our status page for any known service disruptions."
        ),
    },
    "pricing_plans": {
        "keywords": ["pricing", "price", "cost", "plan", "enterprise", "quote", "discount", "upgrade"],
        "title": "Pricing & Plan Information",
        "solution": (
            "1. Current pricing is available at example.com/pricing. "
            "2. Enterprise plans for 100+ users include custom pricing, dedicated support, and advanced features. "
            "3. Annual billing offers a 20% discount over monthly. "
            "4. Contact our sales team at sales@example.com for volume quotes."
        ),
    },
    "data_export": {
        "keywords": ["export", "download", "data", "backup", "migrate", "transfer"],
        "title": "Data Export & Backup",
        "solution": (
            "1. Go to Settings > Data Management > Export to download your data. "
            "2. Supported formats: CSV, JSON, PDF. "
            "3. For large exports over 100MB, use the bulk export tool available in the admin panel. "
            "4. Data retention policy: exports available for 90 days after account closure."
        ),
    },
    "billing_duplicate": {
        "keywords": ["duplicate", "double charge", "charged twice", "extra charge", "overcharged"],
        "title": "Duplicate or Incorrect Charges",
        "solution": (
            "1. Check your billing history at Account > Billing > Transaction History for details. "
            "2. Duplicate charges are usually resolved within 3-5 business days automatically. "
            "3. If not auto-resolved, submit a dispute through the billing portal with the transaction ID. "
            "4. Refunds for confirmed duplicates are processed within 48 hours."
        ),
    },
    "general_inquiry": {
        "keywords": ["question", "information", "help", "how to", "wondering"],
        "title": "General Support",
        "solution": (
            "1. Visit our Help Center at support.example.com for comprehensive guides. "
            "2. Check our community forums for solutions from other users. "
            "3. Review our video tutorials on the Support YouTube channel. "
            "4. For specific questions, describe your issue and our team will assist you promptly."
        ),
    },
}


class SearchFAQInput(BaseModel):
    query: str = Field(..., description="The search query based on the ticket content")
    department: str = Field(default="", description="The department the ticket was routed to")


class SearchFAQTool(BaseTool):
    name: str = "search_faq"
    description: str = (
        "Searches a mock knowledge base of FAQ articles for solutions relevant "
        "to the customer's issue. Returns matching articles with suggested solutions."
    )
    args_schema: type[BaseModel] = SearchFAQInput

    def _run(self, query: str, department: str = "") -> str:
        lower_query = query.lower()
        matches = []

        for faq_id, faq in FAQ_KNOWLEDGE_BASE.items():
            score = sum(1 for kw in faq["keywords"] if kw in lower_query)
            if score > 0:
                matches.append((score, faq_id, faq))

        matches.sort(key=lambda x: x[0], reverse=True)

        if not matches:
            return (
                "No matching FAQ articles found. Recommend manual review by a support specialist. "
                "Suggested action: Escalate to department lead for custom response."
            )

        results = []
        for score, faq_id, faq in matches[:3]:
            results.append(
                f"FAQ: {faq['title']} (relevance: {score})\n"
                f"Solution: {faq['solution']}"
            )

        return "\n\n---\n\n".join(results)
