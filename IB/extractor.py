import os
import json
import glob
from dotenv import load_dotenv
from pathlib import Path
import google.generativeai as genai
import sys
sys.stdout.reconfigure(encoding='utf-8')

# -------------------------------------------------------------
# 1. Load API key
# -------------------------------------------------------------
load_dotenv()
API_KEY = os.getenv("extractor_api_key")
if not API_KEY:
    raise ValueError("Missing extractor_api_key in .env")

genai.configure(api_key=API_KEY)

MODEL = "gemini-flash-latest"

# -------------------------------------------------------------
# 2. Paths
# -------------------------------------------------------------
INFO_DIR = Path(r"D:\RAWIB\info")
INTEL_DIR = Path(r"D:\RAWIB\intelligence")
INTEL_FILE = INTEL_DIR / "intel.json"
INTEL_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------------------
# Chunk size
# -------------------------------------------------------------
CHUNK_SIZE = 12000

# -------------------------------------------------------------
# Read all files
# -------------------------------------------------------------
def read_all_files(directory: Path):
    data_chunks = []
    for file in glob.glob(str(directory / "**/*"), recursive=True):
        if os.path.isfile(file):
            try:
                with open(file, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read().strip()
                    if content:
                        data_chunks.append({"filename": os.path.basename(file), "content": content})
            except Exception:
                continue
    return data_chunks

# -------------------------------------------------------------
# Chunk helper
# -------------------------------------------------------------
def chunk_text(text: str, size: int):
    return [text[i:i+size] for i in range(0, len(text), size)]

# -------------------------------------------------------------
# Extract intelligence in chunks
# -------------------------------------------------------------
def extract_intelligence(files_data):
    combined_text = "\n\n".join(
        f"FILE: {x['filename']}\nCONTENT:\n{x['content']}"
        for x in files_data
    )

    chunks = chunk_text(combined_text, CHUNK_SIZE)
    all_items = []

    for i, chunk in enumerate(chunks):
        print(f"[Chunk {i+1}/{len(chunks)}] Extracting...")

        prompt = f"""
        You are an information–extraction engine.
        Extract every actionable piece of intelligence from the following text.
        Rewrite each piece cleanly. Remove noise.
        Output MUST be a JSON list of short text entries, no explanation.

        DATA:
        {chunk}
        """

        response = genai.GenerativeModel(MODEL).generate_content(prompt)
        raw = response.text.strip()

        try:
            items = json.loads(raw)
            if not isinstance(items, list):
                raise ValueError
        except Exception:
            items = [{"text": raw}]

        all_items.extend(items)

    return all_items

# -------------------------------------------------------------
# Save as plain JSON (no embedding)
# -------------------------------------------------------------
def save_vector_store(entries):
    with open(INTEL_FILE, "w", encoding="utf-8") as f:
        json.dump({"items": entries}, f, indent=2, ensure_ascii=False)
    print(f"[+] Intelligence saved → {INTEL_FILE}")

# -------------------------------------------------------------
# MAIN
# -------------------------------------------------------------
def main():
    files_data = read_all_files(INFO_DIR)

    if not files_data:
        print("No files found in info directory.")
        return

    print(f"Found {len(files_data)} files. Extracting intelligence...")

    extracted = extract_intelligence(files_data)

    save_vector_store(extracted)
    print(f"[✓] Completed. {len(extracted)} intelligence items stored.")

if __name__ == "__main__":
    main()
