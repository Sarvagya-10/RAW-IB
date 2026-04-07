import os
import json
from pathlib import Path
from datetime import datetime, date
from difflib import SequenceMatcher
from dotenv import load_dotenv
import google.generativeai as genai
import sys
sys.stdout.reconfigure(encoding='utf-8')

# ---------------------- CONFIG ----------------------
load_dotenv()
API_KEY = os.getenv("strategist_api_key")
if not API_KEY:
    raise ValueError("Missing strategist_api_key in .env")

genai.configure(api_key=API_KEY)
MODEL = "gemini-flash-latest"

REFINED_FILE = Path(r"D:\RAWIB\intelligence\refined_intel.json")
STRATEGY_FILE = Path(r"D:\RAWIB\current_strategy.txt")

MAX_CHARS = 12000  # safe chunk size for LLM

# ---------------------- HELPERS ----------------------
def load_existing_strategy():
    if STRATEGY_FILE.exists():
        return STRATEGY_FILE.read_text(encoding="utf-8")
    return ""

TODAY_STR = date.today().isoformat()

def chunk_text(text: str, max_chars):
    """Chunk a long string into pieces < max_chars (LOCAL, not LLM)."""
    chunks = []
    buf = ""
    for line in text.split("\n"):
        if len(buf) + len(line) + 2 > max_chars:
            chunks.append(buf)
            buf = ""
        buf += line + "\n"
    if buf:
        chunks.append(buf)
    return chunks

def is_similar(a: str, b: str, threshold=0.82):
    """Detect duplication using fuzzy matching."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() > threshold

def dedupe_intel(intel_list):
    """Remove near-duplicate tasks before strategizing."""
    cleaned = []
    for item in intel_list:
        if not any(is_similar(item, existing) for existing in cleaned):
            cleaned.append(item)
    return cleaned

def status_of_task(deadline):
    """Return status tag: OVERDUE / TODAY / UPCOMING"""
    if not deadline:
        return ""

    try:
        d = datetime.strptime(deadline, "%Y-%m-%d").date()
    except:
        return ""

    today = date.today()

    if d < today:
        return "[OVERDUE]"
    if d == today:
        return "[TODAY]"
    if (d - today).days <= 3:
        return "[URGENT]"
    return ""

def generate_tactical_list(refined):
    """Create 'Today's Tactical Action List' section automatically."""
    today = date.today()
    tactical = []

    for item in refined:
        deadline = item.get("deadline")
        urgency = item.get("urgency")
        text = item.get("text")

        if not text:
            continue

        # Eligible if:
        # 1) deadline today or overdue
        # 2) urgency >= 4
        eligible = False

        if deadline:
            try:
                d = datetime.strptime(deadline, "%Y-%m-%d").date()
                if d <= today:
                    eligible = True
            except:
                pass

        if urgency >= 4:
            eligible = True

        if eligible:
            tag = status_of_task(deadline)
            tactical.append(f"- {tag} {text}")

    if not tactical:
        return "No critical actions for today."

    return "\n".join(tactical)


# ---------------------- MAIN STRATEGY ENGINE ----------------------
def main():
    if not REFINED_FILE.exists():
        raise FileNotFoundError(f"{REFINED_FILE} missing.")

    refined_data = json.loads(REFINED_FILE.read_text(encoding="utf-8"))
    refined = refined_data.get("refined", [])

    # 1. Create tactical list BEFORE LLM call
    tactical_section = generate_tactical_list(refined)

    # 2. Prepare deduped intel for strategizing
    intel_sentences = [
        f"{item['text']} (urgency {item['urgency']}, deadline {item['deadline']})"
        for item in refined
    ]
    intel_sentences = dedupe_intel(intel_sentences)

    combined_intel = "\n".join(intel_sentences)
    intel_chunks = chunk_text(combined_intel, MAX_CHARS)

    merged_intel_text = "\n".join(intel_chunks)

    existing_strategy = load_existing_strategy()

    # ---------------------- ONE LLM CALL ONLY ----------------------
    prompt = f"""
You are a strategic execution engine.

CURRENT DATE (AUTHORITATIVE — DO NOT GUESS):
---------------------------------------------------
{TODAY_STR}

THESE ARE TODAY'S CRITICAL ACTIONS (auto-generated):
---------------------------------------------------
{tactical_section}

REFINED INTELLIGENCE (DE-DUPED):
---------------------------------------------------
{merged_intel_text}

EXISTING STRATEGY:
---------------------------------------------------
{existing_strategy}

YOUR TASK:
1. Update the existing strategy WITHOUT deleting valid long-term goals.
2. Merge new intelligence into the plan INTELLIGENTLY.
3. Detect duplicates and DO NOT repeat tasks already present.
4. Update task statuses (OVERDUE, TODAY, URGENT).
5. Preserve the structure of existing content.
6. Add missing SMART details only where needed.
7. Add a section titled: "Today's Tactical Action List" at the very top.
8. Produce a SINGLE updated unified strategy text.

Return ONLY the updated strategy.
"""

    try:
        response = genai.GenerativeModel(MODEL).generate_content(prompt)
        updated_strategy = response.text.strip()
    except Exception as e:
        print("\n[!] LLM FAILED. Using fallback.\n")
        updated_strategy = (
            "Today's Tactical Action List:\n" +
            tactical_section +
            "\n\n" +
            existing_strategy
        )

    STRATEGY_FILE.write_text(updated_strategy, encoding="utf-8")

    print(f"[✓] Strategy updated → {STRATEGY_FILE}")
    print(f"[+] Length: {len(updated_strategy.splitlines())} lines")


if __name__ == "__main__":
    main()
