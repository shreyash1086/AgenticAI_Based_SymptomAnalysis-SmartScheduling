from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.models.schemas import IntakeOutput

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)

parser = PydanticOutputParser(pydantic_object=IntakeOutput)

prompt = ChatPromptTemplate.from_template(
    """
You are a medical intake assistant.

Extract structured medical information from the patient's message.

Rules:
- Only extract what the patient explicitly says
- Do NOT assume anything
- If information is missing, return null or empty lists

{format_instructions}

Patient message:
{message}
"""
)

def run_intake_agent(message: str) -> IntakeOutput:
    formatted_prompt = prompt.format(
        message=message,
        format_instructions=parser.get_format_instructions()
    )

    # Consent detection (before LLM call)
    consent_phrases = ["i consent", "yes", "i agree", "consent", "sure", "okay", "ok"]
    if message.strip().lower() in consent_phrases:
        intake = IntakeOutput(
            symptoms=[], duration=None, severity_clues=[], medications=[], allergies=[], consent=True
        )
        return intake

    response = llm.invoke(formatted_prompt)
    return parser.parse(response.content)
