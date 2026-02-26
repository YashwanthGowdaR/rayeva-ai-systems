# Module 4 — AI WhatsApp Support Bot

## Overview

This module provides an AI-powered WhatsApp customer support bot for Rayeva. It handles order status queries using real database data, answers return policy questions, escalates high-priority issues (refunds, complaints) to a human agent, and logs every conversation for audit and improvement purposes.

---

## Architecture Diagram

```
  ┌─────────────────────────────────────┐
  │         CUSTOMER (WhatsApp)         │
  │  Sends message via WhatsApp         │
  └────────────────┬────────────────────┘
                   │  WhatsApp Message
                   ▼
  ┌─────────────────────────────────────┐
  │         TWILIO WHATSAPP API         │
  │  Receives message webhook           │
  │  Forwards to Rayeva backend         │
  └────────────────┬────────────────────┘
                   │  POST webhook
                   ▼
  ┌─────────────────────────────────────┐
  │         WEBHOOK ROUTER              │
  │         (router.py)                 │
  │  POST /api/v1/whatsapp/webhook      │
  │  Extracts: sender number, message   │
  └────────────────┬────────────────────┘
                   │
                   ▼
  ┌─────────────────────────────────────┐
  │         INTENT DETECTOR             │
  │         (business_logic.py)         │
  │  Classifies message intent:         │
  │  - ORDER_STATUS                     │
  │  - RETURN_POLICY                    │
  │  - REFUND_REQUEST  ← escalate       │
  │  - COMPLAINT       ← escalate       │
  │  - GENERAL_QUERY                    │
  └────────────────┬────────────────────┘
                   │
         ┌─────────┴──────────┐
         │                    │
    ESCALATE?              HANDLE WITH AI
    (REFUND /              │
     COMPLAINT)            ▼
         │         ┌────────────────────┐
         │         │   DATABASE LOOKUP  │
         │         │  (for ORDER_STATUS)│
         │         │  Queries orders    │
         │         │  table by customer │
         │         │  phone / order ID  │
         │         └────────┬───────────┘
         │                  │
         │                  ▼
         │         ┌────────────────────┐
         │         │    AI SERVICE      │
         │         │   (ai_service.py)  │
         │         │  Builds prompt with│
         │         │  intent + context  │
         │         │  Gemini generates  │
         │         │  reply message     │
         │         └────────┬───────────┘
         │                  │
         ▼                  ▼
  ┌─────────────────────────────────────┐
  │         RESPONSE BUILDER            │
  │  - Normal: AI-generated reply       │
  │  - Escalated: "Connecting you to    │
  │    our support team..." + alert     │
  └────────────────┬────────────────────┘
                   │
                   ▼
  ┌─────────────────────────────────────┐
  │         CONVERSATION LOGGER         │
  │         (shared/logger.py)          │
  │  Logs: sender, intent, message,     │
  │  AI reply, timestamp, escalated?    │
  │  Saved to: logs/module4.log         │
  │  Also saved to: DB conversation_logs│
  └────────────────┬────────────────────┘
                   │
                   ▼
  ┌─────────────────────────────────────┐
  │         TWILIO WHATSAPP API         │
  │  Sends reply back to customer       │
  └─────────────────────────────────────┘
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/whatsapp/webhook` | Receives incoming WhatsApp messages from Twilio |
| `GET`  | `/api/v1/whatsapp/logs` | View all conversation logs (admin) |
| `GET`  | `/api/v1/whatsapp/logs/{phone}` | View conversation history for a customer |

---

## Intent Classification

The bot detects intent from the message using keyword matching + AI fallback:

| Intent | Trigger Keywords | Action |
|--------|-----------------|--------|
| `ORDER_STATUS` | "order", "status", "where is", "tracking", "delivered" | Query DB → AI response |
| `RETURN_POLICY` | "return", "exchange", "policy", "how to return" | AI response with policy text |
| `REFUND_REQUEST` | "refund", "money back", "cancel", "charge" | **Escalate to human agent** |
| `COMPLAINT` | "complaint", "damaged", "wrong item", "bad", "angry" | **Escalate to human agent** |
| `GENERAL_QUERY` | anything else | AI response |

---

## Message Flows

### Flow 1 — Order Status Query

```
Customer: "Hi, what is the status of my order ORD-1023?"

  → Intent: ORDER_STATUS
  → DB query: SELECT * FROM orders WHERE order_id = 'ORD-1023'
  → AI prompt: "Customer asked about order ORD-1023.
                Order status: Shipped. Expected delivery: March 2.
                Write a friendly WhatsApp reply."
  → Reply: "Hi! Your order ORD-1023 has been shipped and is
            expected to arrive by March 2, 2026. 📦
            Track it here: [link]"
```

### Flow 2 — Return Policy Question

```
Customer: "How do I return a product?"

  → Intent: RETURN_POLICY
  → AI prompt: "Customer asked about return policy.
                Policy: 7-day returns, product must be unused.
                Write a friendly WhatsApp reply."
  → Reply: "Hi! We accept returns within 7 days of delivery.
            The product must be unused and in original packaging.
            Reply with your order ID to start the return process. 🌿"
```

### Flow 3 — Refund / Complaint (Escalation)

```
Customer: "I want a refund, this product was damaged."

  → Intent: REFUND_REQUEST + COMPLAINT
  → Escalation triggered
  → Auto-reply: "We're sorry to hear that! 😔 I'm connecting
                 you to our support team right away.
                 Someone will respond within 2 hours."
  → Internal alert sent to support team
  → Conversation logged with flag: escalated = True
```

---

## AI Prompt Design

### Order Status Prompt
```
You are a friendly WhatsApp customer support bot for Rayeva,
a sustainable commerce platform.

A customer has asked about their order.
Customer Message : {message}
Order ID         : {order_id}
Order Status     : {status}
Expected Delivery: {delivery_date}
Products Ordered : {products}

Write a warm, concise WhatsApp reply (max 3 sentences).
Use 1 relevant emoji. Do not use markdown formatting.
```

### Return Policy Prompt
```
You are a friendly WhatsApp customer support bot for Rayeva.

A customer has asked about return or exchange policy.
Customer Message: {message}
Return Policy   : Returns accepted within 7 days. Product must
                  be unused and in original packaging. Customer
                  pays return shipping. Refunds within 5-7 days.

Write a warm, concise WhatsApp reply (max 4 sentences).
Use 1 relevant emoji. Do not use markdown formatting.
```

### General Query Prompt
```
You are a friendly WhatsApp customer support bot for Rayeva,
a sustainable eco-friendly products platform.

Customer Message: {message}

Answer helpfully and concisely. If you cannot answer,
suggest they contact support@rayeva.com.
Max 3 sentences, 1 emoji, no markdown.
```

---

## Files to Create

```
modules/module4_whatsapp/
  ├── __init__.py
  ├── business_logic.py   → intent detection, escalation logic
  ├── ai_service.py       → Gemini prompt building per intent
  └── router.py           → webhook POST + admin GET endpoints

database/
  └── models.py           → ConversationLog table (add to existing)

shared/
  └── schemas.py          → WhatsApp schemas (add to existing)

logs/
  └── module4.log         → auto-generated at runtime
```

---

## Database Table — `conversation_logs`

| Column | Type | Description |
|--------|------|-------------|
| `id` | Integer PK | Auto-increment |
| `sender_phone` | String | Customer WhatsApp number |
| `customer_message` | Text | Original message from customer |
| `detected_intent` | String | ORDER_STATUS / RETURN_POLICY / etc. |
| `ai_reply` | Text | The reply sent back to customer |
| `escalated` | Boolean | True if routed to human agent |
| `order_id_referenced` | String | Order ID mentioned (if any) |
| `created_at` | DateTime | Timestamp of conversation |

---

## Environment Variables Required

```
GEMINI_API_KEY=your_key        # Already in .env
TWILIO_ACCOUNT_SID=your_sid    # From Twilio dashboard
TWILIO_AUTH_TOKEN=your_token   # From Twilio dashboard
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
SUPPORT_ALERT_EMAIL=support@rayeva.com
```

---

## Integration Setup (Twilio)

1. Create a free Twilio account at [twilio.com](https://twilio.com)
2. Enable the **WhatsApp Sandbox** in Twilio Console
3. Set the webhook URL in Twilio to:
   `https://your-domain.com/api/v1/whatsapp/webhook`
4. For local testing, use **ngrok** to expose localhost:
   `ngrok http 8000`
   Then set the ngrok URL as the Twilio webhook

---

## Error Handling

| Scenario | Response |
|----------|----------|
| Order ID not found in DB | "I couldn't find that order. Please check the ID and try again." |
| Twilio webhook delivery failure | Retry with exponential backoff |
| AI returns empty/invalid reply | Fallback static response per intent |
| Rate limit hit | Queue message, reply with delay notice |
| Unknown intent after AI | Route to GENERAL_QUERY handler |

---

## Tech Stack

- **Runtime:** Python + FastAPI
- **AI:** Gemini 2.5 Flash
- **WhatsApp Integration:** Twilio WhatsApp API
- **Database:** SQLite via SQLAlchemy
- **Logging:** shared `logger.py` + DB conversation_logs table
- **Local Testing:** ngrok
- **Config:** `.env` for all API keys
