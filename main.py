import json
import pandas as pd
from dotenv import load_dotenv

from agent.support_agent import process_ticket

load_dotenv()

SAMPLE_TICKETS = [
    {
        "ticket_id": "TICKET-001",
        "customer_name": "Sarah Mitchell",
        "ticket_subject": "Payment failure and account locked",
        "ticket_description": (
            "My payment failed 3 times and now my account is locked! "
            "This is urgent! Error: PAY-403"
        ),
        "ticket_type": "Billing inquiry",
        "product_purchased": "Premium Subscription",
    },
    {
        "ticket_id": "TICKET-002",
        "customer_name": "James Rodriguez",
        "ticket_subject": "Enterprise pricing inquiry",
        "ticket_description": (
            "Can you tell me about enterprise pricing for 500+ users? "
            "We're comparing options."
        ),
        "ticket_type": "General inquiry",
        "product_purchased": "Enterprise Plan",
    },
    {
        "ticket_id": "TICKET-003",
        "customer_name": "Emily Chen",
        "ticket_subject": "Export feature crashing",
        "ticket_description": (
            "The export feature in v2.3.1 crashes when processing "
            "files larger than 100MB"
        ),
        "ticket_type": "Technical issue",
        "product_purchased": "Data Analytics Pro",
    },
    {
        "ticket_id": "TICKET-004",
        "customer_name": "Michael Brown",
        "ticket_subject": "Cancellation and refund request",
        "ticket_description": (
            "I want to cancel my subscription but also need a refund "
            "for last month's charge that was duplicated"
        ),
        "ticket_type": "Billing inquiry",
        "product_purchased": "Monthly Plan",
    },
    {
        "ticket_id": "TICKET-005",
        "customer_name": "Lisa Thompson",
        "ticket_subject": "Repeated unresolved issue",
        "ticket_description": (
            "This is the THIRD time I'm contacting you about this issue!! "
            "Nobody seems to care!!"
        ),
        "ticket_type": "Technical issue",
        "product_purchased": "GoPro Hero",
    },
]


def load_tickets_from_csv(csv_path, num_tickets=5):
    df = pd.read_csv(csv_path)
    tickets = []
    for _, row in df.head(num_tickets).iterrows():
        description = str(row.get("Ticket Description", ""))
        product = str(row.get("Product Purchased", ""))
        if "{product_purchased}" in description:
            description = description.replace("{product_purchased}", product)

        tickets.append({
            "ticket_id": f"TICKET-{row.get('Ticket ID', 'X')}",
            "customer_name": str(row.get("Customer Name", "Customer")),
            "ticket_subject": str(row.get("Ticket Subject", "")),
            "ticket_description": description,
            "ticket_type": str(row.get("Ticket Type", "")),
            "product_purchased": product,
        })
    return tickets


def display_result(result, index):
    print("\n" + "=" * 80)
    print(f"  TICKET PROCESSING RESULT #{index + 1}")
    print("=" * 80)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("=" * 80 + "\n")


def main():
    print("\n" + "#" * 80)
    print("#" + " " * 20 + "CUSTOMER SUPPORT TICKET ROUTER" + " " * 28 + "#")
    print("#" + " " * 20 + "Powered by CrewAI + Groq LLM" + " " * 29 + "#")
    print("#" * 80 + "\n")

    print("Choose ticket source:")
    print("  1. Sample test tickets (5 predefined edge-case tickets)")
    print("  2. Load from CSV dataset")
    print("  3. Enter a custom ticket\n")

    choice = input("Enter your choice (1/2/3): ").strip()

    if choice == "2":
        num = input("How many tickets to process from CSV? (default 3): ").strip()
        num = int(num) if num.isdigit() else 3
        tickets = load_tickets_from_csv("dataset/customer_support_tickets.csv", num)
    elif choice == "3":
        name = input("Customer name: ").strip() or "Anonymous"
        subject = input("Ticket subject: ").strip()
        description = input("Ticket description: ").strip()
        product = input("Product (optional): ").strip()
        tickets = [{
            "ticket_id": "TICKET-CUSTOM",
            "customer_name": name,
            "ticket_subject": subject,
            "ticket_description": description,
            "ticket_type": "General inquiry",
            "product_purchased": product,
        }]
    else:
        tickets = SAMPLE_TICKETS

    all_results = []

    for i, ticket in enumerate(tickets):
        print(f"\n{'>' * 40}")
        print(f"  Processing Ticket {i + 1}/{len(tickets)}: {ticket['ticket_id']}")
        print(f"  Subject: {ticket['ticket_subject']}")
        print(f"{'>' * 40}\n")

        result = process_ticket(ticket)
        all_results.append(result)
        display_result(result, i)

    print("\n" + "#" * 80)
    print(f"#  ALL {len(all_results)} TICKETS PROCESSED SUCCESSFULLY")
    print("#" * 80)

    print("\n--- SUMMARY ---\n")
    for i, r in enumerate(all_results):
        tid = r.get("ticket_id", f"Ticket {i+1}")
        dept = r.get("department", "N/A")
        pri = r.get("priority", "N/A")
        sent = r.get("sentiment", "N/A")
        esc = r.get("escalation_required", False)
        print(f"  {tid}: Dept={dept} | Priority={pri} | Sentiment={sent} | Escalation={esc}")

    print()


if __name__ == "__main__":
    main()
