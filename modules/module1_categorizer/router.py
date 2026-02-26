import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from database.models import CategoryResult
from shared.schemas import CategoryRequest, CategoryResponse
from modules.module1_categorizer.business_logic import validate_input
from modules.module1_categorizer.ai_service import generate_category

router = APIRouter(
    prefix="/api/v1/categorize",
    tags=["Module 1 — AI Auto-Category & Tag Generator"],
)


@router.post(
    "/",
    response_model=CategoryResponse,
    summary="Auto-categorize a product using AI",
    description=(
        "Provide a product name and description. "
        "The AI will assign a primary category, sub-category, "
        "SEO tags, and sustainability filters. "
        "The result is stored in the database."
    )
)
def categorize_product(request: CategoryRequest, db: Session = Depends(get_db)):
    """
    POST /api/v1/categorize/
    Accepts product_name and description, returns AI-generated categorization.
    """
    # Step 1: Validate input
    validate_input(request.product_name, request.description)

    # Step 2: Call AI service
    ai_result = generate_category(request.product_name, request.description)

    # Step 3: Save to database
    record = CategoryResult(
        product_name=request.product_name,
        description=request.description,
        primary_category=ai_result.get("primary_category", ""),
        sub_category=ai_result.get("sub_category", ""),
        seo_tags=json.dumps(ai_result.get("seo_tags", [])),
        sustainability_filters=json.dumps(ai_result.get("sustainability_filters", [])),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    # Step 4: Return structured response
    return CategoryResponse(
        id=record.id,
        product_name=record.product_name,
        primary_category=record.primary_category,
        sub_category=record.sub_category,
        seo_tags=json.loads(record.seo_tags),
        sustainability_filters=json.loads(record.sustainability_filters),
        created_at=record.created_at,
    )


@router.get(
    "/{record_id}",
    response_model=CategoryResponse,
    summary="Fetch a categorization result by ID",
    description="Returns a previously saved AI categorization result by its database ID."
)
def get_category_result(record_id: int, db: Session = Depends(get_db)):
    """
    GET /api/v1/categorize/{record_id}
    Fetches a saved categorization result by its ID.
    """
    record = db.query(CategoryResult).filter(CategoryResult.id == record_id).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"No categorization result found with ID {record_id}."
        )

    return CategoryResponse(
        id=record.id,
        product_name=record.product_name,
        primary_category=record.primary_category,
        sub_category=record.sub_category,
        seo_tags=json.loads(record.seo_tags),
        sustainability_filters=json.loads(record.sustainability_filters),
        created_at=record.created_at,
    )
