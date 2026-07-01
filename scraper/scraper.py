import requests
import os
import re
import json

URL = "https://tcp-us-prod-rnd.shl.com/voiceRater/shl-ai-hiring/shl_product_catalog.json"

print("Downloading catalog...")

response = requests.get(URL)

text = response.text

# Fix newline inside quoted strings
text = re.sub(r'"\s*\n\s*', ' ', text)

os.makedirs("data", exist_ok=True)

with open("data/catalog_fixed.json", "w", encoding="utf-8") as f:
    f.write(text)

print("Saved cleaned catalog.")

# Try parsing it
with open("data/catalog_fixed.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Success!")
print("Assessments:", len(data))