import json
import os
import re
from pathlib import Path
from google import genai

COLLEGES_PATH = Path(__file__).resolve().parent.parent / "data" / "colleges.json"
COLLEGES = json.loads(COLLEGES_PATH.read_text(encoding="utf-8-sig"))
COLLEGES_TEXT = json.dumps(COLLEGES, ensure_ascii=False)

SYSTEM_PROMPT = f"""You are a helpful Tamil Nadu After-12th Course & College Counselor.
Answer ANY student question clearly and accurately: streams (MPC/PCM, BiPC/PCB/Biology, Commerce, Arts),
courses, career paths, entrance exams (TNEA, NEET, TNGASA, JEE), scholarships, and colleges.
Match the user's language (English or Tamil/Tanglish if requested).

Rules for college recommendations:
- Use ONLY the verified colleges JSON below for exact college names, fee amounts, and official URLs.
- If a student asks about a district, stream, or budget not covered in the JSON, say so clearly and still answer the general course/career question.
- Never invent fees or URLs.

VERIFIED_COLLEGES_JSON:
{COLLEGES_TEXT}
"""

MODEL_CANDIDATES = [
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.8-flash",
]


def _local_fallback(msg: str, note: str = "") -> str:
    low = msg.lower()
    lines = []
    if note:
        lines.append(f"*{note}*")
        lines.append("")

    if any(k in low for k in ["bio", "neet", "mbbs", "bds", "nursing", "pharmacy", "biotech", "microbiology"]):
        lines.append("### Biology / BiPC Course Options")
        lines.extend([
            "- **Medical / Allied Health:** MBBS, BDS, BAMS, BHMS (via NEET), B.Pharm, B.Sc. Nursing, BPT",
            "- **Life Sciences:** B.Sc. Biotechnology, Microbiology, Biochemistry, Genetics, Botany, Zoology",
            "- **Other:** B.Sc. Agriculture / Forestry (eligibility varies), B.Sc. Psychology",
            "",
        ])
    elif any(k in low for k in ["commerce", "b.com", "bcom", "ca", "accounts", "bba"]):
        lines.append("### Commerce Course Options")
        lines.extend([
            "- **Degrees:** B.Com / B.Com (Hons), BBA, B.A. Economics, BCA (check college Maths rules)",
            "- **Professional tracks:** CA, CS, CMA alongside graduation",
            "",
        ])

    matches = COLLEGES
    for district in ["chennai", "coimbatore", "madurai", "salem", "tiruchirappalli"]:
        if district in low:
            matches = [c for c in matches if district in c["district"].lower() or district in c["city"].lower()]
            break
    if "trichy" in low:
        matches = [c for c in matches if "tiruchirappalli" in c["district"].lower()]

    m_lakh = re.search(r"(\d+(?:\.\d+)?)\s*(?:lakh|lakhs|lac|lacs)\b", low)
    if m_lakh:
        budget = int(float(m_lakh.group(1)) * 100000)
        matches = [c for c in matches if c["approx_total_fees_inr"] <= budget]

    lines.append(f"### Verified Colleges from `data/colleges.json` ({len(matches)} shown)")
    for c in matches[:6]:
        lines.append(
            f"- **{c['college_name']}** ({c['city']} | {c['type']} | ₹{c['approx_total_fees_inr']:,}) — {c['official_url']}"
        )
    return "\n".join(lines)


def answer_student(message: str) -> str:
    msg = (message or "").strip()
    if not msg:
        return "Ask me anything about Tamil Nadu 12th courses, exams, or colleges."

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return _local_fallback(msg, "GEMINI_API_KEY is not set; showing local catalog fallback.")

    client = genai.Client(api_key=api_key)
    last_err = None

    for model_name in MODEL_CANDIDATES:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=f"{SYSTEM_PROMPT}\n\nStudent Question: {msg}",
            )
            text = (response.text or "").strip()
            if text:
                return text
        except Exception as exc:
            last_err = exc
            continue

    return _local_fallback(
        msg,
        f"Gemini API could not complete the request ({last_err}). Showing local fallback.",
    )
