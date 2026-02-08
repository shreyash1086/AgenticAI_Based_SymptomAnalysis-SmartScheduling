from dotenv import load_dotenv
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
import os

from app.models.schemas import IntakeOutput, ReflectionOutput


llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    google_api_key=os.getenv("GEMINI_API_KEY")
)

parser = PydanticOutputParser(pydantic_object=ReflectionOutput)

prompt = ChatPromptTemplate.from_template(
    """
You are a medical reflection agent.

Your task:
- Decide if the provided intake information is sufficient for safe medical triage.
- If information is missing or unclear, ask follow-up questions.

STRICT RULES (MANDATORY):
- NEVER ask about a field that has already been answered, even if the answer is negative (e.g., "no fever").
- Use the semantic summary of all previous answers to avoid repeating questions.
- If a field is answered in any form (affirmative or negative), do NOT ask about it again.
- Only set ready = true if ALL required fields are present and clear.
- If any are missing or unclear, set ready = false and ask for them.
- Ask clear, simple follow-up questions for each missing/unclear field.
- Do NOT diagnose
- Do NOT assume facts

RESPONSE INSTRUCTIONS (IMPORTANT!):
- Respond ONLY with a valid JSON object matching this schema:
    {{
        "ready": boolean,
        "missing_fields": list of strings,
        "follow_up_questions": list of strings
    }}
- Do NOT include any text, markdown, or explanation outside the JSON object.
- Do NOT wrap the JSON in markdown or code blocks.
- Do NOT add any commentary or extra text.

Patient intake data:
{intake_data}
"""
)



def run_reflection_agent(intake_data: IntakeOutput) -> ReflectionOutput:
    print("[Reflection Agent] This agent has been called.")

    # HARD STOP: Silence reflection during booking or emergency flows
    chat_mode = getattr(intake_data, 'chat_mode', None)
    if chat_mode in ["BOOKING_FLOW", "EMERGENCY_FLOW"]:
        class DummyReflection:
            ready = True
            missing_fields = []
            follow_up_questions = []
        return DummyReflection()

    # Semantic completeness summary
    summary = []
    if intake_data.symptoms:
        summary.append(f"Symptoms already described: {', '.join(intake_data.symptoms)}.")
    if intake_data.duration:
        summary.append(f"Duration already provided: {intake_data.duration}.")
    if intake_data.severity_clues:
        summary.append(f"Severity clues already given: {', '.join(intake_data.severity_clues)}.")
    if intake_data.medications:
        summary.append(f"Medications: {', '.join(intake_data.medications)}.")
    if intake_data.allergies:
        summary.append(f"Allergies: {', '.join(intake_data.allergies)}.")
    if intake_data.consent is not None:
        summary.append(f"Consent: {intake_data.consent}.")
    semantic_summary = "\n".join(summary)

    formatted_prompt = prompt.format(
        intake_data=intake_data.model_dump(),
        format_instructions=parser.get_format_instructions()
    )
    # Add semantic summary to prompt
    full_prompt = f"Already answered details (do NOT ask again):\n{semantic_summary}\n\n{formatted_prompt}"

    response = llm.invoke(full_prompt)
    try:
        return parser.parse(response.content)
    except Exception as e:
        print("[Reflection Agent] Output parsing failed! Raw LLM output:")
        print(response.content)
        raise
    # HARD STOP: Silence reflection during booking or emergency flows
    chat_mode = getattr(intake_data, 'chat_mode', None)
    if chat_mode in ["BOOKING_FLOW", "EMERGENCY_FLOW"]:
        class DummyReflection:
            ready = True
            missing_fields = []
            follow_up_questions = []
        return DummyReflection()

    # Semantic completeness summary
    summary = []
    if intake_data.symptoms:
        summary.append(f"Symptoms already described: {', '.join(intake_data.symptoms)}.")
    if intake_data.duration:
        summary.append(f"Duration already provided: {intake_data.duration}.")
    if intake_data.severity_clues:
        summary.append(f"Severity clues already given: {', '.join(intake_data.severity_clues)}.")
    if intake_data.medications:
        summary.append(f"Medications: {', '.join(intake_data.medications)}.")
    if intake_data.allergies:
        summary.append(f"Allergies: {', '.join(intake_data.allergies)}.")
    if intake_data.consent is not None:
        summary.append(f"Consent: {intake_data.consent}.")
    semantic_summary = "\n".join(summary)

    formatted_prompt = prompt.format(
        intake_data=intake_data.model_dump(),
        format_instructions=parser.get_format_instructions()
    )
    # Add semantic summary to prompt
    full_prompt = f"Already answered details (do NOT ask again):\n{semantic_summary}\n\n{formatted_prompt}"

    response = llm.invoke(full_prompt)
    try:
        return parser.parse(response.content)
    except Exception as e:
        print("[Reflection Agent] Output parsing failed! Raw LLM output:")
        print(response.content)
        raise
