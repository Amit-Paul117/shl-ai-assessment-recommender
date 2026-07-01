from dataclasses import dataclass, field
from typing import List

from utils.query_corrector import correct_query

# -----------------------------
# Intent Constants
# -----------------------------

CLARIFY = "clarify"
RECOMMEND = "recommend"
REFINE = "refine"
COMPARE = "compare"
REFUSE = "refuse"


# -----------------------------
# Conversation Context
# -----------------------------

@dataclass
class ConversationContext:
    intent: str

    latest_user_message: str
    full_query: str

    previous_user_messages: List[str] = field(default_factory=list)
    previous_assistant_messages: List[str] = field(default_factory=list)

    clarification_needed: bool = False
    clarification_question: str = ""

    refinement: bool = False
    comparison: bool = False
    refusal: bool = False


# -----------------------------
# Keywords
# -----------------------------

COMPARE_WORDS = {
    "compare",
    "comparison",
    "difference",
    "vs",
    "versus"
}

REFINE_WORDS = {
    "add",
    "also",
    "include",
    "instead",
    "remove",
    "under",
    "over",
    "less",
    "more",
    "only",
    "except",
    "without",
    "replace"
}

OFF_TOPIC = {
    "salary",
    "employment law",
    "visa",
    "politics",
    "weather",
    "cricket",
    "movie",
    "football",
    "tax",
    "contract",
    "leave policy"
}


# -----------------------------
# Utility
# -----------------------------

def _latest_assistant_question(messages: List[str]) -> bool:
    """
    Returns True if the assistant's last message
    ended with a question.
    """

    if not messages:
        return False

    last = messages[-1].strip()

    return last.endswith("?")


def _needs_clarification(query: str) -> bool:
    """
    Decide whether we have enough information
    to recommend assessments.
    """

    q = query.lower()

    useful_words = [
        "developer",
        "engineer",
        "manager",
        "sales",
        "finance",
        "financial",
        "graduate",
        "entry",
        "leadership",
        "lead",
        "customer",
        "contact",
        "analyst",
        "network",
        "rust",
        "python",
        "java",
        "linux",
        "cloud",
        "aws",
        "azure"
    ]

    if any(word in q for word in useful_words):
        return False

    generic = [
        "assessment",
        "test",
        "recommend",
        "help",
        "solution"
    ]

    if any(word in q for word in generic):
        return True

    if len(q.split()) <= 3:
        return True

    return False


# -----------------------------
# Main Analyzer
# -----------------------------

def analyze_conversation(messages):

    user_messages = []
    assistant_messages = []

    for msg in messages:

        role = msg.role.lower().strip()

        if role == "user":
            user_messages.append(msg.content.strip())

        elif role == "assistant":
            assistant_messages.append(msg.content.strip())

    latest_user = user_messages[-1]

    # NEW: Correct typos before intent analysis
    corrected_latest = correct_query(latest_user)

    full_query = " ".join(user_messages)

    latest_lower = corrected_latest.lower()

    # -------------------------
    # Off-topic
    # -------------------------

    if any(word in latest_lower for word in OFF_TOPIC):

        return ConversationContext(
            intent=REFUSE,
            latest_user_message=corrected_latest,
            full_query=full_query,
            refusal=True,
            previous_user_messages=user_messages[:-1],
            previous_assistant_messages=assistant_messages,
        )

    # -------------------------
    # Compare
    # -------------------------

    if any(word in latest_lower for word in COMPARE_WORDS):

        return ConversationContext(
            intent=COMPARE,
            latest_user_message=corrected_latest,
            full_query=full_query,
            comparison=True,
            previous_user_messages=user_messages[:-1],
            previous_assistant_messages=assistant_messages,
        )

    # -------------------------
    # Refinement
    # -------------------------

    if len(user_messages) > 1:

        if any(word in latest_lower for word in REFINE_WORDS):

            return ConversationContext(
                intent=REFINE,
                latest_user_message=corrected_latest,
                full_query=full_query,
                refinement=True,
                previous_user_messages=user_messages[:-1],
                previous_assistant_messages=assistant_messages,
            )

        if _latest_assistant_question(assistant_messages):

            return ConversationContext(
                intent=RECOMMEND,
                latest_user_message=corrected_latest,
                full_query=full_query,
                previous_user_messages=user_messages[:-1],
                previous_assistant_messages=assistant_messages,
            )

    # -------------------------
    # Clarification
    # -------------------------

    if _needs_clarification(corrected_latest):

        return ConversationContext(
            intent=CLARIFY,
            latest_user_message=corrected_latest,
            full_query=full_query,
            clarification_needed=True,
            clarification_question=(
                "Could you tell me the role, hiring level, "
                "or job description so I can recommend the most "
                "appropriate SHL assessments?"
            ),
            previous_user_messages=user_messages[:-1],
            previous_assistant_messages=assistant_messages,
        )

    # -------------------------
    # Recommend
    # -------------------------

    return ConversationContext(
        intent=RECOMMEND,
        latest_user_message=corrected_latest,
        full_query=full_query,
        previous_user_messages=user_messages[:-1],
        previous_assistant_messages=assistant_messages,
    )