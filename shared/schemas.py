from pydantic import BaseModel, Field
from typing import List, Optional, Any
from datetime import datetime


# ─────────────────────────────────────────
# MODULE 1 — AI Auto-Category & Tag Generator
# ─────────────────────────────────────────

class CategoryRequest(BaseModel):
    """Input schema for the categorization endpoint."""
    product_name: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Name of the product to categorize",
        examples=["Bamboo Toothbrush"]
    )
    description: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        description="Product description",
        examples=["A biodegradable toothbrush made from 100% organic bamboo with charcoal bristles"]
    )


class CategoryResponse(BaseModel):
    """Output schema returned after categorization."""
    id: int
    product_name: str
    primary_category: str
    sub_category: str
    seo_tags: List[str]
    sustainability_filters: List[str]
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    """Standard error response schema."""
    detail: str


# ─────────────────────────────────────────
# MODULE 2 — AI B2B Proposal Generator
# ─────────────────────────────────────────

class ProposalRequest(BaseModel):
    """Input schema for the B2B proposal endpoint."""
    business_name: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Name of the business requesting the proposal",
        examples=["GreenLeaf Restaurant"]
    )
    business_type: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Type/industry of the business",
        examples=["Restaurant"]
    )
    budget: float = Field(
        ...,
        gt=0,
        description="Total budget in INR for sustainable products",
        examples=[25000]
    )
    num_employees: int = Field(
        default=10,
        ge=1,
        description="Number of employees / staff in the business",
        examples=[50]
    )
    requirements: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        description="Business requirements and sustainability goals",
        examples=["We want to replace all single-use plastics in our kitchen and dining area"]
    )


class SuggestedProduct(BaseModel):
    """Schema for a single product in the proposal."""
    product_name: str
    unit_price: float
    quantity: int
    total_cost: float
    reason: str


class ProposalResponse(BaseModel):
    """Output schema for the B2B proposal."""
    id: int
    business_name: str
    business_type: str
    budget: float
    num_employees: int
    requirements: str
    suggested_products: List[Any]
    total_estimated_cost: float
    budget_remaining: float
    budget_utilization_percent: float
    impact_positioning_summary: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
