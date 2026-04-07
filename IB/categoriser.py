import os
import json
import re
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
import sys
sys.stdout.reconfigure(encoding='utf-8')

# -------------------------------------------------------------
# 1. Load API Key
# -------------------------------------------------------------
load_dotenv()
API_KEY = os.getenv("categoriser_api_key")
if not API_KEY:
    raise ValueError("Missing categoriser_api_key in .env")

genai.configure(api_key=API_KEY)

MODEL = "gemini-flash-latest"

# -------------------------------------------------------------
# 2. Paths
# -------------------------------------------------------------
INTEL_FILE = Path(r"D:\RAWIB\intelligence\intel.json")
REFINED_FILE = Path(r"D:\RAWIB\intelligence\refined_intel.json")

# -------------------------------------------------------------
# Chunk settings
# -------------------------------------------------------------
BATCH_SIZE = 12   # number of items to send per LLM call

# -------------------------------------------------------------
# Helper: Extract date from text
# -------------------------------------------------------------
def extract_date(text):
    patterns = [
        r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}",
        r"\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*,\s+\d{4}"
    ]

    for p in patterns:
        match = re.search(p, text, flags=re.IGNORECASE)
        if match:
            try:
                return str(datetime.strptime(match.group(), "%B %d, %Y").date())
            except:
                try:
                    return str(datetime.strptime(match.group(), "%d %b, %Y").date())
                except:
                    pass
    return None

# -------------------------------------------------------------
# Helper: Category fallback
# -------------------------------------------------------------
def classify_category(text):
    t = text.lower()

    if any(k in t for k in ["manuscript", "revision", "review", "citation", "research"]):
        return "academic"

    if any(k in t for k in ["apply", "hiring", "intern", "position", "job"]):
        return "career"

    if any(k in t for k in ["ipo", "invest", "groww"]):
        return "finance"

    if any(k in t for k in ["2-step", "password", "security", "breach"]):
        return "security"

    if any(k in t for k in ["task", "complete", "submit", "within", "finish"]):
        return "task"

    return "misc"

# -------------------------------------------------------------
# Helper: Urgency score
# -------------------------------------------------------------
def compute_urgency(date_str):
    if not date_str:
        return 1

    today = datetime.today().date()
    try:
        target = datetime.strptime(date_str, "%Y-%m-%d").date()
        delta = (target - today).days
    except:
        return 1

    if delta <= 1:
        return 5
    if delta <= 5:
        return 4
    if delta <= 14:
        return 3
    if delta <= 30:
        return 2
    return 1

# -------------------------------------------------------------
# Parse ```json blocks
# -------------------------------------------------------------
def extract_from_block(text):
    block_pattern = r"```json(.*?)```"
    match = re.search(block_pattern, text, flags=re.DOTALL)
    if not match:
        return None
    block = match.group(1).strip()
    try:
        parsed = json.loads(block)
        if isinstance(parsed, list):
            return parsed
    except:
        return None
    return None

# -------------------------------------------------------------
# Normalize nested items
# -------------------------------------------------------------
def normalize_items(raw_items):
    clean_list = []

    for item in raw_items:

        if isinstance(item, str):
            nested = extract_from_block(item)
            clean_list.extend(nested if nested else [item])

        elif isinstance(item, dict):
            txt = item.get("text", "")
            nested = extract_from_block(txt)
            clean_list.extend(nested if nested else [txt])

    return clean_list

# -------------------------------------------------------------
# Split into batches for chunking
# -------------------------------------------------------------
def batch_items(items, batch_size):
    for i in range(0, len(items), batch_size):
        yield items[i:i + batch_size]

# -------------------------------------------------------------
# LLM batch categorization
# -------------------------------------------------------------
def categorise_batch(batch):
    prompt = f"""
    Categorize each item below.

    Return a JSON array.
    Each element should be:
    {{
      "text": "...",
      "category": "...",
      "summary": "...",
      "is_task": true/false
    }}

    ITEMS:
    {json.dumps(batch, indent=2)}
    """

    try:
        response = genai.GenerativeModel(MODEL).generate_content(prompt)
        raw = response.text.strip()
        data = json.loads(raw)
        return data
    except:
        # fallback local classification
        fallback = []
        for t in batch:
            fallback.append({
                "text": t,
                "category": classify_category(t),
                "summary": t[:120],
                "is_task": True if "submit" in t.lower() or "update" in t.lower() else False
            })
        return fallback

# -------------------------------------------------------------
# MAIN categorizer
# -------------------------------------------------------------
def main():
    if not INTEL_FILE.exists():
        raise FileNotFoundError(f"intel.json not found → {INTEL_FILE}")

    with open(INTEL_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)

    raw_items = raw.get("items", [])

    clean_items = normalize_items(raw_items)

    refined = []

    # Process in batches
    for batch in batch_items(clean_items, BATCH_SIZE):
        print(f"[Batch] Processing {len(batch)} items...")

        categorized = categorise_batch(batch)

        for entry in categorized:
            text = entry["text"]
            date = extract_date(text)
            urgency = compute_urgency(date)

            refined.append({
                "text": text,
                "category": entry.get("category"),
                "summary": entry.get("summary"),
                "is_task": entry.get("is_task"),
                "deadline": date,
                "urgency": urgency
            })

    # Save output
    with open(REFINED_FILE, "w", encoding="utf-8") as f:
        json.dump({"refined": refined}, f, indent=2, ensure_ascii=False)

    print(f"[✓] Refined intelligence saved → {REFINED_FILE}")
    print(f"Total processed: {len(refined)}")


if __name__ == "__main__":
    main()
