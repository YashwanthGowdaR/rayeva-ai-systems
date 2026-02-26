from fastapi import HTTPException

# ─────────────────────────────────────────────────────────────
# BUSINESS TYPES
# The AI generates proposals tailored to these business types.
# ─────────────────────────────────────────────────────────────
BUSINESS_TYPES = [
    "Restaurant",
    "Hotel",
    "Corporate Office",
    "Retail Store",
    "School / Educational Institution",
    "Hospital / Healthcare",
    "Event Management Company",
    "Gym / Fitness Center",
    "Salon / Spa",
    "E-commerce Brand",
]

# ─────────────────────────────────────────────────────────────
# SUSTAINABLE PRODUCT CATALOG
# Reference catalog the AI uses to suggest product mixes.
# Each entry has: name, unit_price (INR), category, sustainability tags
# ─────────────────────────────────────────────────────────────
PRODUCT_CATALOG = [
    {"name": "Bamboo Cutlery Set",        "unit_price": 120,  "category": "Kitchen",       "tags": ["plastic-free", "biodegradable"]},
    {"name": "Recycled Paper Notebooks",  "unit_price": 85,   "category": "Office",        "tags": ["recycled", "zero-waste"]},
    {"name": "Organic Cotton Tote Bags",  "unit_price": 150,  "category": "Packaging",     "tags": ["organic", "plastic-free", "reusable"]},
    {"name": "Bamboo Toothbrush Pack",    "unit_price": 95,   "category": "Personal Care", "tags": ["plastic-free", "biodegradable", "vegan"]},
    {"name": "Beeswax Food Wraps",        "unit_price": 200,  "category": "Kitchen",       "tags": ["compostable", "plastic-free"]},
    {"name": "Stainless Steel Straws",    "unit_price": 60,   "category": "Kitchen",       "tags": ["plastic-free", "reusable"]},
    {"name": "Compostable Bin Bags",      "unit_price": 180,  "category": "Waste",         "tags": ["compostable", "biodegradable"]},
    {"name": "Refillable Soap Dispensers","unit_price": 250,  "category": "Personal Care", "tags": ["plastic-free", "zero-waste"]},
    {"name": "Solar-Powered LED Lights",  "unit_price": 850,  "category": "Energy",        "tags": ["renewable", "zero-waste"]},
    {"name": "Seed Paper Business Cards", "unit_price": 40,   "category": "Office",        "tags": ["biodegradable", "zero-waste"]},
    {"name": "Recycled Plastic Furniture","unit_price": 3500, "category": "Furniture",     "tags": ["recycled", "upcycled"]},
    {"name": "Bamboo Desk Organizer",     "unit_price": 320,  "category": "Office",        "tags": ["biodegradable", "plastic-free"]},
    {"name": "Organic Herbal Tea Packs",  "unit_price": 220,  "category": "Food",          "tags": ["organic", "fair-trade", "vegan"]},
    {"name": "Compostable Coffee Cups",   "unit_price": 75,   "category": "Kitchen",       "tags": ["compostable", "plastic-free"]},
    {"name": "Hemp Fiber Cleaning Cloths","unit_price": 110,  "category": "Cleaning",      "tags": ["biodegradable", "plastic-free"]},
]

# ─────────────────────────────────────────────────────────────
# BUDGET CONSTRAINTS
# ─────────────────────────────────────────────────────────────
MIN_BUDGET = 1000    # INR
MAX_BUDGET = 500000  # INR


def validate_proposal_input(business_name: str, business_type: str, budget: float, requirements: str):
    """
    Validates the B2B proposal request inputs.
    Raises HTTP 400 if validation fails.
    """
    if not business_name or not business_name.strip():
        raise HTTPException(status_code=400, detail="business_name cannot be empty.")

    if not business_type or not business_type.strip():
        raise HTTPException(status_code=400, detail="business_type cannot be empty.")

    if not requirements or not requirements.strip():
        raise HTTPException(status_code=400, detail="requirements cannot be empty.")

    if len(requirements.strip()) < 10:
        raise HTTPException(
            status_code=400,
            detail="requirements is too short. Please provide at least 10 characters."
        )

    if budget < MIN_BUDGET:
        raise HTTPException(
            status_code=400,
            detail=f"Budget too low. Minimum budget is ₹{MIN_BUDGET}."
        )

    if budget > MAX_BUDGET:
        raise HTTPException(
            status_code=400,
            detail=f"Budget too high. Maximum budget supported is ₹{MAX_BUDGET}."
        )


def get_catalog_summary() -> str:
    """Returns a formatted string of the product catalog for use in prompts."""
    lines = []
    for p in PRODUCT_CATALOG:
        tags = ", ".join(p["tags"])
        lines.append(f"  - {p['name']} | ₹{p['unit_price']} per unit | Category: {p['category']} | Tags: {tags}")
    return "\n".join(lines)
