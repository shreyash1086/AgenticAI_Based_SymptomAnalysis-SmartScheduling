import os
import json
import torch
from typing import List, Optional
from pydantic import BaseModel

from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

# =========================
# 1. Pydantic Schema
# =========================

class IntakeOutput(BaseModel):
    symptoms: List[str]
    duration: Optional[str]
    severity_clues: List[str]
    medications: List[str]
    allergies: List[str]
    consent: Optional[bool]
    chat_mode: Optional[str] = None


# =========================
# 2. Load Fine-tuned Model
# =========================

BASE_MODEL = "mistralai/Mistral-7B-Instruct-v0.2"
ADAPTER_PATH = "./finetuned_model"   # <-- your LoRA folder

tokenizer = AutoTokenizer.from_pretrained(
    BASE_MODEL,
    use_fast=True
)

base_model = AutoModelForCausalLM.from_pretrained(
    BASE_MODEL,
    torch_dtype=torch.float16,
    device_map="auto"
)

model = PeftModel.from_pretrained(
    base_model,
    ADAPTER_PATH
)

model.eval()


# =========================
# 3. Local LLM Wrapper
# =========================

class LocalChatLLM:
    def invoke(self, prompt: str):
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

        with torch.no_grad():
            output = model.generate(
                **inputs,
                max_new_tokens=300,
                temperature=0.2,      # low for JSON stability
                do_sample=False
            )

        text = tokenizer.decode(output[0], skip_special_tokens=True)

        class Response:
            def __init__(self, content):
                self.content = content

        return Response(text)


llm = LocalChatLLM()


# =========================
# 4. Prompt Template
# =========================

PROMPT_TEMPLATE = """
You are a medical intake assistant.

Your task is to extract structured information from the patient message.

Return ONLY a valid JSON object.
No explanation.
No markdown.
No extra text.

JSON schema:
{{
  "symptoms": [string],
  "duration": string or null,
  "severity_clues": [string],
  "medications": [string],
  "allergies": [string],
  "consent": boolean or null
}}

Patient message:
{message}
"""


# =========================
# 5. Intake Agent
# =========================

def run_intake_agent(message: str) -> IntakeOutput:
    print("[Intake Agent] Called")

    user_message_lower = message.lower().strip()
    greetings = ["hello", "hi", "hey", "good morning", "good evening"]

    if any(greet in user_message_lower for greet in greetings):
        return IntakeOutput(
            symptoms=[],
            duration=None,
            severity_clues=[],
            medications=[],
            allergies=[],
            consent=None
        )

    # Safety: trim long input
    message = message[:500]

    prompt = PROMPT_TEMPLATE.format(message=message)

    response = llm.invoke(prompt)
    raw = response.content

    print("RAW MODEL OUTPUT:\n", raw)

    # Remove prompt echo if model repeats it
    if "Patient message:" in raw:
        raw = raw.split("Patient message:")[-1]

    try:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        json_str = raw[start:end]

        data = json.loads(json_str)
        intake = IntakeOutput(**data)

    except Exception as e:
        print("[Intake Agent] JSON parsing failed:", e)
        intake = IntakeOutput(
            symptoms=[],
            duration=None,
            severity_clues=[],
            medications=[],
            allergies=[],
            consent=None
        )

    # Booking intent detection
    if "book" in user_message_lower or "appointment" in user_message_lower:
        intake.chat_mode = "BOOKING_FLOW"

    return intake


# =========================
# 6. Manual Test
# =========================

if __name__ == "__main__":
    test_message = (
        "I have had a severe headache for three days, "
        "taking paracetamol, no allergies. "
        "I agree to share my details."
    )

    result = run_intake_agent(test_message)
    print("\nFINAL PARSED OUTPUT:")
    print(result.model_dump())