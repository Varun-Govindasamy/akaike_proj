from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class GenerateResponseInput(BaseModel):
    customer_name: str = Field(..., description="Name of the customer")
    ticket_description: str = Field(..., description="The full ticket description")
    department: str = Field(default="General", description="The routed department")
    priority: str = Field(default="Medium", description="The assessed priority level")
    sentiment: str = Field(default="Neutral", description="The detected customer sentiment")
    faq_solution: str = Field(default="", description="Relevant FAQ solution if found")
    entities: str = Field(default="", description="Extracted entities from the ticket")


class GenerateResponseTool(BaseTool):
    name: str = "generate_response"
    description: str = (
        "Creates a draft response for the customer based on all the gathered "
        "analysis. Takes into account department, priority, sentiment, and FAQ solutions."
    )
    args_schema: type[BaseModel] = GenerateResponseInput

    def _run(
        self,
        customer_name: str,
        ticket_description: str,
        department: str = "General",
        priority: str = "Medium",
        sentiment: str = "Neutral",
        faq_solution: str = "",
        entities: str = "",
    ) -> str:
        greeting = f"Dear {customer_name},"

        if "frustrated" in sentiment.lower() or "angry" in sentiment.lower():
            empathy = (
                "I sincerely apologize for the frustration you've experienced. "
                "I completely understand how inconvenient this must be, and I want to assure you "
                "that resolving this is my top priority."
            )
        elif "anxious" in sentiment.lower():
            empathy = (
                "Thank you for reaching out to us. I understand the urgency of your situation "
                "and I'm here to help resolve this as quickly as possible."
            )
        else:
            empathy = (
                "Thank you for contacting our support team. "
                "I've reviewed your ticket and I'm happy to assist you."
            )

        if faq_solution and "No matching" not in faq_solution:
            solution_lines = faq_solution.split("Solution: ")
            if len(solution_lines) > 1:
                solution_text = solution_lines[1].split("\n")[0]
            else:
                solution_text = faq_solution
            body = f"Based on your issue, here are the steps that should help:\n\n{solution_text}"
        else:
            dept_responses = {
                "Technical": (
                    "I've routed your issue to our technical support team for detailed investigation. "
                    "In the meantime, please try restarting the application and clearing your cache."
                ),
                "Billing": (
                    "I've forwarded your concern to our billing department for immediate review. "
                    "They will look into your account and transaction details."
                ),
                "Sales": (
                    "I've connected you with our sales team who can provide detailed information "
                    "about our plans, pricing, and enterprise options."
                ),
                "General": (
                    "I've logged your request and our team will review it thoroughly. "
                    "We'll get back to you with a detailed response shortly."
                ),
            }
            body = dept_responses.get(department, dept_responses["General"])

        if priority in ("Critical", "High"):
            urgency_note = (
                "\n\nGiven the priority of your issue, I've flagged this for expedited handling. "
                "You can expect an update within the next 2 hours."
            )
        else:
            urgency_note = (
                "\n\nOur team typically responds within 24 hours. "
                "If you have any additional details to share, please reply to this ticket."
            )

        closing = (
            "\n\nBest regards,\n"
            "Customer Support Team"
        )

        return f"{greeting}\n\n{empathy}\n\n{body}{urgency_note}{closing}"
