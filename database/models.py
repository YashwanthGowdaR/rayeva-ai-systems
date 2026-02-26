from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from datetime import datetime, timezone
from database.db import Base


class CategoryResult(Base):
    """Table to store AI auto-categorization results for products."""

    __tablename__ = "category_results"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    primary_category = Column(String(100), nullable=False)
    sub_category = Column(String(100), nullable=False)
    seo_tags = Column(Text, nullable=False)            # stored as JSON string
    sustainability_filters = Column(Text, nullable=False)  # stored as JSON string
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ProposalResult(Base):
    """Table to store AI-generated B2B sustainable product proposals."""

    __tablename__ = "proposal_results"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    business_name = Column(String(255), nullable=False)
    business_type = Column(String(100), nullable=False)
    budget = Column(Float, nullable=False)
    num_employees = Column(Integer, nullable=False, default=1)
    requirements = Column(Text, nullable=False)
    suggested_products = Column(Text, nullable=False)        # stored as JSON string
    total_estimated_cost = Column(Float, nullable=False)
    budget_remaining = Column(Float, nullable=False)
    budget_utilization_percent = Column(Float, nullable=False)
    impact_positioning_summary = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
