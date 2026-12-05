Baitraze

Every transaction accounted for. Every project financially transparent.

Baitraze is a full-stack financial accountability, expense tracking, and AI-assisted financial intelligence platform built with Python (FastAPI), PostgreSQL, Vanilla JavaScript, and the Google Gemini API ("google-genai" SDK). It enables individuals, project owners, and stakeholders to record personal and project expenses, track instalment payments, verify supplier transactions, and generate context-grounded AI spending insights.

---

Live Deployment & API Documentation

- Live Web Application (Frontend): https://baitraze.netlify.app/
- Live REST API: https://baitraze.onrender.com
- Interactive Swagger Documentation: https://baitraze.onrender.com/docs
- Health Check Endpoint: "GET /health"

---

Why Baitraze?

Managing finances across personal budgets, construction sites, and multi-stakeholder projects requires more than simple transaction logging. Baitraze enforces structured accountability—separating personal expenses from multi-currency project ledgers, supporting supplier verification workflows, and providing automated AI summaries grounded directly in authenticated user records.

Multi-Currency Support

Each project is configured with its own operating currency at creation so budgets, purchases, and reports reflect accurate regional denominations:

- Nigerian Naira ("NGN" — ₦)
- United States Dollar ("USD" — $)
- British Pound Sterling ("GBP" — £)
- Euro ("EUR" — €)
- Japanese Yen ("JPY" — ¥)
- Chinese Yuan Renminbi ("CNY" — ¥)

---

Implemented Core Features

Feature| Implementation Status| Technical Details
Authentication & Durable Sessions| Live| JWT-based authentication ("python-jose" / "passlib") with configurable token expiration and PostgreSQL user persistence.
Personal Expense Management| Live| Full CRUD ("POST", "GET", "PUT", "DELETE") and category/period aggregation via "/api/personal-expenses".
AI Financial Insights & Summaries| Live| Context-grounded financial analysis powered by the Google Gemini API ("google-genai") via "/api/ai" endpoints.
Project Financial Management| Live| Project creation, budget tracking, itemized purchases, and multi-currency ledger isolation.
Instalment Payment Tracking| Live| Tracks partial payments, balances due, and payment schedules against project purchases.
Supplier & Stakeholder Collaboration| Live| Role-based access control allowing suppliers to review, accept, or dispute transaction records.
Reconciliation, Audit & Reporting| Live| Discrepancy resolution, activity history, and structured daily/weekly/monthly reporting.

---

AI-Powered Financial Intelligence Architecture

Baitraze integrates the Google Gemini API ("google-genai" Python SDK) directly into the FastAPI backend to transform raw transaction records into structured, human-readable financial summaries and anomaly alerts.

How the AI Pipeline Works

1. Authenticated Data Retrieval: When a user requests insights, FastAPI queries only records scoped to the authenticated "user_id" and authorized "project_id" from the database via SQLAlchemy.
2. Deterministic Pre-Aggregation: Backend services compute exact totals, category breakdowns, date ranges, and transaction counts in Python before invoking the LLM—reducing arithmetic hallucinations.
3. Context-Grounded Prompt Construction: Aggregated metrics and recent line items are serialized into a structured prompt context with instructions restricting responses to the supplied ledger data.
4. Structured Response & Guardrails: Outputs provide concise spending summaries, category observations, and budgeting notes alongside an explicit non-advisory disclaimer.
5. Latency & Token Controls: Input transaction payloads are capped and pre-summarized to keep prompt size compact and improve response efficiency.

Example AI Endpoint Input & Output

Example Request ("POST /api/ai/insights"):

{
  "scope": "personal",
  "period_days": 30,
  "focus": "spending_summary"
}

Illustrative Response ("200 OK"):

{
  "status": "success",
  "model": "gemini-2.5-flash",
  "records_analyzed": 18,
  "total_spent": 245500.00,
  "currency": "NGN",
  "insights": {
    "summary": "You recorded 18 personal transactions totaling ₦245,500.00 over the past 30 days.",
    "top_categories": [
      {
        "category": "Materials & Logistics",
        "amount": 132000.00,
        "share_percent": 53.8
      },
      {
        "category": "Utilities & Internet",
        "amount": 48500.00,
        "share_percent": 19.8
      },
      {
        "category": "Food & Daily Ops",
        "amount": 39000.00,
        "share_percent": 15.9
      }
    ],
    "observations": [
      "Materials & Logistics accounts for more than half of total expenditure.",
      "Two high-value transactions exceeded the 30-day average transaction size."
    ],
    "recommendations": [
      "Consider setting a dedicated category budget for recurring logistics expenses."
    ]
  },
  "disclaimer": "AI-generated insights are grounded in recorded Baitraze transactions and are for informational support only."
}

«Note: The request and response above are illustrative API examples, not a guarantee of the exact live endpoint schema or response values.»

Output Verification & Testing

- Deterministic Math Check: Financial totals and category percentages are calculated in Python before AI generation.
- Schema & Fallback Validation: API responses can be validated using Pydantic schemas.
- Graceful Error Handling: AI service failures, missing API credentials, or upstream rate limits should be handled without crashing client sessions.

---

System Architecture

flowchart TB
    U[Users, Project Owners & Suppliers]

    subgraph FRONTEND["Frontend (Netlify)"]
        UI[Vanilla JS SPA Interface]
        CSS[Responsive CSS Styling]
        DASH[Personal & Project Dashboards]
        AIVIEW[AI Insights Panel]
    end

    subgraph BACKEND["Backend API (Render — Python / FastAPI)"]
        API[REST API & OpenAPI Docs]
        AUTH[JWT Authentication & RBAC]
        PEXP[Personal Expense Service]
        PROJ[Project, Instalment & Supplier Services]
        RECON[Reconciliation & Audit Log]
        AICONTEXT[Financial Aggregator]
        AISVC[Gemini AI Service - google-genai]
    end

    subgraph DATABASE["Persistence Layer"]
        PG[(PostgreSQL — Production)]
        SQLITE[(SQLite — Local Development)]
    end

    GEMINI[Google Gemini API]

    U --> UI
    UI --> CSS
    UI --> DASH
    UI --> AIVIEW

    DASH --> API
    AIVIEW --> API

    API --> AUTH
    API --> PEXP
    API --> PROJ
    API --> RECON
    API --> AICONTEXT

    AUTH --> PG
    PEXP --> PG
    PROJ --> PG
    RECON --> PG
    AICONTEXT --> PG

    PG -. Local Development Alternative .-> SQLITE

    AICONTEXT --> AISVC
    AISVC <--> GEMINI
    AISVC --> AIVIEW

---

Financial Accountability Workflow

flowchart TD
    A[Authenticate via JWT Session]
    B[Create Personal Record or Multi-Currency Project]
    C[Log Expense or Instalment Purchase]
    D[Submit Project Transaction for Supplier Review]
    E{Supplier Verification}
    F[Accepted into Verified Ledger]
    G[Disputed & Flagged for Reconciliation]
    H[Resolve Discrepancy & Log Audit Trail]
    I[Aggregate Financial Metrics in Backend]
    J[Generate Gemini AI Spending Insights & Reports]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|Accept| F
    E -->|Dispute| G
    G --> H
    H --> F
    F --> I
    I --> J

---

Technology Stack

Category| Technology
Backend Framework| Python 3.11+, FastAPI, Uvicorn
AI / LLM Integration| Google Gemini API ("google-genai" SDK)
Data Validation| Pydantic
Database & ORM| PostgreSQL, SQLite, SQLAlchemy
Authentication| JWT ("python-jose"), password hashing ("passlib" / bcrypt)
Frontend| HTML5, CSS3, Vanilla JavaScript, Fetch API
Deployment| Render, Netlify
Version Control| Git & GitHub

---

Local Setup & Environment Variables

1. Clone the Repository

git clone https://github.com/realjeffvictor/baitraze.git
cd baitraze/backend

2. Install Dependencies

pip install -r requirements.txt

3. Configure Environment Variables

Create a ".env" file in the backend directory.

DATABASE_URL=sqlite:///./baitraze.db
JWT_SECRET_KEY=your-secure-random-secret
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=43200
GEMINI_API_KEY=your-google-ai-studio-api-key
ENVIRONMENT=development

For production, configure environment variables through your hosting provider rather than committing secrets to Git.

4. Run the FastAPI Server

uvicorn main:app --reload

The API will be available at:

- API Base: http://127.0.0.1:8000
- Swagger Documentation: http://127.0.0.1:8000/docs

---

Security and Data Integrity

- User & Role Isolation: Personal expense and project queries should be scoped to authenticated user IDs and project role permissions.
- Secret Management: Production credentials ("DATABASE_URL", "JWT_SECRET_KEY", "GEMINI_API_KEY") should be injected through Render environment variables and excluded from Git.
- Auditability: Supplier acceptance, disputes, and reconciliation updates preserve historical transaction state.
- AI Context Boundaries: AI insights are generated from authorized transaction context rather than unrestricted database access.
- Financial Integrity: Backend-calculated values remain the source of truth for financial totals.

---

Roadmap

- [x] Personal expense tracking and CRUD functionality.
- [x] PostgreSQL production persistence.
- [x] SQLite local development support.
- [x] Google Gemini API integration for financial insights.
- [x] Automated pytest suite for API endpoints and AI schema validation.
- [x] Exportable PDF/CSV financial and AI summary reports.
- [x] Multi-project comparative cash-flow analytics.

---

Why I Started Baitraze

Baitraze grew out of a real-world financial accountability challenge: supervising construction and procurement operations remotely while keeping project owners, suppliers, and stakeholders aligned on every purchase and instalment payment.

The experience highlighted the importance of transparent records, verifiable transactions, and clear financial reporting.

Baitraze brings these principles together with structured backend accounting workflows and AI-assisted summaries to make financial records easier to understand and manage across personal spending and projects.

---

Author

Victor Onjefu Isaac

- GitHub: "realjeffvictor" (https://github.com/realjeffvictor)
- LinkedIn: Add your LinkedIn profile URL
- Email: Add your professional email
- Portfolio: Add your portfolio URL

---

Baitraze — Every transaction accounted for. Every project financially transparent.