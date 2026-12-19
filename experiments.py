"""
Prompt Engineering Experiments Runner
-------------------------------------
Runs 12 side-by-side prompt engineering experiments (weak vs. improved prompts)
using either Google Gemini or Groq API keys loaded securely from `.env`.

Usage examples:
    python experiments.py --list
    python experiments.py --id 1
    python experiments.py --id 4 --provider gemini --mode both
    python experiments.py --all --provider groq --output outputs/results.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"
DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"
REQUEST_TIMEOUT_SECONDS = 60

EXPERIMENTS: list[dict[str, Any]] = [
    {
        "id": 1,
        "title": "Zero-Shot vs Few-Shot Classification (Sentiment)",
        "techniques": ["zero-shot", "few-shot", "constraints"],
        "goal": "Classify short customer reviews accurately as Positive, Negative, Neutral, or Mixed.",
        "weak_prompt": (
            "Tell me the sentiment of this review: "
            "'The camera is great, honestly the best I've used, "
            "but the battery dies by 2 PM.'"
        ),
        "improved_prompt": (
            "Classify the sentiment of the customer review below into exactly one label: "
            "Positive, Negative, Neutral, or Mixed.\n\n"
            "Examples:\n"
            "Review: 'Fast delivery and the packaging was spotless!' -> Positive\n"
            "Review: 'Stopped working on day two and support ignored me.' -> Negative\n"
            "Review: 'The package arrived on Tuesday.' -> Neutral\n"
            "Review: 'Great display quality, though the speakers sound tinny.' -> Mixed\n\n"
            "Now classify:\n"
            "Review: 'The camera is great, honestly the best I've used, "
            "but the battery dies by 2 PM.'\n"
            "Output format: <Label> | <1-sentence reason>"
        ),
    },
    {
        "id": 2,
        "title": "Role Prompting (Senior AI Engineer)",
        "techniques": ["role", "constraints"],
        "goal": "Get actionable, production-grade architecture guidance for a RAG chatbot.",
        "weak_prompt": "How do I make a chatbot using my PDF files?",
        "improved_prompt": (
            "Act as a Senior AI Engineer with 8+ years of experience deploying production "
            "LLM systems. A junior developer wants to build a PDF Q&A chatbot for 500 internal "
            "company documents.\n\n"
            "Provide a practical architecture blueprint covering:\n"
            "1. Document ingestion & chunking strategy (with recommended chunk size/overlap)\n"
            "2. Embedding model & vector store choice (include 1 free/open-source option)\n"
            "3. Retrieval + reranking approach\n"
            "4. Top 3 common production pitfalls and how to prevent them\n\n"
            "Keep the tone direct and pragmatic. Use bullet points under 250 words total."
        ),
    },
    {
        "id": 3,
        "title": "Chain-of-Thought Reasoning (Maths Word Problem)",
        "techniques": ["chain-of-thought", "self-critique"],
        "goal": "Prevent arithmetic shortcuts and catch calculation mistakes on a multi-step word problem.",
        "weak_prompt": (
            "A store sells a jacket for $120. It gives a 25% discount, then charges 10% tax "
            "on the discounted price. A customer uses a $15 gift card at the end. How much "
            "do they pay?"
        ),
        "improved_prompt": (
            "Solve the following math word problem step by step. Show each intermediate "
            "calculation clearly before stating the final answer.\n\n"
            "Problem: A store sells a jacket for $120. It gives a 25% discount, then charges "
            "10% tax on the discounted price. A customer uses a $15 gift card at the end. "
            "How much do they pay?\n\n"
            "After solving, perform a quick verification check by reversing the final step "
            "to confirm the arithmetic is correct.\n"
            "End with: Final Answer: $<amount>"
        ),
    },
    {
        "id": 4,
        "title": "Structured Output (JSON Extraction from Text)",
        "techniques": ["structured output", "constraints"],
        "goal": "Extract reliable, schema-compliant JSON from unstructured meeting notes.",
        "weak_prompt": (
            "Pull out the important details from this note: "
            "'Met Priya on 14 Jan 2026 about the mobile app launch. She will finish the "
            "checkout UI by 20 Jan. Budget approved is $4,500. Karthik still needs to send "
            "API docs.'"
        ),
        "improved_prompt": (
            "Extract information from the meeting note below into valid JSON ONLY "
            "(no markdown fences, no commentary).\n\n"
            "Schema:\n"
            "{\n"
            '  "date": "YYYY-MM-DD or null",\n'
            '  "topic": "string",\n'
            '  "budget_usd": number or null,\n'
            '  "action_items": [\n'
            '    {"owner": "string", "task": "string", "due_date": "YYYY-MM-DD or null"}\n'
            "  ]\n"
            "}\n\n"
            "Meeting note: 'Met Priya on 14 Jan 2026 about the mobile app launch. She will "
            "finish the checkout UI by 20 Jan. Budget approved is $4,500. Karthik still "
            "needs to send API docs.'"
        ),
    },
    {
        "id": 5,
        "title": "Summarisation with Length Constraint",
        "techniques": ["constraints", "structured output"],
        "goal": "Produce a tight, scannable executive summary without losing core metrics.",
        "weak_prompt": (
            "Summarize this text: "
            "Our Q3 web platform migration moved 1.2 million monthly active users from a "
            "monolithic server to containerized microservices. Average API latency dropped "
            "from 640 ms to 210 ms, and checkout conversion increased by 4.2%. However, "
            "cloud infrastructure spending rose 18% during parallel operation, and two "
            "brief outages totaling 14 minutes occurred in week two due to misconfigured "
            "autoscaling thresholds. Engineering recommends decommissioning legacy nodes "
            "in Q4 to recover 60% of the extra cloud cost."
        ),
        "improved_prompt": (
            "Summarize the Q3 migration report below for a busy VP of Engineering.\n\n"
            "Constraints:\n"
            "- Maximum 50 words total\n"
            "- Exactly 3 bullet points: Impact, Risk/Issue, Next Step\n"
            "- Preserve all key numeric metrics\n"
            "- No introductory or closing sentences\n\n"
            "Report:\n"
            "Our Q3 web platform migration moved 1.2 million monthly active users from a "
            "monolithic server to containerized microservices. Average API latency dropped "
            "from 640 ms to 210 ms, and checkout conversion increased by 4.2%. However, "
            "cloud infrastructure spending rose 18% during parallel operation, and two "
            "brief outages totaling 14 minutes occurred in week two due to misconfigured "
            "autoscaling thresholds. Engineering recommends decommissioning legacy nodes "
            "in Q4 to recover 60% of the extra cloud cost."
        ),
    },
    {
        "id": 6,
        "title": "Translation with Tone Control (English to Friendly Tanglish)",
        "techniques": ["role", "few-shot", "constraints"],
        "goal": "Translate English into natural, warm, everyday Tanglish without sounding robotic.",
        "weak_prompt": (
            "Translate this to Tanglish: "
            "'Hey, don't worry about the missed deadline. Take a short break, grab a coffee, "
            "and let's finish it together tomorrow morning.'"
        ),
        "improved_prompt": (
            "Act as a friendly Tamil tech colleague writing a WhatsApp message.\n"
            "Translate the English text below into natural, casual Tanglish "
            "(Tamil words written in English script, mixed smoothly with common English words).\n\n"
            "Tone examples:\n"
            "- 'Can you check this later?' -> 'Free ah irukum podhu idha konjam check panriya?'\n"
            "- 'Good job on the demo!' -> 'Demo semma super ah poyiruchu bro, well done!'\n\n"
            "Constraints:\n"
            "- Use English letters only (no Tamil Unicode script)\n"
            "- Keep it supportive, natural, and conversational (not formal textbook Tamil)\n"
            "- Output only the translated message\n\n"
            "English text: 'Hey, don't worry about the missed deadline. Take a short break, "
            "grab a coffee, and let's finish it together tomorrow morning.'"
        ),
    },
    {
        "id": 7,
        "title": "Code Generation with Constraints (Python Function + Tests)",
        "techniques": ["constraints", "self-critique"],
        "goal": "Generate clean, typed, edge-case-safe Python code alongside runnable pytest unit tests.",
        "weak_prompt": "Write a python function to check if a string is a palindrome.",
        "improved_prompt": (
            "Write a Python 3.11+ function `is_palindrome(text: str) -> bool` and matching "
            "`pytest` unit tests.\n\n"
            "Requirements:\n"
            "- Ignore case, spaces, and punctuation (alphanumeric characters only)\n"
            "- Handle edge cases: empty string, whitespace-only, punctuation-only, Unicode letters\n"
            "- Include type hints and a concise Google-style docstring\n"
            "- Raise `TypeError` if input is not a `str`\n"
            "- Do not use external libraries inside the implementation\n\n"
            "Tests must cover: normal palindromes, non-palindromes, mixed case with punctuation, "
            "empty string, single character, and invalid input type.\n"
            "Before finalizing, double-check that every test passes against your implementation."
        ),
    },
    {
        "id": 8,
        "title": "Code Debugging Prompt",
        "techniques": ["chain-of-thought", "role", "self-critique"],
        "goal": "Diagnose the exact root cause of a subtle Python bug instead of just patching symptoms.",
        "weak_prompt": (
            "Fix this code:\n"
            "def add_item(item, cart=[]):\n"
            "    cart.append(item)\n"
            "    return cart\n"
            "print(add_item('apple'))\n"
            "print(add_item('banana'))"
        ),
        "improved_prompt": (
            "Act as a Senior Python Reviewer mentoring a beginner.\n\n"
            "Buggy code:\n"
            "```python\n"
            "def add_item(item, cart=[]):\n"
            "    cart.append(item)\n"
            "    return cart\n\n"
            "print(add_item('apple'))\n"
            "print(add_item('banana'))\n"
            "```\n\n"
            "Observed output:\n"
            "`['apple']`\n"
            "`['apple', 'banana']` (Expected: `['banana']` for the second call)\n\n"
            "Respond with:\n"
            "1. Step-by-step explanation of why this happens in Python\n"
            "2. The minimal corrected code\n"
            "3. A self-check verifying what happens when an explicit list IS passed in\n"
            "4. One general rule to avoid this class of bug"
        ),
    },
    {
        "id": 9,
        "title": "Creative Writing with Style Constraints",
        "techniques": ["role", "constraints", "self-critique"],
        "goal": "Write vivid, atmospheric micro-fiction without cliches or bloated phrasing.",
        "weak_prompt": "Write a short story about a rainy evening at a tea shop.",
        "improved_prompt": (
            "Act as a literary short-fiction author known for understated, sensory writing.\n"
            "Write a micro-story set at a small roadside tea shop during a monsoon evening.\n\n"
            "Constraints:\n"
            "- 120 to 150 words exact target range\n"
            "- Second-person point of view ('you')\n"
            "- Include at least three sensory details (sound, smell, temperature)\n"
            "- Do NOT use the words: magical, cozy, symphony, dancing, whispered\n"
            "- End with a quiet, hopeful final line\n\n"
            "After drafting, internally check that none of the banned words appear."
        ),
    },
    {
        "id": 10,
        "title": "Data Analysis Explanation for Beginners",
        "techniques": ["role", "constraints", "few-shot"],
        "goal": "Explain a statistical concept clearly to a non-technical beginner using an analogy.",
        "weak_prompt": "Explain p-value and statistical significance.",
        "improved_prompt": (
            "Act as a friendly data analytics mentor teaching a college student with zero "
            "statistics background.\n\n"
            "Explain `p-value` and `statistical significance` using a simple everyday example "
            "(like flipping a coin or testing a new button color on a website).\n\n"
            "Follow this style for technical terms:\n"
            "Example: 'Mean = average; Median = the middle value when everything is lined up "
            "smallest to largest (better when one billionaire walks into the room).'\n\n"
            "Structure:\n"
            "1. One-sentence plain-English definition\n"
            "2. Real-world analogy (max 80 words)\n"
            "3. What `p < 0.05` does NOT mean (1 common myth busted)\n"
            "Avoid formulas and Greek symbols."
        ),
    },
    {
        "id": 11,
        "title": "Interview Preparation Q&A Generation",
        "techniques": ["role", "structured output", "self-critique"],
        "goal": "Generate realistic, tiered mock interview questions with rubric-style model answers.",
        "weak_prompt": "Give me Python interview questions and answers.",
        "improved_prompt": (
            "Act as a hiring manager conducting a technical screen for a Junior Python / "
            "Backend Developer role.\n\n"
            "Generate 3 interview questions progressing in difficulty (Easy, Medium, Hard) "
            "covering core Python, REST APIs, and SQL/performance.\n\n"
            "For each question use this exact format:\n"
            "- **Difficulty**: Easy | Medium | Hard\n"
            "- **Question**: <realistic scenario-based question>\n"
            "- **Strong Answer**: <concise 3-4 sentence answer>\n"
            "- **Red Flag**: <common mistake or weak answer interviewers watch out for>\n"
            "- **Follow-up**: <one probing follow-up question>\n\n"
            "Ensure questions test applied understanding, not trivia memorization."
        ),
    },
    {
        "id": 12,
        "title": "RAG Grounded Prompt (Cite Sources & Refuse Missing Info)",
        "techniques": ["grounding", "constraints", "structured output"],
        "goal": "Eliminate hallucinations by forcing strict adherence to provided context with citations.",
        "weak_prompt": (
            "Based on our company policy, how many paid vacation days do employees get "
            "and what is the parental leave duration?\n\n"
            "Policy: Full-time employees receive 18 paid vacation days per year, accruing "
            "at 1.5 days per month. Unused days up to 5 may carry over to the next year."
        ),
        "improved_prompt": (
            "Answer the user's question using ONLY the provided context snippets. "
            "Do NOT use outside knowledge or make assumptions.\n\n"
            "Rules:\n"
            "1. Cite the source ID in brackets after every factual claim, e.g. [DOC-1].\n"
            "2. If any part of the question is NOT answered by the context, explicitly write: "
            "'Not found in the provided context.' for that part.\n"
            "3. Respond using this format:\n"
            "   - Answer: <grounded answer>\n"
            "   - Missing Information: <missing items or 'None'>\n"
            "   - Sources Used: <list of cited IDs>\n\n"
            "Context:\n"
            "[DOC-1] Full-time employees receive 18 paid vacation days per year, accruing "
            "at 1.5 days per month.\n"
            "[DOC-2] Up to 5 unused vacation days may carry over into the next calendar year.\n\n"
            "Question: How many paid vacation days do employees get, how many can carry over, "
            "and what is the parental leave duration?"
        ),
    },
]


def call_gemini(prompt: str, api_key: str, model: str) -> str:
    """Call the Google Gemini REST API generateContent endpoint."""
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4},
    }
    response = requests.post(
        url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT_SECONDS
    )
    response.raise_for_status()
    data = response.json()

    candidates = data.get("candidates", [])
    if not candidates:
        raise RuntimeError(f"Gemini returned no candidates: {data}")
    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(part.get("text", "") for part in parts).strip()
    if not text:
        raise RuntimeError(f"Gemini returned empty text: {data}")
    return text


def call_groq(prompt: str, api_key: str, model: str) -> str:
    """Call the Groq OpenAI-compatible chat completions endpoint."""
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.4,
    }
    response = requests.post(
        url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT_SECONDS
    )
    response.raise_for_status()
    data = response.json()

    choices = data.get("choices", [])
    if not choices:
        raise RuntimeError(f"Groq returned no choices: {data}")
    text = choices[0].get("message", {}).get("content", "").strip()
    if not text:
        raise RuntimeError(f"Groq returned empty text: {data}")
    return text


def resolve_provider(requested: str | None) -> tuple[str, str, str]:
    """Resolve (provider_name, api_key, model) from CLI arg and environment variables."""
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()

    # Ignore placeholder values copied directly from .env.example
    if gemini_key == "your_gemini_api_key_here":
        gemini_key = ""
    if groq_key == "your_groq_api_key_here":
        groq_key = ""

    gemini_model = os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL
    groq_model = os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL).strip() or DEFAULT_GROQ_MODEL

    if requested == "gemini":
        if not gemini_key:
            raise ValueError(
                "GEMINI_API_KEY is missing in your .env file. "
                "Get a free key at https://aistudio.google.com/apikey"
            )
        return "gemini", gemini_key, gemini_model

    if requested == "groq":
        if not groq_key:
            raise ValueError(
                "GROQ_API_KEY is missing in your .env file. "
                "Get a free key at https://console.groq.com/keys"
            )
        return "groq", groq_key, groq_model

    # Auto-detect available provider
    if gemini_key:
        return "gemini", gemini_key, gemini_model
    if groq_key:
        return "groq", groq_key, groq_model

    raise ValueError(
        "No API key found. Copy .env.example to .env and set either "
        "GEMINI_API_KEY or GROQ_API_KEY."
    )


def run_prompt(provider: str, api_key: str, model: str, prompt: str) -> str:
    if provider == "gemini":
        return call_gemini(prompt, api_key, model)
    return call_groq(prompt, api_key, model)


def print_experiment_list() -> None:
    print("\nAvailable Prompt Engineering Experiments:\n")
    for exp in EXPERIMENTS:
        tags = ", ".join(exp["techniques"])
        print(f"  {exp['id']:>2}. {exp['title']}  [{tags}]")
    print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run 12 prompt engineering experiments via Gemini or Groq API."
    )
    parser.add_argument(
        "--list", action="store_true", help="List all 12 experiments and exit."
    )
    parser.add_argument(
        "--id", type=int, help="Run a single experiment by ID (1-12)."
    )
    parser.add_argument(
        "--all", action="store_true", help="Run all 12 experiments."
    )
    parser.add_argument(
        "--mode",
        choices=["weak", "improved", "both"],
        default="both",
        help="Which prompt version(s) to execute (default: both).",
    )
    parser.add_argument(
        "--provider",
        choices=["gemini", "groq"],
        default=None,
        help="API provider to use (auto-detected from .env if omitted).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Override default model name for the selected provider.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Optional path to save results as a JSON file.",
    )
    return parser.parse_args()


def main() -> int:
    load_dotenv()
    args = parse_args()

    if args.list:
        print_experiment_list()
        return 0

    if not args.all and args.id is None:
        print("Specify --list, --id <1-12>, or --all. Use -h for help.")
        return 1

    if args.id is not None and not (1 <= args.id <= len(EXPERIMENTS)):
        print(f"Invalid experiment ID {args.id}. Choose a number between 1 and {len(EXPERIMENTS)}.")
        return 1

    try:
        provider, api_key, default_model = resolve_provider(args.provider)
    except ValueError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    model = args.model or default_model
    selected = (
        EXPERIMENTS
        if args.all
        else [exp for exp in EXPERIMENTS if exp["id"] == args.id]
    )

    print(f"Provider: {provider.upper()} | Model: {model} | Mode: {args.mode}")
    print("=" * 72)

    results: list[dict[str, Any]] = []

    for exp in selected:
        print(f"\n### Experiment {exp['id']}: {exp['title']}")
        print(f"Techniques: {', '.join(exp['techniques'])}")
        print(f"Goal: {exp['goal']}")

        entry: dict[str, Any] = {
            "id": exp["id"],
            "title": exp["title"],
            "techniques": exp["techniques"],
            "goal": exp["goal"],
            "provider": provider,
            "model": model,
        }

        modes_to_run = ["weak", "improved"] if args.mode == "both" else [args.mode]
        for mode in modes_to_run:
            prompt_key = f"{mode}_prompt"
            prompt_text = exp[prompt_key]
            print(f"\n--- {mode.upper()} PROMPT ---")
            print(prompt_text)
            print(f"\n--- {mode.upper()} OUTPUT ---")
            try:
                output_text = run_prompt(provider, api_key, model, prompt_text)
                print(output_text)
                entry[f"{mode}_prompt"] = prompt_text
                entry[f"{mode}_output"] = output_text
            except requests.HTTPError as exc:
                msg = f"HTTP error from {provider}: {exc}"
                print(msg, file=sys.stderr)
                entry[f"{mode}_error"] = msg
            except Exception as exc:  # noqa: BLE001
                msg = f"Error running {mode} prompt: {exc}"
                print(msg, file=sys.stderr)
                entry[f"{mode}_error"] = msg

        results.append(entry)
        print("\n" + "=" * 72)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nSaved results to {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
