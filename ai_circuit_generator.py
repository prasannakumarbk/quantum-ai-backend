from openai import OpenAI
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_circuit_from_ai(user_prompt: str):

    system_prompt = """
You are an advanced quantum circuit designer.

Return ONLY valid JSON in this format:

{
  "qubits": 3,
  "gates": [
    {"gate": "H", "target": 0},
    {"gate": "CX", "control": 0, "target": 1}
  ],
  "explanation": "Short explanation of what the circuit does."
}

Rules:
- Only use gates: H, X, CX
- No markdown
- No extra text
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0
    )

    content = response.choices[0].message.content.strip()

    if content.startswith("```"):
        content = content.replace("```json", "")
        content = content.replace("```", "")
        content = content.strip()

    return json.loads(content)
