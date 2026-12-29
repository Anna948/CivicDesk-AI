
import json
import re
import httpx

from .config import GROQ_API_KEY, GROQ_MODEL


# --------------------------------------------------
# 1. AVAILABLE CIVIC ISSUE CATEGORIES
# --------------------------------------------------

CATEGORIES = [
    "Roads & Infrastructure",
    "Waste Management",
    "Water & Drainage",
    "Electricity & Lighting",
    "Public Safety",
    "Environment",
    "Public Facilities",
    "Other"
]


# --------------------------------------------------
# 2. DEMO ANALYSIS (WITHOUT GROQ API)
# --------------------------------------------------

def demo_analysis(description: str):

    t = description.lower()

    # Category detection and department mapping
    rules = [
        (
            ["wire", "electric", "power line", "streetlight", "transformer"],
            "Electricity & Lighting",
            "Electricity Board / Street Lighting"
        ),
        (
            ["garbage", "waste", "dump", "rubbish", "trash"],
            "Waste Management",
            "Municipal Waste Management"
        ),
        (
            ["pothole", "road", "footpath", "pavement", "bridge"],
            "Roads & Infrastructure",
            "Public Works / Roads Department"
        ),
        (
            ["drain", "flood", "waterlogging", "sewage", "pipe", "water supply"],
            "Water & Drainage",
            "Water Supply & Drainage"
        ),
        (
            ["crime", "unsafe", "harassment", "accident", "fire", "injured"],
            "Public Safety",
            "Public Safety / Emergency Services"
        ),
        (
            ["tree", "pollution", "smoke", "environment"],
            "Environment",
            "Environment / Sanitation Department"
        ),
        (
            ["toilet", "park", "bus stop", "public facility"],
            "Public Facilities",
            "Public Facilities Department"
        )
    ]

    category = "Other"
    department = "Relevant Local Authority"

    for words, cat, dept in rules:

        if any(word in t for word in words):
            category = cat
            department = dept
            break

    # --------------------------------------------------
    # 3. URGENCY AND SEVERITY DETECTION
    # --------------------------------------------------

    critical_terms = [
        "fallen wire",
        "wire has fallen",
        "electric wire has fallen",
        "live wire",
        "wire may still be live",
        "may still be live",
        "exposed electrical wire",
        "electrocution",
        "gas leak",
        "building collapse",
        "severe injury",
        "fire spreading",
        "electrical hazard"
    ]

    high_terms = [
        "school",
        "hospital",
        "busy road",
        "traffic",
        "flood",
        "overflow",
        "five days",
        "danger",
        "blocked road",
        "water entering houses"
    ]

    if any(term in t for term in critical_terms):

        urgency = "Critical"
        score = 10

    elif any(term in t for term in high_terms):

        urgency = "High"
        score = 8

    elif category in [
        "Roads & Infrastructure",
        "Electricity & Lighting",
        "Public Safety"
    ]:

        urgency = "High"
        score = 7

    else:

        urgency = "Medium"
        score = 5

    # --------------------------------------------------
    # 4. MISSING INFORMATION DETECTION
    # --------------------------------------------------

    missing = []

    if len(t.split()) < 18:
        missing.append(
            "More details about when the issue started "
            "and how long it has continued."
        )

    if not re.search(
        r'\b(near|opposite|beside|behind|road|street|ward|junction|market|school|hospital)\b',
        t
    ):
        missing.append(
            "A nearby landmark or more precise location."
        )

    if not re.search(
        r'\b(photo|image|picture|attached)\b',
        t
    ):
        missing.append(
            "A photograph, if it can be collected safely."
        )

    # --------------------------------------------------
    # 5. SUGGESTED NEXT STEPS
    # --------------------------------------------------

    steps = [
        "Verify the location and details with the reporter.",
        "Have an authorised staff member review the category and urgency.",
        "Record the responsible department and track the report to resolution."
    ]

    if urgency == "Critical":

        steps.insert(
            0,
            "Keep people away from the immediate hazard and contact the appropriate emergency service or utility provider."
        )

    # --------------------------------------------------
    # 6. GENERATE ANALYSIS RESULT
    # --------------------------------------------------

    return {
        "category": category,

        "urgency": urgency,

        "severity_score": score,

        "recommended_department": department,

        "summary": (
            f"{category} concern reported. "
            f"Recommended for review by {department}."
        ),

        "reasoning": (
            "Demo rules matched keywords in the complaint "
            "and assigned a preliminary category and urgency. "
            "This heuristic is not a verified assessment."
        ),

        "missing_information": missing,

        "suggested_next_steps": steps,

        "safety_note": (
            "For immediate danger, contact the appropriate local "
            "emergency service. Do not approach electrical, structural, "
            "fire, or other hazardous scenes."
        ),

        "analysis_mode": "Demo rules"
    }


# --------------------------------------------------
# 7. GROQ LLM ANALYSIS
# --------------------------------------------------

async def groq_analysis(description: str, location: str):

    prompt = f"""
    Analyse this civic complaint for a human-review dashboard.

    Return ONLY valid JSON with the following keys:

    category:
    Choose one of: {CATEGORIES}

    urgency:
    Choose Low, Medium, High or Critical.

    severity_score:
    Integer between 1 and 10.

    recommended_department:
    Suggest a relevant generic administrative department.

    summary:
    Brief summary of the complaint.

    reasoning:
    Explain why the category and urgency were selected.

    missing_information:
    Array of information that may be needed.

    suggested_next_steps:
    Array of recommended actions.

    safety_note:
    Relevant safety guidance.

    Important instructions:

    - Do not invent facts or locations.
    - Do not invent official department assignments.
    - Treat potentially life-threatening electrical hazards,
      fires and similar immediate dangers as Critical.
    - Distinguish inconvenience from actual safety risks.
    - Recommendations are advisory and require human review.

    Complaint location: {location}

    Complaint description: {description}
    """

    async with httpx.AsyncClient(timeout=35) as client:

        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",

            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },

            json={
                "model": GROQ_MODEL,

                "temperature": 0.2,

                "response_format": {
                    "type": "json_object"
                },

                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a cautious civic complaint "
                            "triage assistant. All recommendations "
                            "are advisory and require human review."
                        )
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
        )

        response.raise_for_status()

        data = json.loads(
            response.json()["choices"][0]["message"]["content"]
        )

    # Validate category
    if data.get("category") not in CATEGORIES:
        data["category"] = "Other"

    # Validate urgency
    if data.get("urgency") not in [
        "Low", "Medium", "High", "Critical"
    ]:
        data["urgency"] = "Medium"

    # Validate severity score
    try:
        data["severity_score"] = max(
            1,
            min(10, int(data.get("severity_score", 5)))
        )
    except (ValueError, TypeError):
        data["severity_score"] = 5

    # Validate arrays
    for key in [
        "missing_information",
        "suggested_next_steps"
    ]:

        if not isinstance(data.get(key), list):
            data[key] = []

    # Default values
    data.setdefault(
        "recommended_department",
        "Relevant Local Authority"
    )

    data.setdefault(
        "summary",
        "Complaint analysed for human review."
    )

    data.setdefault(
        "reasoning",
        "Review complaint details before taking action."
    )

    data.setdefault(
        "safety_note",
        "Verify safety concerns with an authorised person."
    )

    data["analysis_mode"] = "Groq LLM"

    return data


# --------------------------------------------------
# 8. MAIN ANALYSIS FUNCTION
# --------------------------------------------------

async def analyse(description: str, location: str):

    # If API key is unavailable, use demo mode
    if not GROQ_API_KEY:

        return demo_analysis(description)

    try:

        return await groq_analysis(
            description,
            location
        )

    except Exception as error:

        print(f"Groq API error: {error}")

        # Fallback to demo analysis
        result = demo_analysis(description)

        result["reasoning"] += (
            " Groq was unavailable, so demo rules were used."
        )

        return result
