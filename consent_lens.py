#!/usr/bin/env python3
"""
Consent Lens — Offline Hidden Impact Analyzer

Usage:
    python3 consent_lens.py <text_file>
"""

import sys
import json
import subprocess
import threading
import itertools
import time
from textwrap import dedent

MODEL = "phi"   # fast & reliable on CPU


# ---------------- Spinner ----------------

def spinner(stop_event):
    for c in itertools.cycle("|/-\\"):
        if stop_event.is_set():
            break
        print(f"\r⏳ Analyzing consent text... {c}", end="", flush=True)
        time.sleep(0.1)
    print("\r", end="", flush=True)


# ---------------- JSON Extraction ----------------

def extract_json(text: str) -> dict:
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end < start:
        print("\n❌ No JSON object found in model output.\n")
        print(text)
        sys.exit(1)

    json_text = text[start:end + 1]

    try:
        return json.loads(json_text)
    except json.JSONDecodeError:
        print("\n❌ Extracted text is not valid JSON.\n")
        print(json_text)
        sys.exit(1)


# ---------------- Ollama Call ----------------

def call_ollama(prompt: str) -> dict:
    stop_event = threading.Event()
    t = threading.Thread(target=spinner, args=(stop_event,))
    t.start()

    try:
        process = subprocess.run(
            ["ollama", "run", MODEL],
            input=prompt,
            text=True,
            capture_output=True,
            check=True
        )
    except subprocess.CalledProcessError as e:
        stop_event.set()
        t.join()
        print("\n❌ Failed to run Ollama:\n")
        print(e.stderr)
        sys.exit(1)

    stop_event.set()
    t.join()

    raw_output = process.stdout.strip()
    return extract_json(raw_output)


# ---------------- Core Logic ----------------

def analyze_consent(text: str) -> dict:
    prompt = dedent(f"""
    You are Consent Lens, an offline consent and permission impact analyzer.

    STRICT RULES:
    - Do NOT summarize
    - Do NOT rewrite the text
    - Do NOT explain your reasoning outside JSON
    - Return ONLY a single JSON object
    - No markdown, no extra text

    REQUIRED JSON FORMAT:
    {{
      "hidden_permissions": [],
      "data_or_control_given": [],
      "long_term_consequences": [],
      "can_user_refuse_safely": "Yes | No | Unclear",
      "risk_level": "Low | Medium | High",
      "reasoning": ""
    }}

    TEXT TO ANALYZE:
    \"\"\"{text}\"\"\"
    """)

    return call_ollama(prompt)


# ---------------- Output ----------------

def print_report(result: dict):
    print("\n🛡️  CONSENT LENS REPORT")
    print("=" * 45)

    print("\n🔍 Hidden Permissions:")
    for item in result["hidden_permissions"]:
        print(f"  • {item}")

    print("\n📦 Data / Control Given:")
    for item in result["data_or_control_given"]:
        print(f"  • {item}")

    print("\n⏳ Long-Term Consequences:")
    for item in result["long_term_consequences"]:
        print(f"  • {item}")

    print("\n🚦 Can User Refuse Safely:")
    print(f"  {result['can_user_refuse_safely']}")

    print("\n⚠️  Risk Level:")
    print(f"  {result['risk_level']}")

    print("\n🧠 Reasoning:")
    print(f"  {result['reasoning']}")

    print("\n" + "=" * 45)


# ---------------- Main ----------------

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 consent_lens.py <text_file>")
        sys.exit(1)

    try:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            text = f.read().strip()
    except FileNotFoundError:
        print("❌ Input file not found.")
        sys.exit(1)

    if not text:
        print("❌ Input file is empty.")
        sys.exit(1)

    result = analyze_consent(text)
    print_report(result)


if __name__ == "__main__":
    main()
