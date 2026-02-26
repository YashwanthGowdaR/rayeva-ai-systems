import os
import json
import re
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import HTTPException

from modules.module1_categorizer.business_logic import (
    PREDEFINED_CATEGORIES,
    SUSTAINABILITY_FILTERS,
    enforce_category,
)
from shared.logger import get_module_logger, log_ai_interaction

# Load .env from the project root regardless of working directory
_ENV_PATH = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(dotenv_path=_ENV_PATH)

logger = get_module_logger("module1")


def build_prompt(product_name: str, description: str) -> str:
    """Builds the structured prompt to send to Gemini."""
    categories_str = "\n".join(f"  - {c}" for c in PREDEFINED_CATEGORIES)
    filters_str = ", ".join(SUSTAINABILITY_FILTERS)

    prompt = f"""You are a product categorization AI for a sustainable commerce platform called Rayeva.

Given the product details below, return a JSON object with exactly these fields:
  - "primary_category": (string) Must be EXACTLY one of the following categories:
{categories_str}
  - "sub_category": (string) A more specific sub-category you suggest
  - "seo_tags": (array of strings) 5 to 10 SEO-friendly tags for this product
  - "sustainability_filters": (array of strings) Pick all applicable from: {filters_str}

Product Name: {product_name}
Description: {description}

Rules:
1. primary_category MUST be chosen from the list above, no variations.
2. seo_tags must be lowercase, concise, and relevant.
3. sustainability_filters must only contain values from the provided list.
4. Return ONLY valid JSON. No explanation, no markdown, no code blocks.

Example output format:
{{
  "primary_category": "Personal Care",
  "sub_category": "Oral Hygiene",
  "seo_tags": ["bamboo toothbrush", "eco toothbrush", "biodegradable"],
  "sustainability_filters": ["plastic-free", "biodegradable", "vegan"]
}}"""
    return prompt


def generate_category(product_name: str, description: str) -> dict:
    """
    Sends the product info to Gemini and returns parsed categorization result.
    Raises HTTP 500 if AI response cannot be parsed.
    """
    prompt = build_prompt(product_name, description)
    raw_response = ""
    parsed = {}

    try:
        # Configure Gemini with the API key on each call
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        model = genai.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(prompt)
        raw_response = response.text.strip()

        # Strip markdown code blocks if Gemini wraps response in them
        clean = re.sub(r"```(?:json)?", "", raw_response).strip().rstrip("`").strip()

        parsed = json.loads(clean)

        # Enforce category from predefined list
        parsed["primary_category"] = enforce_category(parsed.get("primary_category", ""))

        # Ensure seo_tags and sustainability_filters are lists
        if not isinstance(parsed.get("seo_tags"), list):
            parsed["seo_tags"] = []
        if not isinstance(parsed.get("sustainability_filters"), list):
            parsed["sustainability_filters"] = []

        log_ai_interaction(
            logger=logger,
            product_name=product_name,
            prompt=prompt,
            raw_response=raw_response,
            parsed_output=parsed,
            status="success"
        )

        return parsed

    except json.JSONDecodeError as e:
        log_ai_interaction(
            logger=logger,
            product_name=product_name,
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
            product_name=product_name,
            prompt=prompt,
            raw_response=raw_response,
            parsed_output={},
            status=f"error: {str(e)}"
        )
        raise HTTPException(
            status_code=500,
            detail=f"AI service error: {str(e)}"
        )
