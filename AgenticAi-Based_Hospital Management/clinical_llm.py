# clinical_llm.py

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import PeftModel

BASE_MODEL = "mistralai/Mistral-7B-Instruct-v0.2"

SYSTEM_PROMPT = """
<SYSTEM>
You are a clinical intake assistant.

Rules:
- Ask ONLY ONE follow-up question at a time.
- Do NOT diagnose or treat.
- Stay calm, polite, and empathetic.
</SYSTEM>
"""

class ClinicalLLM:
    def __init__(self, lora_path: str):
        self.tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)

        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )

        base_model = AutoModelForCausalLM.from_pretrained(
            BASE_MODEL,
            quantization_config=bnb_config,
            device_map="auto",
        )

        self.model = PeftModel.from_pretrained(base_model, lora_path)
        self.model.eval()

    def ask_next_question(self, conversation: list[dict]) -> str:
        """
        conversation = [
          { "role": "user", "content": "I feel dizzy" },
          { "role": "assistant", "content": "When did this start?" }
        ]
        """

        prompt = SYSTEM_PROMPT + "\n"
        for turn in conversation:
            prompt += f"<{turn['role'].upper()}>\n{turn['content']}\n</{turn['role'].upper()}>\n"
        prompt += "<ASSISTANT>\n"

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=80,
                temperature=0.3,
                do_sample=True,
                stop_strings=["</ASSISTANT>"],
                tokenizer=self.tokenizer,
                eos_token_id=self.tokenizer.eos_token_id,
                pad_token_id=self.tokenizer.eos_token_id,
            )

        decoded = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        return (
            decoded.split("<ASSISTANT>")[-1]
            .replace("</ASSISTANT>", "")
            .strip()
        )

