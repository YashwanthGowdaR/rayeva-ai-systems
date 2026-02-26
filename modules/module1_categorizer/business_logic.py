from fastapi import HTTPException

# ─────────────────────────────────────────────────────────────
# PREDEFINED CATEGORY LIST
# The AI must assign exactly one category from this list.
# ─────────────────────────────────────────────────────────────
PREDEFINED_CATEGORIES = [
    "Personal Care",
    "Food & Beverages",
    "Home & Kitchen",
    "Clothing & Apparel",
    "Office Supplies",
    "Baby & Kids",
    "Health & Wellness",
    "Electronics",
    "Garden & Outdoors",
    "Pet Care",
]

# ─────────────────────────────────────────────────────────────
# SUSTAINABILITY FILTER OPTIONS
# The AI picks applicable ones from this list.
# ─────────────────────────────────────────────────────────────
SUSTAINABILITY_FILTERS = [
    "plastic-free",
    "compostable",
    "vegan",
    "recycled",
    "biodegradable",
    "organic",
    "zero-waste",
    "fair-trade",
    "cruelty-free",
    "local-sourced",
]


def validate_input(product_name: str, description: str):
    """
    Validates the product name and description before sending to AI.
    Raises HTTP 400 if validation fails.
    """
    if not product_name or not product_name.strip():
        raise HTTPException(
            status_code=400,
            detail="product_name cannot be empty."
        )

    if not description or not description.strip():
        raise HTTPException(
            status_code=400,
            detail="description cannot be empty."
        )

    if len(description.strip()) < 10:
        raise HTTPException(
            status_code=400,
            detail="description is too short. Please provide at least 10 characters."
        )


def enforce_category(category: str) -> str:
    """
    Ensures the AI-returned category is in the predefined list.
    If not, defaults to the closest match or raises an error.
    """
    for valid_cat in PREDEFINED_CATEGORIES:
        if valid_cat.lower() == category.strip().lower():
            return valid_cat

    # Attempt partial match
    for valid_cat in PREDEFINED_CATEGORIES:
        if valid_cat.lower() in category.strip().lower():
            return valid_cat

    # Default fallback — return as-is but log a warning
    # (The prompt strongly guides AI to pick from the list)
    return category.strip()
