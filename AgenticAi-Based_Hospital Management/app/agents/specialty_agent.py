from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
import os

from app.knowledge.symptom_specialty import SYMPTOM_SPECIALTY_MAP
from app.models.schemas import IntakeOutput, TriageOutput, SpecialtyOutput


# -----------------------------
# LLM Configuration
# -----------------------------
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

parser = PydanticOutputParser(pydantic_object=SpecialtyOutput)

prompt = ChatPromptTemplate.from_template(
    """
You are a medical specialty routing agent.

Your task:
- Determine the correct medical specialty for the patient
- Decide consultation priority

Rules:
- Use symptoms + triage severity
- Do NOT diagnose
- Do NOT provide treatment
- Choose ONE primary specialty

Examples:
- Chest pain → Cardiology
- Headache + dizziness → Neurology
- Fever + cough → General Physician
- Skin rash → Dermatology

Patient intake:
{intake_data}

Triage result:
{triage_data}

{format_instructions}
"""
)

# -----------------------------
# Specialty Agent (Hybrid)
# -----------------------------
def run_specialty_agent(
    intake: IntakeOutput,
    triage: TriageOutput
) -> SpecialtyOutput:
    print("[Specialty Agent] This agent has been called.")

    """
    Hybrid specialty agent:
    1. Rule-based mapping (deterministic)
    2. LLM fallback (reasoning-based)
    """

    # 1️⃣ Rule-based mapping (FIRST)
    for symptom in intake.symptoms:
        normalized = symptom.lower().strip()
        if normalized in SYMPTOM_SPECIALTY_MAP:
            return SpecialtyOutput(
                specialty=SYMPTOM_SPECIALTY_MAP[normalized],
                reasoning="Rule-based symptom-to-specialty mapping applied."
            )

    # 2️⃣ LLM fallback (ONLY if no rule matched)
    formatted_prompt = prompt.format(
        intake_data=intake.model_dump(),
        triage_data=triage.model_dump(),
        format_instructions=parser.get_format_instructions()
    )

    response = llm.invoke(formatted_prompt)
    return parser.parse(response.content)
