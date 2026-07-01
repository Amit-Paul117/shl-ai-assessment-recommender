import re
from types import SimpleNamespace

from retriever.faiss_index import search
from llm.groq_client import generate_recommendation_reply as generate_response
from agent.compare import compare_assessments
from agent.conversation import (
    CLARIFY,
    COMPARE,
    RECOMMEND,
    REFINE,
    REFUSE,
    analyze_conversation,
)
from utils.query_corrector import correct_query


def filter_results(query, results):
    """
    Filter a recommendation set based on follow-up queries.
    """

    q = query.lower()

    # ---------------------------------
    # Duration Filter
    # ---------------------------------

    if "under" in q and "minute" in q:

        # Supports:
        # under 20 minutes
        # under 20.0 minutes
        # under 15 mins

        number = None

        match = re.search(r"\d+(\.\d+)?", q)

        if match:
            number = int(float(match.group()))

        if number is not None:

            filtered = []

            for assessment in results:

                duration = assessment.get("duration", "")

                if duration:

                    try:

                        minutes = int(duration.split()[0])

                        if 0 < minutes <= number:

                            filtered.append(
                                assessment
                            )

                    except (ValueError, IndexError):
                        continue

            return filtered

    # ---------------------------------
    # Entry Level
    # ---------------------------------

    if "entry" in q:

        return [

            assessment

            for assessment in results

            if any(

                "entry" in level.lower()

                for level in assessment.get(
                    "job_levels",
                    []
                )

            )

        ]

    # ---------------------------------
    # Graduate
    # ---------------------------------

    if "graduate" in q:

        return [

            assessment

            for assessment in results

            if any(

                "graduate" in level.lower()

                for level in assessment.get(
                    "job_levels",
                    []
                )

            )

        ]

    # ---------------------------------
    # Professional
    # ---------------------------------

    if "professional" in q or "proffesional" in q:

        return [

            assessment

            for assessment in results

            if any(

                "professional" in level.lower()

                for level in assessment.get(
                    "job_levels",
                    []
                )

            )

        ]

    return []


def _search_query(query):
    corrected_query = correct_query(query)

    return corrected_query, search(
        corrected_query,
        top_k=5
    )


def _message(role, content):
    return SimpleNamespace(
        role=role,
        content=content
    )


def _previous_recommendations(context):
    """
    Rebuild the prior recommendation set from the request payload.
    This keeps follow-up filtering stateless.
    """

    if context.previous_user_messages:
        query = " ".join(context.previous_user_messages)
    else:
        query = context.full_query

    corrected_query, assessments = _search_query(query)

    return corrected_query, assessments


def recommend(messages):
    """
    Main recommendation pipeline.
    """

    if isinstance(messages, str):
        messages = [_message("user", messages)]

    context = analyze_conversation(messages)

    # ----------------------------------
    # Off-topic
    # ----------------------------------

    if context.intent == REFUSE:
        return {
            "reply": (
                "I can only help with SHL assessment recommendations "
                "and comparisons."
            ),
            "recommendations": [],
            "end_of_conversation": True
        }

    # ----------------------------------
    # Clarification
    # ----------------------------------

    if context.intent == CLARIFY:
        return {
            "reply": context.clarification_question,
            "recommendations": [],
            "end_of_conversation": False
        }

    corrected_query = correct_query(context.latest_user_message)
    query = corrected_query.lower().strip()

    # ----------------------------------
    # Comparison Mode
    # ----------------------------------

    if context.intent == COMPARE:
        result = compare_assessments(context.latest_user_message)
        result["end_of_conversation"] = True

        return result

    # ----------------------------------
    # Follow-up Refinement
    # ----------------------------------

    if context.intent == REFINE:

        previous_query, previous_results = _previous_recommendations(context)
        filtered = filter_results(query, previous_results)

        if filtered:

            reply = generate_response(
                user_query=f"{previous_query} {query}",
                assessments=filtered
            )

            return {
                "reply": reply,
                "recommendations": filtered,
                "end_of_conversation": True
            }

        return {
            "reply": "None of the previously recommended assessments match your requested filter.",
            "recommendations": [],
            "end_of_conversation": True
        }
    # ----------------------------------
    # Fresh Search
    # ----------------------------------

    if context.intent == RECOMMEND:
        corrected_query, assessments = _search_query(context.full_query)
    else:
        corrected_query, assessments = _search_query(context.latest_user_message)

    # ----------------------------------
    # Apply filters even on fresh searches
    # ----------------------------------

    filtered = filter_results(corrected_query, assessments)

    if filtered:
        assessments = filtered

    if not assessments:

        return {
            "reply": "No matching assessments found.",
            "recommendations": [],
            "end_of_conversation": True
        }

    reply = generate_response(
        user_query=corrected_query,
        assessments=assessments
    )

    return {
        "reply": reply,
        "recommendations": assessments,
        "end_of_conversation": True
    }


if __name__ == "__main__":

    print("=" * 60)
    print("SHL AI Assessment Recommendation Agent")
    print("Type 'exit' to quit.")
    print("=" * 60)

    while True:

        query = input("\nAsk: ").strip()

        if query.lower() == "exit":
            print("\nGoodbye!")
            break

        result = recommend([_message("user", query)])

        print("\nAI Response\n")
        print(result["reply"])

        if result["recommendations"]:

            print("\nRecommended Assessments\n")

            for i, assessment in enumerate(
                result["recommendations"],
                start=1
            ):

                print("-" * 60)
                print(f"{i}. {assessment['name']}")
                print(f"URL: {assessment['url']}")

                if assessment.get("duration"):
                    print(f"Duration: {assessment['duration']}")

                if assessment.get("job_levels"):
                    print(
                        "Job Levels:",
                        ", ".join(
                            assessment["job_levels"]
                        )
                    )
