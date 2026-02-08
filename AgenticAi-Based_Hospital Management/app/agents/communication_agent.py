from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
import os

from app.models.schemas import (
    IntakeOutput,
    TriageOutput,
    SpecialtyOutput,
    SchedulingOutput,
    CommunicationOutput
)


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

parser = PydanticOutputParser(pydantic_object=CommunicationOutput)

prompt = ChatPromptTemplate.from_template(
    """
You are a communication agent.

RULES:
- In EMERGENCY_FLOW: ask ONLY yes/no booking confirmation.
- In BOOKING_FLOW: ask ONLY which doctor to book.
- NEVER ask medical follow-up questions.
- NEVER request additional symptoms.

Use short, directive sentences.

Example output (hard-coded style):

“This appears urgent. Do you want to book an immediate appointment?”

Patient intake:
{intake_data}

    intake: IntakeOutput,
    triage: TriageOutput,
    specialty: SpecialtyOutput,
    appointment: SchedulingOutput = None,
    planner: object = None
) -> CommunicationOutput:

Appointment details:
{appointment_data}

{format_instructions}
"""
)


def run_communication_agent(
    intake: IntakeOutput,
    triage: TriageOutput,
    specialty: SpecialtyOutput,
    appointment: SchedulingOutput
) -> CommunicationOutput:
    print("[Communication Agent] This agent has been called.")

    # Fixed response for greeting intent, no LLM call
    if getattr(intake, 'intent', None) == 'greeting':
        class GreetingResponse:
            patient_message = "Hello! How can I help you today? You can describe a health concern or ask to book an appointment."
            doctor_summary = ""
            patient_checklist = []
            alerts = []
            next_steps = []
        return GreetingResponse()

    formatted_prompt = prompt.format(
        intake_data=intake.model_dump(),
        triage_data=triage.model_dump(),
        specialty_data=specialty.model_dump(),
        appointment_data=appointment.model_dump() if hasattr(appointment, 'model_dump') else appointment,
        format_instructions=parser.get_format_instructions()
    )

    response = llm.invoke(formatted_prompt)
    return parser.parse(response.content)
