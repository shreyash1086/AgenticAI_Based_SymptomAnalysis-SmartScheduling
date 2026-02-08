from dotenv import load_dotenv
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.models.schemas import IntakeOutput, ReflectionOutput, PlannerOutput


llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)

parser = PydanticOutputParser(pydantic_object=PlannerOutput)

prompt = ChatPromptTemplate.from_template(
    """
You are a medical planning agent in an agentic AI system.

STRICT RULES (MANDATORY):
- next_action MUST be exactly one of:
    ["ask_followup", "proceed", "suggest_booking", "suggest_advice_or_booking", "await_booking_confirmation", "await_advice_confirmation"]
- task_list MUST contain ONLY values from this list:
    ["triage", "safety_check", "specialty_mapping", "appointment_booking", "doctor_summary", "ask_followup", "suggest_booking", "suggest_advice_or_booking", "await_booking_confirmation", "await_advice_confirmation"]

Rules:
- If reflection.ready is false:
    - next_action = "ask_followup"
    - task_list = ["ask_followup"]
- If reflection.ready is true and triage is not yet completed:
    - next_action = "proceed"
    - task_list MUST include "triage"
- If triage is completed:
    - If severity is HIGH or CRITICAL:
        - next_action = "suggest_booking"
        - task_list = ["suggest_booking"]
        - Message: "Would you like me to book an appointment with a doctor?"
    - If severity is LOW or MODERATE:
        - next_action = "suggest_advice_or_booking"
        - task_list = ["suggest_advice_or_booking"]
        - Message: "Would you like suggestions and recommendations for self-care, or do you want to book an appointment?"
- If patient confirms booking:
    - next_action = "await_booking_confirmation"
    - task_list = ["appointment_booking"]
- If patient confirms advice:
    - next_action = "await_advice_confirmation"
    - task_list = ["doctor_summary"]

Do NOT invent new strings.
Do NOT add explanations inside task_list.

Intake data:
{intake_data}

Reflection result:
{reflection_data}

Triage result (if available):
{triage_data}

{format_instructions}
"""
)



def run_planner_agent(
    intake: IntakeOutput,
    reflection: ReflectionOutput,
    triage_completed: bool = False,
    booking_confirmed: bool = False,
    triage: object = None
) -> PlannerOutput:
    """
    Intake: IntakeOutput
    Reflection: ReflectionOutput
    triage_completed: whether triage has been completed (default False)
    booking_confirmed: whether patient has confirmed booking intent (default False)
    triage: triage output (optional)
    """
    triage_data = triage.model_dump() if triage else {}
    formatted_prompt = prompt.format(
        intake_data=intake.model_dump(),
        reflection_data=reflection.model_dump(),
        triage_data=triage_data,
        format_instructions=parser.get_format_instructions()
    )
    response = llm.invoke(formatted_prompt)
    return parser.parse(response.content)
