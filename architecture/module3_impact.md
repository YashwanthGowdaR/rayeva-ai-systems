# Module 3 — AI Impact Reporting Generator

## Overview

This module automatically generates a human-readable environmental impact report for every order placed on the Rayeva platform. Using AI and logic-based estimation, it calculates plastic saved, carbon avoided, and local sourcing impact, then stores the report alongside the order in the database.

---

## Architecture Diagram

```
  ┌─────────────────────────────────────┐
  │         ORDER EVENT TRIGGER         │
  │  (order placed / order confirmed)   │
  │  { order_id, products[], quantity } │
  └────────────────┬────────────────────┘
                   │
                   ▼
  ┌─────────────────────────────────────┐
  │       IMPACT CALCULATOR             │
  │       (business_logic.py)           │
  │  Logic-based estimations:           │
  │  - Plastic saved (grams)            │
  │    → based on product category      │
  │      and quantity ordered           │
  │  - Carbon avoided (kg CO2)          │
  │    → based on product material      │
  │      and local vs imported source   │
  │  - Local sourcing %                 │
  │    → checks product origin tags     │
  └────────────────┬────────────────────┘
                   │
                   ▼
  ┌─────────────────────────────────────┐
  │         AI SERVICE                  │
  │         (ai_service.py)             │
  │  Builds prompt with:                │
  │  - Order details                    │
  │  - Pre-calculated impact numbers    │
  │  Gemini generates:                  │
  │  - Human-readable impact statement  │
  │  - Suggestions for further impact   │
  └────────────────┬────────────────────┘
                   │
                   ▼
  ┌─────────────────────────────────────┐
  │         DATABASE                    │
  │         (models.py)                 │
  │  Stores impact report:              │
  │  - order_id (FK)                    │
  │  - plastic_saved_grams              │
  │  - carbon_avoided_kg                │
  │  - local_sourcing_percent           │
  │  - impact_statement (AI text)       │
  │  - created_at                       │
  └────────────────┬────────────────────┘
                   │
                   ▼
  ┌─────────────────────────────────────┐
  │         API RESPONSE                │
  │  Structured JSON + stored report    │
  └─────────────────────────────────────┘
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/impact/` | Generate impact report for an order |
| `GET`  | `/api/v1/impact/{order_id}` | Fetch impact report by order ID |

---

## Input

```json
{
  "order_id": "ORD-1023",
  "products": [
    { "name": "Bamboo Cutlery Set",  "quantity": 20 },
    { "name": "Compostable Bin Bags","quantity": 5  }
  ],
  "shipping_origin": "local"
}
```

## Output

```json
{
  "order_id": "ORD-1023",
  "plastic_saved_grams": 480,
  "carbon_avoided_kg": 2.4,
  "local_sourcing_percent": 100,
  "impact_statement": "By choosing Rayeva's sustainable products for order ORD-1023,
    you saved approximately 480g of plastic from entering landfills and avoided 2.4kg
    of CO2 emissions. All products were locally sourced, further reducing your carbon
    footprint by eliminating long-distance shipping.",
  "created_at": "2026-02-26T10:30:00"
}
```

---

## Logic-Based Estimation Rules

### Plastic Saved (grams)
Each product category has a predefined plastic displacement value:

| Product Category | Plastic Saved per Unit |
|-----------------|----------------------|
| Bamboo Cutlery Set | 15g |
| Compostable Coffee Cup | 8g |
| Stainless Steel Straw | 3g |
| Organic Cotton Tote Bag | 25g |
| Compostable Bin Bags | 20g |
| Refillable Soap Dispenser | 40g |

**Formula:** `plastic_saved = sum(plastic_per_unit × quantity)` for each product

### Carbon Avoided (kg CO2)
- Local sourcing: `carbon_avoided = 0.05 kg CO2 × total_units`
- Regional sourcing: `carbon_avoided = 0.03 kg CO2 × total_units`
- Imported sourcing: `carbon_avoided = 0.01 kg CO2 × total_units`

### Local Sourcing %
- Count products tagged as `local-sourced`
- `local_sourcing_percent = (local_products / total_products) × 100`

---

## AI Prompt Design

```
You are a sustainability reporting AI for Rayeva.

Given the following order impact data, write a 3-4 sentence
human-readable impact statement that:
1. Addresses the customer directly
2. Mentions specific numbers (plastic saved, carbon avoided)
3. Highlights local sourcing if applicable
4. Ends with an encouraging message

Order ID       : {order_id}
Plastic Saved  : {plastic_saved_grams}g
Carbon Avoided : {carbon_avoided_kg} kg CO2
Local Sourcing : {local_sourcing_percent}%
Products Used  : {product_names}

Return only the impact statement text. No JSON, no formatting.
```

---

## Files to Create

```
modules/module3_impact/
  ├── __init__.py
  ├── business_logic.py   → plastic/carbon/sourcing calculation logic
  ├── ai_service.py       → Gemini prompt + response parsing
  └── router.py           → POST + GET endpoints

database/
  └── models.py           → ImpactReport table (add to existing file)

shared/
  └── schemas.py          → ImpactRequest, ImpactResponse (add to existing)

logs/
  └── module3.log         → auto-generated at runtime
```

---

## Database Table — `impact_reports`

| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer PK | Auto-increment |
| `order_id` | String | The order reference |
| `products_json` | Text | JSON list of products + quantities |
| `plastic_saved_grams` | Float | Estimated grams of plastic saved |
| `carbon_avoided_kg` | Float | Estimated kg CO2 avoided |
| `local_sourcing_percent` | Float | % of locally sourced products |
| `impact_statement` | Text | AI-generated human-readable report |
| `created_at` | DateTime | Timestamp |

---

## Error Handling

| Scenario | Response |
|----------|----------|
| Empty order / no products | 400 Bad Request |
| Unknown product name | Use default category values |
| AI returns empty statement | 500 with fallback message |
| Order ID not found (GET) | 404 Not Found |

---

## Tech Stack

- **Runtime:** Python + FastAPI
- **AI:** Gemini 2.5 Flash (same as Module 1 & 2)
- **Database:** SQLite via SQLAlchemy
- **Logging:** shared `logger.py`
- **Config:** `.env` for API key
