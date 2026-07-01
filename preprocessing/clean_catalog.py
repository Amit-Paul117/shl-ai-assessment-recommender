import json

INPUT_FILE = "data/catalog_raw.json"
OUTPUT_FILE = "data/catalog_clean.json"


with open(INPUT_FILE, "r", encoding="utf-8") as f:
    text = f.read()


cleaned = []

inside_string = False
escaped = False

for ch in text:

    if escaped:
        cleaned.append(ch)
        escaped = False
        continue

    if ch == "\\":
        cleaned.append(ch)
        escaped = True
        continue

    if ch == '"':
        inside_string = not inside_string
        cleaned.append(ch)
        continue

    if inside_string and ch in ("\n", "\r", "\t"):
        cleaned.append(" ")
    else:
        cleaned.append(ch)


cleaned_text = "".join(cleaned)


with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    f.write(cleaned_text)


print("Cleaning complete.")


try:
    data = json.loads(cleaned_text)

    print("✅ JSON VALID")
    print("Assessments:", len(data))

except json.JSONDecodeError as e:

    print("❌ Still invalid")
    print(e)