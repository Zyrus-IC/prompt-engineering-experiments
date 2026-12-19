# Prompt Engineering Experiments

A hands-on repository showcasing **12 structured prompt engineering experiments** comparing weak, underspecified prompts against engineered prompts across real-world AI tasks. Built for **UpStartInterns Task 01**.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Providers](https://img.shields.io/badge/APIs-Gemini%20%7C%20Groq-00A67E)
![Experiments](https://img.shields.io/badge/Experiments-12-orange)
![License](https://img.shields.io/badge/License-MIT-blue)

---

## Table of Contents

- [Overview & Technique Coverage](#overview--technique-coverage)
- [Repository Structure](#repository-structure)
- [The 12 Prompt Experiments](#the-12-prompt-experiments)
- [How to Run with Your Own Free API Key](#how-to-run-with-your-own-free-api-key)
- [Security Best Practices](#security-best-practices)

---

## Overview & Technique Coverage

Small changes in prompt structure—adding examples, assigning a role, specifying output schemas, enforcing constraints, requesting step-by-step reasoning, or grounding answers in context—dramatically improve reliability and quality.

| # | Experiment | Techniques Covered |
|---|---|---|
| 1 | Zero-Shot vs Few-Shot Classification (Sentiment) | Zero-shot, Few-shot, Constraints |
| 2 | Role Prompting (Senior AI Engineer) | Role, Constraints |
| 3 | Chain-of-Thought Reasoning (Maths Word Problem) | Chain-of-thought, Self-critique |
| 4 | Structured Output (JSON Extraction from Text) | Structured output, Constraints |
| 5 | Summarisation with Length Constraint | Constraints, Structured output |
| 6 | Translation with Tone Control (English to Tanglish) | Role, Few-shot, Constraints |
| 7 | Code Generation with Constraints (Python + Tests) | Constraints, Self-critique |
| 8 | Code Debugging Prompt | Chain-of-thought, Role, Self-critique |
| 9 | Creative Writing with Style Constraints | Role, Constraints, Self-critique |
| 10 | Data Analysis Explanation for Beginners | Role, Constraints, Few-shot |
| 11 | Interview Preparation Q&A Generation | Role, Structured output, Self-critique |
| 12 | RAG Grounded Prompt (Citations & Refusal) | Grounding, Constraints, Structured output |

All 8 core techniques are demonstrated: **zero-shot**, **few-shot**, **role**, **chain-of-thought**, **structured output**, **constraints**, **self-critique**, and **grounding**.

---

## Repository Structure

```text
prompt-engineering-experiments/
├── experiments.py      # CLI runner for all 12 experiments (Gemini & Groq)
├── requirements.txt    # Python dependencies (python-dotenv, requests)
├── .env.example        # Safe template for API keys (copy to .env)
├── .gitignore          # Excludes .env, caches, virtualenvs, and outputs/
└── README.md           # Documentation & full experiment write-ups
```

---

## The 12 Prompt Experiments

### 1. Zero-Shot vs Few-Shot Classification (Sentiment)

- **Goal:** Classify short customer reviews accurately as `Positive`, `Negative`, `Neutral`, or `Mixed`.
- **Weak Prompt:**
  ```text
  Tell me the sentiment of this review: 'The camera is great, honestly the best I've used, but the battery dies by 2 PM.'
  ```
- **Improved Prompt:**
  ```text
  Classify the sentiment of the customer review below into exactly one label: Positive, Negative, Neutral, or Mixed.

  Examples:
  Review: 'Fast delivery and the packaging was spotless!' -> Positive
  Review: 'Stopped working on day two and support ignored me.' -> Negative
  Review: 'The package arrived on Tuesday.' -> Neutral
  Review: 'Great display quality, though the speakers sound tinny.' -> Mixed

  Now classify:
  Review: 'The camera is great, honestly the best I've used, but the battery dies by 2 PM.'
  Output format: <Label> | <1-sentence reason>
  ```
- **Technique Used:** Zero-shot (weak baseline) vs Few-shot + Constraints (improved).
- **Output Summary:** The weak prompt writes a chatty paragraph saying the review is "mostly positive with a slight negative." The improved prompt outputs a clean, parseable line: `Mixed | Praises the camera quality while criticizing the poor battery life.`
- **Lesson Learned:** Providing 3–4 boundary examples and a fixed output template eliminates label drift and makes LLM outputs ready for downstream automation.

---

### 2. Role Prompting (Senior AI Engineer)

- **Goal:** Get actionable, production-grade architecture guidance for a RAG chatbot.
- **Weak Prompt:**
  ```text
  How do I make a chatbot using my PDF files?
  ```
- **Improved Prompt:**
  ```text
  Act as a Senior AI Engineer with 8+ years of experience deploying production LLM systems. A junior developer wants to build a PDF Q&A chatbot for 500 internal company documents.

  Provide a practical architecture blueprint covering:
  1. Document ingestion & chunking strategy (with recommended chunk size/overlap)
  2. Embedding model & vector store choice (include 1 free/open-source option)
  3. Retrieval + reranking approach
  4. Top 3 common production pitfalls and how to prevent them

  Keep the tone direct and pragmatic. Use bullet points under 250 words total.
  ```
- **Technique Used:** Role prompting + Constraints.
- **Output Summary:** The weak prompt returns a generic tutorial overview ("load PDF, split text, use OpenAI"). The improved prompt delivers concrete engineering defaults (e.g., 500–800 token chunks with 10–15% overlap, open-source embedding + vector store choices, reranking, and real failure modes like stale indices and poor table parsing) in under 250 words.
- **Lesson Learned:** Assigning a specific expertise level, audience, and concrete checklist elevates answers from beginner blog summaries to senior-level guidance.

---

### 3. Chain-of-Thought Reasoning (Maths Word Problem)

- **Goal:** Prevent arithmetic shortcuts and catch calculation mistakes on a multi-step word problem.
- **Weak Prompt:**
  ```text
  A store sells a jacket for $120. It gives a 25% discount, then charges 10% tax on the discounted price. A customer uses a $15 gift card at the end. How much do they pay?
  ```
- **Improved Prompt:**
  ```text
  Solve the following math word problem step by step. Show each intermediate calculation clearly before stating the final answer.

  Problem: A store sells a jacket for $120. It gives a 25% discount, then charges 10% tax on the discounted price. A customer uses a $15 gift card at the end. How much do they pay?

  After solving, perform a quick verification check by reversing the final step to confirm the arithmetic is correct.
  End with: Final Answer: $<amount>
  ```
- **Technique Used:** Chain-of-thought + Self-critique.
- **Output Summary:** The weak prompt risks skipping steps or misapplying tax before the discount. The improved prompt clearly computes `$120 - $30 = $90`, `$90 × 1.10 = $99`, `$99 - $15 = $84`, verifies `$84 + $15 = $99`, and ends with `Final Answer: $84`.
- **Lesson Learned:** Asking the model to show intermediate steps and run a reverse verification dramatically cuts careless arithmetic errors.

---

### 4. Structured Output (JSON Extraction from Text)

- **Goal:** Extract reliable, schema-compliant JSON from unstructured meeting notes.
- **Weak Prompt:**
  ```text
  Pull out the important details from this note: 'Met Priya on 14 Jan 2026 about the mobile app launch. She will finish the checkout UI by 20 Jan. Budget approved is $4,500. Karthik still needs to send API docs.'
  ```
- **Improved Prompt:**
  ```text
  Extract information from the meeting note below into valid JSON ONLY (no markdown fences, no commentary).

  Schema:
  {
    "date": "YYYY-MM-DD or null",
    "topic": "string",
    "budget_usd": number or null,
    "action_items": [
      {"owner": "string", "task": "string", "due_date": "YYYY-MM-DD or null"}
    ]
  }

  Meeting note: 'Met Priya on 14 Jan 2026 about the mobile app launch. She will finish the checkout UI by 20 Jan. Budget approved is $4,500. Karthik still needs to send API docs.'
  ```
- **Technique Used:** Structured output + Constraints.
- **Output Summary:** The weak prompt produces prose bullet points with inconsistent date formatting. The improved prompt emits clean, `json.loads()`-ready JSON with ISO dates (`2026-01-14`, `2026-01-20`), numeric `4500`, and `null` for Karthik's unspecified due date.
- **Lesson Learned:** Always provide an explicit schema, data types, and `null` rules when feeding model output into code or databases.

---

### 5. Summarisation with Length Constraint

- **Goal:** Produce a tight, scannable executive summary without losing core metrics.
- **Weak Prompt:**
  ```text
  Summarize this text: Our Q3 web platform migration moved 1.2 million monthly active users from a monolithic server to containerized microservices. Average API latency dropped from 640 ms to 210 ms, and checkout conversion increased by 4.2%. However, cloud infrastructure spending rose 18% during parallel operation, and two brief outages totaling 14 minutes occurred in week two due to misconfigured autoscaling thresholds. Engineering recommends decommissioning legacy nodes in Q4 to recover 60% of the extra cloud cost.
  ```
- **Improved Prompt:**
  ```text
  Summarize the Q3 migration report below for a busy VP of Engineering.

  Constraints:
  - Maximum 50 words total
  - Exactly 3 bullet points: Impact, Risk/Issue, Next Step
  - Preserve all key numeric metrics
  - No introductory or closing sentences

  Report:
  Our Q3 web platform migration moved 1.2 million monthly active users from a monolithic server to containerized microservices. Average API latency dropped from 640 ms to 210 ms, and checkout conversion increased by 4.2%. However, cloud infrastructure spending rose 18% during parallel operation, and two brief outages totaling 14 minutes occurred in week two due to misconfigured autoscaling thresholds. Engineering recommends decommissioning legacy nodes in Q4 to recover 60% of the extra cloud cost.
  ```
- **Technique Used:** Constraints + Structured output.
- **Output Summary:** The weak prompt paraphrases almost the entire paragraph with filler ("Here is a summary:"). The improved prompt hits under 50 words across exactly 3 labeled bullets (`Impact`, `Risk/Issue`, `Next Step`) while keeping `1.2M MAU`, `640 ms → 210 ms`, `+4.2%`, `+18%`, `14 min`, and `60%`.
- **Lesson Learned:** Combining a hard word cap, fixed section labels, and a "preserve metrics" rule keeps summaries punchy and decision-ready.

---

### 6. Translation with Tone Control (English to Friendly Tanglish)

- **Goal:** Translate English into natural, warm, everyday Tanglish without sounding robotic.
- **Weak Prompt:**
  ```text
  Translate this to Tanglish: 'Hey, don't worry about the missed deadline. Take a short break, grab a coffee, and let's finish it together tomorrow morning.'
  ```
- **Improved Prompt:**
  ```text
  Act as a friendly Tamil tech colleague writing a WhatsApp message.
  Translate the English text below into natural, casual Tanglish (Tamil words written in English script, mixed smoothly with common English words).

  Tone examples:
  - 'Can you check this later?' -> 'Free ah irukum podhu idha konjam check panriya?'
  - 'Good job on the demo!' -> 'Demo semma super ah poyiruchu bro, well done!'

  Constraints:
  - Use English letters only (no Tamil Unicode script)
  - Keep it supportive, natural, and conversational (not formal textbook Tamil)
  - Output only the translated message

  English text: 'Hey, don't worry about the missed deadline. Take a short break, grab a coffee, and let's finish it together tomorrow morning.'
  ```
- **Technique Used:** Role + Few-shot + Constraints.
- **Output Summary:** The weak prompt often gives stiff, literal translations or mixes in Tamil Unicode script. The improved prompt produces natural peer-to-peer Tanglish like: *"Hey, deadline miss aanadhu pathi kavalapadaatha. Konjam break eduthu coffee kudi, naalaiku kaalaila namma serndhu finish pannidalaam!"*
- **Lesson Learned:** Tone and regional slang are hard to describe abstractly—2 short style examples teach the model the exact voice far better than adjectives alone.

---

### 7. Code Generation with Constraints (Python Function + Tests)

- **Goal:** Generate clean, typed, edge-case-safe Python code alongside runnable `pytest` unit tests.
- **Weak Prompt:**
  ```text
  Write a python function to check if a string is a palindrome.
  ```
- **Improved Prompt:**
  ```text
  Write a Python 3.11+ function `is_palindrome(text: str) -> bool` and matching `pytest` unit tests.

  Requirements:
  - Ignore case, spaces, and punctuation (alphanumeric characters only)
  - Handle edge cases: empty string, whitespace-only, punctuation-only, Unicode letters
  - Include type hints and a concise Google-style docstring
  - Raise `TypeError` if input is not a `str`
  - Do not use external libraries inside the implementation

  Tests must cover: normal palindromes, non-palindromes, mixed case with punctuation, empty string, single character, and invalid input type.
  Before finalizing, double-check that every test passes against your implementation.
  ```
- **Technique Used:** Constraints + Self-critique.
- **Output Summary:** The weak prompt returns a fragile 2-line `s == s[::-1]` that fails on `"A man, a plan, a canal: Panama"`. The improved prompt produces a well-documented, type-safe implementation using `str.isalnum()` and `casefold()`, explicit `TypeError` validation, and comprehensive `pytest` cases.
- **Lesson Learned:** Treating coding prompts like mini-specifications (signature, invariants, error handling, tests) yields production-usable code on the first try.

---

### 8. Code Debugging Prompt

- **Goal:** Diagnose the exact root cause of a subtle Python bug instead of just patching symptoms.
- **Weak Prompt:**
  ```text
  Fix this code:
  def add_item(item, cart=[]):
      cart.append(item)
      return cart
  print(add_item('apple'))
  print(add_item('banana'))
  ```
- **Improved Prompt:**
  ```text
  Act as a Senior Python Reviewer mentoring a beginner.

  Buggy code:
  ```python
  def add_item(item, cart=[]):
      cart.append(item)
      return cart

  print(add_item('apple'))
  print(add_item('banana'))
  ```

  Observed output:
  `['apple']`
  `['apple', 'banana']` (Expected: `['banana']` for the second call)

  Respond with:
  1. Step-by-step explanation of why this happens in Python
  2. The minimal corrected code
  3. A self-check verifying what happens when an explicit list IS passed in
  4. One general rule to avoid this class of bug
  ```
- **Technique Used:** Chain-of-thought + Role + Self-critique.
- **Output Summary:** The weak prompt dumps the `cart=None` fix with minimal context. The improved prompt walks through function definition-time evaluation of mutable defaults, gives the minimal fix, verifies explicit-list behavior, and states the reusable rule ("never use mutable objects as default arguments").
- **Lesson Learned:** Including observed vs. expected output and asking for a step-by-step root-cause trace turns debugging into real learning.

---

### 9. Creative Writing with Style Constraints

- **Goal:** Write vivid, atmospheric micro-fiction without clichés or bloated phrasing.
- **Weak Prompt:**
  ```text
  Write a short story about a rainy evening at a tea shop.
  ```
- **Improved Prompt:**
  ```text
  Act as a literary short-fiction author known for understated, sensory writing.
  Write a micro-story set at a small roadside tea shop during a monsoon evening.

  Constraints:
  - 120 to 150 words exact target range
  - Second-person point of view ('you')
  - Include at least three sensory details (sound, smell, temperature)
  - Do NOT use the words: magical, cozy, symphony, dancing, whispered
  - End with a quiet, hopeful final line

  After drafting, internally check that none of the banned words appear.
  ```
- **Technique Used:** Role + Constraints + Self-critique.
- **Output Summary:** The weak prompt yields a generic 350-word story full of predictable AI clichés ("the rain danced on the roof", "cozy aroma"). The improved prompt delivers a tight, evocative 135-word piece in second-person POV with concrete sensory imagery and zero banned words.
- **Lesson Learned:** Negative constraints (banned clichés) paired with a narrow word budget reliably elevate creative writing quality.

---

### 10. Data Analysis Explanation for Beginners

- **Goal:** Explain a statistical concept clearly to a non-technical beginner using an analogy.
- **Weak Prompt:**
  ```text
  Explain p-value and statistical significance.
  ```
- **Improved Prompt:**
  ```text
  Act as a friendly data analytics mentor teaching a college student with zero statistics background.

  Explain `p-value` and `statistical significance` using a simple everyday example (like flipping a coin or testing a new button color on a website).

  Follow this style for technical terms:
  Example: 'Mean = average; Median = the middle value when everything is lined up smallest to largest (better when one billionaire walks into the room).'

  Structure:
  1. One-sentence plain-English definition
  2. Real-world analogy (max 80 words)
  3. What `p < 0.05` does NOT mean (1 common myth busted)
  Avoid formulas and Greek symbols.
  ```
- **Technique Used:** Role + Constraints + Few-shot.
- **Output Summary:** The weak prompt launches into textbook jargon ("null hypothesis rejection probability under an assumed distribution"). The improved prompt gives a clear 1-liner, a memorable coin-flip analogy, and busts the common myth that `p < 0.05` means "95% chance the hypothesis is true."
- **Lesson Learned:** Pairing a tone example with a "no jargon / bust 1 myth" structure produces explanations beginners actually remember.

---

### 11. Interview Preparation Q&A Generation

- **Goal:** Generate realistic, tiered mock interview questions with rubric-style model answers.
- **Weak Prompt:**
  ```text
  Give me Python interview questions and answers.
  ```
- **Improved Prompt:**
  ```text
  Act as a hiring manager conducting a technical screen for a Junior Python / Backend Developer role.

  Generate 3 interview questions progressing in difficulty (Easy, Medium, Hard) covering core Python, REST APIs, and SQL/performance.

  For each question use this exact format:
  - **Difficulty**: Easy | Medium | Hard
  - **Question**: <realistic scenario-based question>
  - **Strong Answer**: <concise 3-4 sentence answer>
  - **Red Flag**: <common mistake or weak answer interviewers watch out for>
  - **Follow-up**: <one probing follow-up question>

  Ensure questions test applied understanding, not trivia memorization.
  ```
- **Technique Used:** Role + Structured output + Self-critique.
- **Output Summary:** The weak prompt produces generic trivia ("What is PEP 8? List vs tuple?"). The improved prompt generates calibrated Easy/Medium/Hard scenario questions with strong rubric answers, interviewer red flags, and realistic follow-ups.
- **Lesson Learned:** Asking for *why interviewers reject weak answers* (red flags) and follow-up questions turns passive Q&A into genuine interview prep.

---

### 12. RAG Grounded Prompt (Cite Sources & Refuse Missing Info)

- **Goal:** Eliminate hallucinations by forcing strict adherence to provided context with citations.
- **Weak Prompt:**
  ```text
  Based on our company policy, how many paid vacation days do employees get and what is the parental leave duration?

  Policy: Full-time employees receive 18 paid vacation days per year, accruing at 1.5 days per month. Unused days up to 5 may carry over to the next year.
  ```
- **Improved Prompt:**
  ```text
  Answer the user's question using ONLY the provided context snippets. Do NOT use outside knowledge or make assumptions.

  Rules:
  1. Cite the source ID in brackets after every factual claim, e.g. [DOC-1].
  2. If any part of the question is NOT answered by the context, explicitly write: 'Not found in the provided context.' for that part.
  3. Respond using this format:
     - Answer: <grounded answer>
     - Missing Information: <missing items or 'None'>
     - Sources Used: <list of cited IDs>

  Context:
  [DOC-1] Full-time employees receive 18 paid vacation days per year, accruing at 1.5 days per month.
  [DOC-2] Up to 5 unused vacation days may carry over into the next calendar year.

  Question: How many paid vacation days do employees get, how many can carry over, and what is the parental leave duration?
  ```
- **Technique Used:** Grounding + Constraints + Structured output.
- **Output Summary:** The weak prompt may guess a "standard" parental leave duration (e.g., 12 weeks) even though it isn't in the policy. The improved prompt strictly answers `18 days [DOC-1]` and `5 days carryover [DOC-2]`, explicitly refuses parental leave (`Not found in the provided context.`), and lists `Sources Used: DOC-1, DOC-2`.
- **Lesson Learned:** Explicit refusal phrases, source IDs, and a dedicated `Missing Information` field are essential safeguards for any production RAG system.

---

## How to Run with Your Own Free API Key

### 1. Get a Free API Key (Choose Either One)

- **Google Gemini (Recommended):** Create a free key at https://aistudio.google.com/apikey
- **Groq:** Create a free key at https://console.groq.com/keys

### 2. Clone & Set Up a Virtual Environment

**Windows (PowerShell):**
```powershell
git clone https://github.com/<your-username>/prompt-engineering-experiments.git
cd prompt-engineering-experiments
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
git clone https://github.com/<your-username>/prompt-engineering-experiments.git
cd prompt-engineering-experiments
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 3. Add Your API Key to `.env`

Open `.env` in your editor and paste **at least one** key:

```env
GEMINI_API_KEY=AIza...your_actual_key...
# OR
GROQ_API_KEY=gsk_...your_actual_key...
```

### 4. Run Experiments

```bash
# List all 12 experiments
python experiments.py --list

# Run a single experiment (weak vs improved side-by-side)
python experiments.py --id 1

# Run with a specific provider and only the improved prompt
python experiments.py --id 12 --provider groq --mode improved

# Run all 12 experiments and save results to JSON
python experiments.py --all --provider gemini --output outputs/results.json

# Override the model if desired
python experiments.py --id 3 --provider gemini --model gemini-2.5-flash
```

---

## Security Best Practices

- **Never hardcode API keys** in source files or README examples.
- Always keep `.env` in `.gitignore` (already configured in this repo).
- Commit only `.env.example` with placeholder values.
- If a key is accidentally committed, **revoke and regenerate it immediately** in your provider dashboard.
