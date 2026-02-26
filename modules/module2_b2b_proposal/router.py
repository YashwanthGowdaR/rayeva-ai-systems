import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from database.models import ProposalResult
from shared.schemas import ProposalRequest, ProposalResponse
from modules.module2_b2b_proposal.business_logic import validate_proposal_input
from modules.module2_b2b_proposal.ai_service import generate_proposal

router = APIRouter(
    prefix="/api/v1/proposal",
    tags=["Module 2 — AI B2B Proposal Generator"],
)


@router.post(
    "/",
    response_model=ProposalResponse,
    summary="Generate a B2B sustainable product proposal",
    description=(
        "Provide your business details, budget, and requirements. "
        "The AI will suggest a sustainable product mix, allocate the budget, "
        "provide cost breakdown, and write an impact positioning summary. "
        "The result is stored in the database."
    )
)
def create_proposal(request: ProposalRequest, db: Session = Depends(get_db)):
    """
    POST /api/v1/proposal/
    Generates a full B2B sustainable product proposal using AI.
    """
    # Step 1: Validate input
    validate_proposal_input(
        request.business_name,
        request.business_type,
        request.budget,
        request.requirements
    )

    # Step 2: Call AI service
    ai_result = generate_proposal(
        business_name=request.business_name,
        business_type=request.business_type,
        budget=request.budget,
        requirements=request.requirements,
        num_employees=request.num_employees
    )

    # Step 3: Save to database
    record = ProposalResult(
        business_name=request.business_name,
        business_type=request.business_type,
        budget=request.budget,
        num_employees=request.num_employees,
        requirements=request.requirements,
        suggested_products=json.dumps(ai_result.get("suggested_products", [])),
        total_estimated_cost=ai_result.get("total_estimated_cost", 0),
        budget_remaining=ai_result.get("budget_remaining", 0),
        budget_utilization_percent=ai_result.get("budget_utilization_percent", 0),
        impact_positioning_summary=ai_result.get("impact_positioning_summary", ""),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    # Step 4: Return structured response
    return ProposalResponse(
        id=record.id,
        business_name=record.business_name,
        business_type=record.business_type,
        budget=record.budget,
        num_employees=record.num_employees,
        requirements=record.requirements,
        suggested_products=json.loads(record.suggested_products),
        total_estimated_cost=record.total_estimated_cost,
        budget_remaining=record.budget_remaining,
        budget_utilization_percent=record.budget_utilization_percent,
        impact_positioning_summary=record.impact_positioning_summary,
        created_at=record.created_at,
    )


@router.get(
    "/{record_id}",
    response_model=ProposalResponse,
    summary="Fetch a proposal by ID",
    description="Returns a previously generated B2B proposal by its database ID."
)
def get_proposal(record_id: int, db: Session = Depends(get_db)):
    """
    GET /api/v1/proposal/{record_id}
    Fetches a saved proposal by ID.
    """
    record = db.query(ProposalResult).filter(ProposalResult.id == record_id).first()

    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"No proposal found with ID {record_id}."
        )

    return ProposalResponse(
        id=record.id,
        business_name=record.business_name,
        business_type=record.business_type,
        budget=record.budget,
        num_employees=record.num_employees,
        requirements=record.requirements,
        suggested_products=json.loads(record.suggested_products),
        total_estimated_cost=record.total_estimated_cost,
        budget_remaining=record.budget_remaining,
        budget_utilization_percent=record.budget_utilization_percent,
        impact_positioning_summary=record.impact_positioning_summary,
        created_at=record.created_at,
    )
