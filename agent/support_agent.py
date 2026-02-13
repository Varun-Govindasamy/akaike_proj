import json
from crewai import Agent, Task, Crew, Process, LLM

from tools.classify_department import ClassifyDepartmentTool
from tools.assess_priority import AssessPriorityTool
from tools.extract_entities import ExtractEntitiesTool
from tools.analyze_sentiment import AnalyzeSentimentTool
from tools.search_faq import SearchFAQTool
from tools.generate_response import GenerateResponseTool
from tools.log_decision import LogDecisionTool


def get_llm():
    return LLM(
        model="groq/llama-3.3-70b-versatile",
        temperature=0.3,
    )


def build_tools():
    return {
        "classify_department": ClassifyDepartmentTool(),
        "assess_priority": AssessPriorityTool(),
        "extract_entities": ExtractEntitiesTool(),
        "analyze_sentiment": AnalyzeSentimentTool(),
        "search_faq": SearchFAQTool(),
        "generate_response": GenerateResponseTool(),
        "log_decision": LogDecisionTool(),
    }


def create_agents(llm, tools):
    triage_agent = Agent(
        role="Ticket Triage Specialist",
        goal=(
            "Analyze incoming customer support tickets to determine the correct department, "
            "assess urgency, and detect customer sentiment accurately"
        ),
        backstory=(
            "You are a seasoned support triage specialist with 10 years of experience routing "
            "thousands of tickets daily. You have an eye for spotting urgency signals, frustrated "
            "customers, and multi-issue tickets. You never miss a critical detail."
        ),
        tools=[
            tools["classify_department"],
            tools["assess_priority"],
            tools["analyze_sentiment"],
            tools["extract_entities"],
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    resolution_agent = Agent(
        role="Resolution Specialist",
        goal=(
            "Find relevant solutions from the knowledge base and craft personalized, "
            "empathetic responses for customers based on their specific issue and sentiment"
        ),
        backstory=(
            "You are a customer support expert known for writing responses that make customers "
            "feel heard and helped. You always search the FAQ first and tailor your language "
            "to match the customer's emotional state — extra empathy for frustrated customers, "
            "quick and direct answers for straightforward queries."
        ),
        tools=[
            tools["search_faq"],
            tools["generate_response"],
        ],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    audit_agent = Agent(
        role="Quality Assurance Auditor",
        goal=(
            "Log every routing decision with clear reasoning and compile a final structured "
            "JSON output for each ticket that meets the required output format"
        ),
        backstory=(
            "You are a meticulous QA auditor who ensures every ticket processing decision is "
            "documented with clear rationale. You compile all findings into a clean, structured "
            "format that can be used for reporting and continuous improvement."
        ),
        tools=[tools["log_decision"]],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    return triage_agent, resolution_agent, audit_agent


def create_tasks(triage_agent, resolution_agent, audit_agent, ticket_data):
    ticket_id = ticket_data.get("ticket_id", "UNKNOWN")
    customer_name = ticket_data.get("customer_name", "Customer")
    ticket_description = ticket_data.get("ticket_description", "")
    ticket_subject = ticket_data.get("ticket_subject", "")
    ticket_type = ticket_data.get("ticket_type", "")
    product = ticket_data.get("product_purchased", "")

    triage_task = Task(
        description=(
            f"Analyze the following customer support ticket thoroughly.\n\n"
            f"Ticket ID: {ticket_id}\n"
            f"Customer: {customer_name}\n"
            f"Subject: {ticket_subject}\n"
            f"Type: {ticket_type}\n"
            f"Product: {product}\n"
            f"Description: {ticket_description}\n\n"
            f"You must:\n"
            f"1. Use classify_department tool with the ticket description to determine the right department\n"
            f"2. Use analyze_sentiment tool to detect the customer's emotional state\n"
            f"3. Use assess_priority tool with the description and sentiment result\n"
            f"4. Use extract_entities tool to pull out key information like error codes, products, etc.\n\n"
            f"Report all findings clearly."
        ),
        expected_output=(
            "A detailed triage report containing: department classification, "
            "priority level, sentiment analysis, extracted entities, and whether "
            "escalation is needed."
        ),
        agent=triage_agent,
    )

    resolution_task = Task(
        description=(
            f"Based on the triage analysis from the previous task, do the following:\n\n"
            f"1. Use search_faq tool with a query based on the customer's issue to find relevant solutions\n"
            f"2. Use generate_response tool to craft a personalized response for the customer\n"
            f"   - Customer name: {customer_name}\n"
            f"   - Ticket description: {ticket_description}\n"
            f"   - Use the department, priority, and sentiment from the triage results\n"
            f"   - Include the FAQ solution if one was found\n\n"
            f"Make sure the response tone matches the customer's emotional state."
        ),
        expected_output=(
            "A complete customer response draft that addresses their issue, "
            "shows empathy appropriate to their sentiment, and includes relevant "
            "solution steps from the FAQ."
        ),
        agent=resolution_agent,
        context=[triage_task],
    )

    audit_task = Task(
        description=(
            f"Compile all findings into the final structured output.\n\n"
            f"Use the log_decision tool with:\n"
            f"- ticket_id: {ticket_id}\n"
            f"- department, priority, sentiment from the triage results\n"
            f"- reasoning explaining why those decisions were made\n"
            f"- escalation_required flag\n"
            f"- entities found\n\n"
            f"Then produce the final JSON output with EXACTLY this structure:\n"
            f'{{\n'
            f'  "ticket_id": "{ticket_id}",\n'
            f'  "department": "<from triage>",\n'
            f'  "priority": "<from triage>",\n'
            f'  "sentiment": "<from triage>",\n'
            f'  "entities": {{\n'
            f'    "error_code": "<if found>",\n'
            f'    "product": "<if found>",\n'
            f'    "issue_type": "<detected issue>"\n'
            f'  }},\n'
            f'  "suggested_response": "<from resolution task>",\n'
            f'  "escalation_required": <true/false>,\n'
            f'  "reasoning": "<why these decisions were made>"\n'
            f'}}'
        ),
        expected_output=(
            "A valid JSON object matching the required output format with all fields "
            "populated based on the triage and resolution results."
        ),
        agent=audit_agent,
        context=[triage_task, resolution_task],
    )

    return [triage_task, resolution_task, audit_task]


def process_ticket(ticket_data: dict) -> dict:
    llm = get_llm()
    tools = build_tools()
    triage_agent, resolution_agent, audit_agent = create_agents(llm, tools)
    tasks = create_tasks(triage_agent, resolution_agent, audit_agent, ticket_data)

    crew = Crew(
        agents=[triage_agent, resolution_agent, audit_agent],
        tasks=tasks,
        process=Process.sequential,
        verbose=True,
    )

    result = crew.kickoff()

    try:
        raw = str(result)
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start != -1 and end > start:
            parsed = json.loads(raw[start:end])
            return parsed
    except (json.JSONDecodeError, ValueError):
        pass

    return {
        "ticket_id": ticket_data.get("ticket_id", "UNKNOWN"),
        "raw_output": str(result),
    }
