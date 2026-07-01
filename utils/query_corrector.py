import difflib
import json
import re

# -----------------------------
# Load SHL catalog
# -----------------------------

with open("data/catalog.json", "r", encoding="utf-8") as f:
    catalog = json.load(f)

# -----------------------------
# Base vocabulary
# -----------------------------

vocabulary = {
    # Programming
    "python",
    "java",
    "javascript",
    "c",
    "c++",
    "php",
    "drupal",
    "salesforce",
    "selenium",
    "linux",
    "cloud",
    "aws",
    "azure",
    "network",

    # Roles
    "developer",
    "developers",
    "engineer",
    "engineers",
    "manager",
    "managers",
    "analyst",
    "scientist",

    # Hiring
    "graduate",
    "entry",
    "professional",
    "mid",
    "senior",
    "junior",
    "candidate",
    "candidates",
    "role",
    "roles",
    "hiring",
    "hire",

    # Assessment words
    "assessment",
    "assessments",
    "recommend",
    "recommended",
    "recommendation",
    "recommendations",
    "test",
    "tests",

    # Skills
    "programming",
    "coding",
    "software",
    "technical",
    "personality",
    "behavioural",
    "behavioral",
    "cognitive",
    "aptitude",
    "finance",
    "financial",
    "sales",
    "science",
    "data",

    # Refinement words
    "under",
    "over",
    "less",
    "more",
    "only",
    "except",
    "without",
    "include",
    "remove",
    "replace",
    "add",
    "also",

    # Duration words
    "minute",
    "minutes",
    "min",
    "mins"
}

# -----------------------------
# Add assessment names
# -----------------------------

for assessment in catalog:

    name = assessment.get("name", "").lower()

    words = re.findall(r"[a-zA-Z0-9+#.]+", name)

    vocabulary.update(words)


# -----------------------------
# Query Corrector
# -----------------------------

def correct_query(query):
    """
    Correct spelling mistakes using difflib.
    Numbers are preserved.
    """

    words = re.findall(r"[a-zA-Z0-9+#.]+", query.lower())

    corrected = []

    for word in words:

        # Preserve numbers
        if word.replace(".", "").isdigit():
            corrected.append(word)
            continue

        # Already correct
        if word in vocabulary:
            corrected.append(word)
            continue

        match = difflib.get_close_matches(
            word,
            vocabulary,
            n=1,
            cutoff=0.60
        )

        if match:
            corrected.append(match[0])
        else:
            corrected.append(word)

    return " ".join(corrected)


# -----------------------------
# Local Testing
# -----------------------------

if __name__ == "__main__":

    while True:

        q = input("Query: ")

        if q.lower() == "exit":
            break

        print("Corrected:", correct_query(q))