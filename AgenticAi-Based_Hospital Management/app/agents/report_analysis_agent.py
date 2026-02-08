from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
import os

from app.models.report_schemas import ReportAnalysisOutput


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
)

parser = PydanticOutputParser(pydantic_object=ReportAnalysisOutput)

prompt = ChatPromptTemplate.from_template(
    """
You are a medical report extraction agent.

Task:
- Extract ONLY factual information from the doctor's report.
- Do NOT infer or diagnose.
- Do NOT add new information.

Doctor Report:
{report_text}

{format_instructions}
"""
)


def run_report_analysis_agent(report_text: str):
    print("[Report Analysis Agent] This agent has been called.")
    try:
        # 1️⃣ Build formatted prompt
        formatted_prompt = prompt.format_prompt(
            report_text=report_text,
            format_instructions=parser.get_format_instructions()
        )

        # 2️⃣ Invoke LLM
        response = llm.invoke(formatted_prompt)

        # 3️⃣ Parse structured output
        parsed_output = parser.parse(response.content)

        return parsed_output

    except Exception as e:
        # 🔒 Catch-all safety net (parsing / formatting issues)
        print(f"⚠️ Report analysis failed: {e}")

        return ReportAnalysisOutput(
            diagnosis="UNKNOWN (analysis failed)",
            confirmed_symptoms=[],
            medications=[],
            follow_up_instructions=report_text
        )
