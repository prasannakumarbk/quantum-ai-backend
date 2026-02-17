from openai import OpenAI
import os
import json
from dotenv import load_dotenv

# ----------------------------------
# Load environment first
# ----------------------------------
load_dotenv()

print("Loaded OpenAI Key:", os.getenv("OPENAI_API_KEY"))

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# ----------------------------------
# Fallback Rule-Based Generator
# ----------------------------------
def fallback_circuit(user_prompt: str):

    prompt_lower = user_prompt.lower()

    if "bell" in prompt_lower:
        return {
            "qubits": 2,
            "gates": [
                {"gate": "H", "target": 0},
                {"gate": "CX", "control": 0, "target": 1}
            ],
            "explanation": "Generated Bell state using rule-based fallback."
        }

    if "ghz" in prompt_lower:
        return {
            "qubits": 3,
            "gates": [
                {"gate": "H", "target": 0},
                {"gate": "CX", "control": 0, "target": 1},
                {"gate": "CX", "control": 0, "target": 2}
            ],
            "explanation": "Generated GHZ state using rule-based fallback."
        }

    return {
        "qubits": 1,
        "gates": [
            {"gate": "H", "target": 0}
        ],
        "explanation": "Generated simple superposition using fallback logic."
    }


# ----------------------------------
# Generate Circuit From AI
# ----------------------------------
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
  "explanation": "Short explanation."
}

Rules:
- Only use gates: H, X, CX
- No markdown
- No extra text
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0
        )

        print("✅ OpenAI raw response:", response)

        content = response.choices[0].message.content.strip()

        if content.startswith("```"):
            content = content.replace("```json", "").replace("```", "").strip()

        return json.loads(content)

    except Exception as e:
        print("❌ OpenAI Error:", e)
        print("⚠ Falling back to rule-based generator.")
        return fallback_circuit(user_prompt)


# ----------------------------------
# Optimize Circuit
# ----------------------------------
def optimize_circuit_with_ai(original_prompt, metrics):

    try:
        system_prompt = f"""
You are a quantum circuit optimizer.

Depth: {metrics['depth']}
Gate Count: {metrics['gate_count']}

Return ONLY valid JSON.
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": original_prompt}
            ],
            temperature=0
        )

        content = response.choices[0].message.content.strip()

        if content.startswith("```"):
            content = content.replace("```json", "").replace("```", "").strip()

        return json.loads(content)

    except Exception as e:
        print("❌ Optimization Error:", e)
        return fallback_circuit(original_prompt)


# ----------------------------------
# Research Report Generator
# ----------------------------------
def generate_research_report(prompt, metrics, mode):

    try:
        system_prompt = f"""
You are a quantum computing research assistant.

User Objective: {prompt}
Circuit Depth: {metrics['depth']}
Gate Count: {metrics['gate_count']}
Simulation Mode: {mode}

Write sections:
1. Objective
2. Circuit Design Strategy
3. Complexity Analysis
4. Noise Impact Discussion
5. Optimization Observations
6. Conclusion
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt}
            ],
            temperature=0.3
        )

        print("✅ Research report generated from OpenAI")

        return response.choices[0].message.content

    except Exception as e:
        print("❌ Research Report Error:", e)
        return "Research report generated using fallback mode (AI unavailable)."
