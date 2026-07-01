import os
from typing import List, Dict

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "llama-3.3-70b-versatile"


def _format_assessments(assessments: List[Dict]) -> str:
    """
    Convert retrieved assessments into a clean prompt.
    """

    if not assessments:
        return "No assessments."

    lines = []

    for i, a in enumerate(assessments, start=1):

        lines.append(
            f"""
Assessment {i}

Name: {a.get("name","")}
Test Type: {a.get("test_type","")}
Duration: {a.get("duration","")}
Job Levels: {", ".join(a.get("job_levels", []))}
Languages: {", ".join(a.get("languages", []))}
Description: {a.get("description","")}
URL: {a.get("url","")}
""".strip()
        )

    return "\n\n".join(lines)


def _call_llm(system_prompt: str, user_prompt: str) -> str:

    response = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    return response.choices[0].message.content.strip()


# ----------------------------------------------------------
# Recommendation
# ----------------------------------------------------------

def generate_recommendation_reply(
    user_query: str,
    assessments: List[Dict]
):

    prompt = f"""
User Request

{user_query}

Retrieved SHL Assessments

{_format_assessments(assessments)}

Instructions

- Recommend ONLY from the retrieved assessments.
- Never invent assessments.
- Briefly explain why each recommendation matches.
- Keep the same order as provided.
- If the catalog does not exactly satisfy the request,
  clearly state that and recommend the closest matches.
- Be concise.
"""

    system = """
You are an SHL Assessment recommendation expert.

Only use the supplied assessments.

Never hallucinate.

Never mention assessments not provided.

Return concise professional recommendations.
"""

    return _call_llm(system, prompt)


# ----------------------------------------------------------
# Comparison
# ----------------------------------------------------------

def generate_comparison_reply(
    first: Dict,
    second: Dict
):

    prompt = f"""
Assessment 1

{_format_assessments([first])}

Assessment 2

{_format_assessments([second])}

Compare these two assessments.

Explain:

- Purpose
- Skills measured
- Duration
- Job level
- When each is appropriate

Use ONLY the supplied information.

Do not invent details.
"""

    system = """
You are an SHL assessment expert.

Compare only the supplied assessments.

Never invent information.

If information is missing, say so.
"""

    return _call_llm(system, prompt)


# ----------------------------------------------------------
# Clarification
# ----------------------------------------------------------

def generate_clarification_reply(question: str):

    return question


# ----------------------------------------------------------
# Refusal
# ----------------------------------------------------------

def generate_refusal_reply():

    return (
        "I can only help with recommending, comparing, "
        "and explaining SHL assessments. "
        "Please ask a question related to SHL's assessment catalog."
    )