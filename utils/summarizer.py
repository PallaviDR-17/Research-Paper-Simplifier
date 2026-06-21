import os
import json
import re
from dotenv import load_dotenv
from google import genai

load_dotenv()

# Initialize the modern Google GenAI Client
# It automatically picks up the "GEMINI_API_KEY" environment variable.
client = genai.Client()

# Define the stable, valid target model name
MODEL_NAME = "gemini-3.5-flash"


def _call_claude(system_prompt: str, user_prompt: str, max_tokens: int = 2000, is_json: bool = False) -> str:
    """
    Wrapper function to interact with the Gemini API.
    Keeping the same name so the rest of the application code doesn't break.
    """
    prompt = f"""
System Instructions:
{system_prompt}

User Request:
{user_prompt}
"""
    # Enforce JSON formatting at the API container layer if requested
    config_opts={
    "max_output_tokens": 8192,
    "temperature": 0.2
}
    if is_json:
        config_opts["response_mime_type"] = "application/json"

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=config_opts
    )
    return response.text


def generate_simple_summary(paper_text: str) -> str:
    """Generate a student-friendly summary of the research paper."""
    system = """You are an expert at explaining complex research papers in simple, 
    student-friendly language. Convert academic jargon into clear, accessible explanations 
    that a high school student could understand."""

    prompt = f"""Please read this research paper and provide a simple, clear summary.

Structure your response as:
## 🎯 What is this paper about?
(2-3 sentences explaining the main topic simply)

## 🔬 What problem does it solve?
(2-3 sentences on the problem being addressed)

## 💡 How did they solve it?
(3-4 sentences explaining the approach simply)

## 📊 What did they find?
(3-4 sentences on key results in plain language)

## 🌟 Why does this matter?
(2-3 sentences on real-world impact)

Paper text:
{paper_text[:3000]}"""

    return _call_claude(system, prompt, max_tokens=1500)


def extract_key_findings(paper_text: str) -> dict:
    """Extract structured analytical findings into a clean dictionary."""
    system = """You are a research analyst. Return ONLY a valid JSON object matching the requested schema."""

    prompt = f"""
Analyze this research paper and extract key findings.

Return ONLY this JSON structure:
{{
  "title": "",
  "authors": "",
  "year": "",
  "objective": "",
  "methodology": "",
  "dataset": "",
  "results": [],
  "conclusion": "",
  "limitations": [],
  "future_work": [],
  "domain": ""
}}

Paper:
{paper_text[:8000]}
"""
    # Added is_json=True to force strict model structural adherence
    raw = _call_claude(system, prompt, max_tokens=1500, is_json=True)

    print("\n========== RAW FINDINGS ==========")
    print(raw)
    print("==================================\n")

    try:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            raw = match.group(0)
        return json.loads(raw)
    except Exception as e:
        print("JSON ERROR:", e)
        return {
            "title": "Research Paper",
            "authors": "Unknown",
            "year": "Unknown",
            "objective": "Could not extract objective.",
            "methodology": "Could not extract methodology.",
            "dataset": "Not specified",
            "results": ["Results could not be extracted automatically."],
            "conclusion": "Could not extract conclusion.",
            "limitations": ["Could not extract limitations."],
            "future_work": ["Could not extract future work."],
            "domain": "Unknown"
        }


def extract_keywords(paper_text: str) -> list:
    """Isolate key technical definitions and concepts into a manageable tracking list."""
    system = """Return ONLY a valid JSON array of objects. No wrapping or markdown headers."""

    prompt = f"""
Extract 15 important keywords from the paper text provided.

Format:
[
  {{
    "term": "keyword",
    "category": "Concept",
    "importance": "high"
  }}
]

Paper:
{paper_text[:8000]}
"""
    raw = _call_claude(system, prompt, max_tokens=1000, is_json=True)

    print("\n========== RAW KEYWORDS ==========")
    print(raw)
    print("==================================\n")

    try:
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if match:
            raw = match.group(0)
        return json.loads(raw)
    except Exception as e:
        print("KEYWORD ERROR:", e)
        return [
            {
                "term": "Research",
                "category": "Domain",
                "importance": "high"
            }
        ]


def generate_slide_content(paper_text: str, findings: dict) -> dict:
    """Format extracted information into a structural deck architecture mapping out paper themes."""
    system = """Return ONLY valid JSON content matching slide properties."""

    prompt = f"""
Create presentation slide structures out of the provided research information.

Paper Findings:
{json.dumps(findings)}

Return ONLY this structural tracking format:
{{
  "title_slide": {{ "title":"", "subtitle":"", "authors":"", "year":"" }},
  "problem_slide": {{ "title":"", "points":[] }},
  "methodology_slide": {{ "title":"", "points":[] }},
  "findings_slide": {{ "title":"", "points":[] }},
  "results_slide": {{ "title":"", "points":[] }},
  "conclusion_slide": {{ "title":"", "points":[] }},
  "future_slide": {{ "title":"", "points":[] }}
}}
"""
    raw = _call_claude(system, prompt, max_tokens=2000, is_json=True)

    print("\n========== RAW SLIDES ==========")
    print(raw)
    print("==================================\n")

    try:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            raw = match.group(0)
        return json.loads(raw)
    except Exception as e:
        print("SLIDE ERROR:", e)
        return {}


def answer_question(paper_text: str, question: str, chat_history: list) -> str:
    """Answer a target tracking question surrounding the context of the parsed text asset."""
    system = """You are a helpful research assistant that answers questions about a specific research paper.
    Only answer based on what's in the paper. If information isn't available, say so clearly.
    Be concise but thorough. Use bullet points when listing multiple things."""

    prompt = f"""
Chat History:
{chat_history}

Paper Content:
{paper_text[:8000]}

Question:
{question}
"""
    # Normalized this callback logic to process through our standard execution channel wrapper
    return _call_claude(system, prompt, max_tokens=1500)


def compare_papers(paper1_text: str, paper2_text: str, paper1_name: str, paper2_name: str) -> str:
    """Compare two research papers structurally."""
    system = """You are an expert research analyst who compares academic papers objectively."""

    prompt = f"""Compare these two research papers across key dimensions.

Paper 1: {paper1_name}
{paper1_text[:8000]}

---

Paper 2: {paper2_name}
{paper2_text[:8000]}

Provide a structured comparison covering:
## 🎯 Objectives
## 🔬 Methodology
## 📊 Results & Performance
## 💡 Key Innovations
## ⚖️ Strengths & Weaknesses
## 🏆 Overall Assessment"""

    return _call_claude(system, prompt, max_tokens=2000)


def generate_citation(findings: dict, style: str = "APA") -> str:
    """Generate reference schema output formatting string mappings."""
    system = f"You are an expert at generating academic citations in {style} format."

    prompt = f"""Generate a {style} format citation for this paper:

Title: {findings.get('title', 'Unknown')}
Authors: {findings.get('authors', 'Unknown')}
Year: {findings.get('year', 'Unknown')}
Domain: {findings.get('domain', 'Unknown')}

Return ONLY the formatted citation, nothing else."""

    return _call_claude(system, prompt, max_tokens=300)


def find_research_gaps(paper_text: str, findings: dict) -> str:
    """Isolate unexplored domains or structural analytical boundaries."""
    system = """You are an expert research strategist who identifies gaps and opportunities in research."""

    prompt = f"""Analyze this research paper and identify research gaps, limitations, and future opportunities.

Key findings: {json.dumps(findings, indent=2)}

Paper text:
{paper_text[:5000]}

Structure your response as:
## 🕳️ Research Gaps
## ⚠️ Identified Limitations  
## 🔭 Unexplored Areas
## 💡 Suggested Future Research
## 🌐 Broader Impact Opportunities"""

    return _call_claude(system, prompt, max_tokens=1200)