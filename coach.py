import re
import os
from groq import Groq


def create_coach_chain(system_prompt: str):
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

    class GroqChain:
        def __init__(self, client, system_prompt):
            self.client = client
            self.system_prompt = system_prompt
            self.history = []

        def predict(self, input: str) -> str:
            self.history.append({"role": "user", "content": input})
            messages = [{"role": "system", "content": self.system_prompt}] + self.history
            response = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
            )
            reply = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": reply})
            return reply

    return GroqChain(client, system_prompt)


def parse_feedback(response: str) -> dict:
    result = {
        "score": None,
        "worked": [],
        "improve": [],
        "ideal": "",
        "followup": "",
        "raw": response,
    }

    score_match = re.search(r"(?:SCORE|اسکور):\s*(\d+)\s*/\s*10", response)
    if score_match:
        result["score"] = int(score_match.group(1))

    def extract_bullet_section(text, start_key, end_key):
        pattern = rf"{start_key}[:\s]*\n(.*?)(?={end_key})"
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if not match:
            return []
        lines = match.group(1).strip().split("\n")
        return [
            line.lstrip("-•* ").strip()
            for line in lines
            if line.strip() and not line.strip().startswith(("#", "="))
        ]

    def extract_text_section(text, start_key, end_key=None):
        if end_key:
            pattern = rf"{start_key}[:\s]*\n(.*?)(?={end_key})"
        else:
            pattern = rf"{start_key}[:\s]*\n(.*?)$"
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        return match.group(1).strip() if match else ""

    result["worked"] = extract_bullet_section(response, "WHAT WORKED", "NEEDS IMPROVEMENT")
    result["improve"] = extract_bullet_section(response, "NEEDS IMPROVEMENT", "IDEAL ANSWER")
    result["ideal"] = extract_text_section(response, "IDEAL ANSWER OUTLINE", "FOLLOW-UP QUESTION")
    result["followup"] = extract_text_section(response, "FOLLOW-UP QUESTION")

    if not result["worked"]:
        result["worked"] = extract_bullet_section(response, "کیا اچھا رہا", "بہتری")
    if not result["improve"]:
        result["improve"] = extract_bullet_section(response, "بہتری کی ضرورت", "مثالی")
    if not result["ideal"]:
        result["ideal"] = extract_text_section(response, "مثالی جواب", "اگلا سوال")
    if not result["followup"]:
        result["followup"] = extract_text_section(response, "اگلا سوال")

    return result
