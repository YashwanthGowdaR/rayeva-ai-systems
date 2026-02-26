import os
import json
import re
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import HTTPException

from modules.module2_b2b_proposal.business_logic import get_catalog_summary
from shared.logger import get_module_logger, log_ai_interaction

# Load .env from the project root
_ENV_PATH = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=_ENV_PATH)

logger = get_module_logger("module2")


def build_prompt(
    business_name: str,
    business_type: str,
    budget: float,
    requirements: str,
    num_employees: int
) -> str:
    """Builds the structured B2B proposal prompt."""
    catalog = get_catalog_summary()

    prompt = f"""You are a B2B sustainable commerce proposal AI for Rayeva, a sustainable products platform.

A business wants a customized sustainable product proposal. Generate a detailed proposal strictly within the provided budget.

BUSINESS DETAILS:
  - Business Name   : {business_name}
  - Business Type   : {business_type}
  - Number of Staff : {num_employees}
  - Budget (INR)    : ₹{budget}
  - Requirements    : {requirements}

AVAILABLE PRODUCT CATALOG:
{catalog}

YOUR TASK:
Generate a JSON proposal with exactly these fields:
{{
  "suggested_products": [
    {{
      "product_name": "string",
      "unit_price": number,
      "quantity": number,
      "total_cost": number,
      "reason": "string — why this product suits this business"
    }}
  ],
  "total_estimated_cost": number,
  "budget_remaining": number,
  "budget_utilization_percent": number,
  "impact_positioning_summary": "string — 3-4 sentences on environmental/sustainability impact of this product mix for this business"
}}

RULES:
1. Only recommend products from the catalog above — do not invent new products.
2. total_estimated_cost MUST be less than or equal to ₹{budget}.
3. budget_remaining = ₹{budget} - total_estimated_cost.
4. budget_utilization_percent = (total_estimated_cost / {budget}) * 100, rounded to 2 decimals.
5. total_cost for each product = unit_price × quantity.
6. Recommend 3 to 6 products max.
7. impact_positioning_summary must mention the business name and specific sustainability benefits.
8. Return ONLY valid JSON. No explanation, no markdown, no code blocks."""
    return prompt


def generate_proposal(
    business_name: str,
    business_type: str,
    budget: float,
    requirements: str,
    num_employees: int
) -> dict:
    """
    Calls Gemini to generate a full B2B sustainable product proposal.
    Raises HTTP 500 if the response cannot be parsed.
    """
    prompt = build_prompt(business_name, business_type, budget, requirements, num_employees)
    raw_response = ""
    parsed = {}

    try:
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(prompt)
        raw_response = response.text.strip()

        # Strip markdown code blocks if present
        clean = re.sub(r"```(?:json)?", "", raw_response).strip().rstrip("`").strip()

        parsed = json.loads(clean)

        # Validate required top-level fields
        required_fields = [
            "suggested_products",
            "total_estimated_cost",
            "budget_remaining",
            "budget_utilization_percent",
            "impact_positioning_summary",
        ]
        for field in required_fields:
            if field not in parsed:
                raise ValueError(f"Missing field in AI response: {field}")

        # Enforce budget constraint — cap if AI exceeded it
        if parsed["total_estimated_cost"] > budget:
            parsed["budget_remaining"] = 0
            parsed["total_estimated_cost"] = budget
            parsed["budget_utilization_percent"] = 100.0

        log_ai_interaction(
            logger=logger,
            product_name=f"{business_name} ({business_type})",
            prompt=prompt,
            raw_response=raw_response,
            parsed_output=parsed,
            status="success"
        )

        return parsed

    except json.JSONDecodeError as e:
        log_ai_interaction(
            logger=logger,
            product_name=business_name,
            prompt=prompt,
            raw_response=raw_response,
            parsed_output={},
            status=f"error: JSON parse failed — {str(e)}"
        )
        raise HTTPException(
            status_code=500,
            detail=f"AI returned invalid JSON. Please try again. Error: {str(e)}"
        )

    except Exception as e:
        log_ai_interaction(
            logger=logger,
            product_name=business_name,
            prompt=prompt,
            raw_response=raw_response,
            parsed_output={},
            status=f"error: {str(e)}"
        )
        raise HTTPException(
            status_code=500,
            detail=f"AI service error: {str(e)}"
        )
