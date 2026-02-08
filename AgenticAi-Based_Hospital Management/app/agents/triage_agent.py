from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
import os

from app.models.schemas import IntakeOutput, TriageOutput


# 🔴 Red-flag symptoms (rule-based)
RED_FLAG_SYMPTOMS = [
    "chest pain",
    "shortness of breath",
    "fainting",
    "loss of consciousness",
    "severe bleeding",
    "sudden weakness",
    "speech difficulty"
]


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

parser = PydanticOutputParser(pydantic_object=TriageOutput)

prompt = ChatPromptTemplate.from_template(
    """
You are a medical triage agent.

Your task is ONLY to:
1. Classify severity: LOW, MEDIUM, HIGH, CRITICAL
2. Decide whether the case is urgent

STRICT RULES:
- Do NOT ask follow-up questions.
- Do NOT suggest diagnosis.
- Do NOT collect more symptoms.

If severity is HIGH or CRITICAL:
- Output "URGENT_BOOKING_REQUIRED = TRUE"
- Output a one-line reason.

Return ONLY structured output.

Patient intake data:
{intake_data}

Red flags detected:
{red_flags}

{format_instructions}
"""
)


def run_triage_agent(intake: IntakeOutput) -> TriageOutput:
    print("[Triage Agent] This agent has been called.")
    # Rule-based red flag detection
    detected_red_flags = [
        symptom for symptom in intake.symptoms
        if symptom.lower() in RED_FLAG_SYMPTOMS
    ]

    formatted_prompt = prompt.format(
        intake_data=intake.model_dump(),
        red_flags=detected_red_flags,
        format_instructions=parser.get_format_instructions()
    )

    response = llm.invoke(formatted_prompt)
    return parser.parse(response.content)
