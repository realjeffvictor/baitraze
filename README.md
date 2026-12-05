
# Baitraze

**Every transaction accounted for. Every project financially transparent.**

Baitraze is a multi-currency financial accountability and expense management platform designed to help individuals, project owners, and stakeholders manage personal spending and project finances with transparency.

It combines expense tracking, project financial management, instalment payments, supplier collaboration, transaction verification, financial reporting, and AI-powered financial insights.

Baitraze integrates Google's Gemini models to generate context-aware financial insights and project summaries grounded in application data.

---

## Overview

Managing finances across personal activities, projects, suppliers, and stakeholders requires accurate records and clear accountability.

Baitraze provides a centralized environment for tracking financial activities, monitoring payments, reviewing expenses, and understanding how money is being spent.

The platform supports personal financial management alongside project-based financial tracking, with project-specific currency selection.

### Live Application

- **Frontend:** https://baitraze.netlify.app/
- **Backend API:** https://baitraze.onrender.com
- **GitHub Repository:** https://github.com/realjeffvictor/baitraze

---

## Core Features

### Personal Financial Management

- Record and manage personal expenses.
- Organize spending activities.
- Review financial records.
- Monitor spending summaries.

### Project Financial Management

- Create and manage financial projects.
- Select a project currency.
- Record purchases and expenses.
- Track project spending.
- Monitor instalment payments.
- Review project financial summaries.

### Multi-Currency Projects

Projects can be configured with a preferred currency, including:

- Nigerian Naira (NGN)
- US Dollar (USD)
- British Pound Sterling (GBP)
- Euro (EUR)
- Japanese Yen (JPY)
- Chinese Yuan Renminbi (CNY)

Currency selection allows financial records to be presented in the project's chosen currency.

Project currency selection should not be confused with automatic exchange-rate conversion.

### Supplier and Stakeholder Collaboration

- Invite project participants.
- Support role-based access.
- Allow suppliers to review submitted transactions.
- Support transaction acceptance and dispute workflows.
- Improve transparency between project owners and participants.

### Financial Reporting

- Generate financial reports.
- Review spending summaries.
- Monitor purchases and payments.
- Understand project financial activity.
- Support reconciliation and accountability.

### AI-Powered Financial Intelligence

Baitraze includes an integrated AI service powered by Google's Gemini API.

Implemented AI capabilities include:

- AI-generated project summaries.
- AI-assisted spending summaries and insights.
- Context-aware financial explanations.
- Natural-language interpretation of relevant financial records.

The AI functionality is integrated into the application rather than being only a proposed feature.

---

## AI Engineering Architecture

Baitraze uses Google's Gemini API through the `google-genai` SDK to provide language-model-powered financial summaries and insights.

The application separates financial data management from AI-generated interpretation.

### AI Processing Flow

1. An authenticated user requests a financial insight or project summary.
2. The backend identifies the relevant application context.
3. Financial information is retrieved from the application's persistence layer.
4. The backend prepares structured context for the AI request.
5. The Gemini service generates a contextual summary or explanation.
6. The application returns the generated result to the user.

Financial totals and transaction records remain application data. The language model is used to interpret and explain contextual information rather than serving as the authoritative accounting system.

### AI Grounding and Reliability

The architecture is designed around:

- Context-aware prompting.
- Relevant financial data supplied by backend services.
- Separation of financial calculations from language generation.
- Controlled exposure of application data.
- Backend validation of user requests.
- Avoiding unsupported claims about financial records.
- Secure handling of API credentials.

AI-generated summaries are informational and should not be treated as independently verified accounting statements or professional financial advice.

---

## System Architecture

```mermaid
flowchart TB
    USER[Authenticated User]

    subgraph FRONTEND["Frontend - Netlify"]
        UI[Web Application]
        DASH[Personal and Project Dashboards]
        EXPUI[Expense Management]
        REPORTUI[Financial Summaries]
        AIUI[AI Insights Interface]
    end

    subgraph BACKEND["Backend - FastAPI / Render"]
        API[REST API]
        AUTH[Authentication and JWT]
        USERM[User Management]
        PERSONAL[Personal Expense Services]
        PROJECT[Project Management]
        PAYMENT[Purchases and Payments]
        COLLAB[Supplier and Stakeholder Services]
        REPORT[Financial Reporting]
        AIROUTE[AI Summary and Insights Endpoint]
        CONTEXT[Financial Context Preparation]
        GEMINI[Gemini Service]
    end

    subgraph DATA["Persistence Layer"]
        PG[(PostgreSQL - Production)]
        SQLITE[(SQLite - Fallback / Development)]
    end

    GEMINIAPI[Google Gemini API]

    USER --> UI
    UI --> DASH
    UI --> EXPUI
    UI --> REPORTUI
    UI --> AIUI

    DASH --> API
    EXPUI --> API
    REPORTUI --> API
    AIUI --> API

    API --> AUTH
    API --> USERM
    API --> PERSONAL
    API --> PROJECT
    API --> PAYMENT
    API --> COLLAB
    API --> REPORT
    API --> AIROUTE

    USERM --> PG
    PERSONAL --> PG
    PROJECT --> PG
    PAYMENT --> PG
    COLLAB --> PG
    REPORT --> PG

    PG -. Development / fallback configuration .-> SQLITE

    AIROUTE --> CONTEXT
    CONTEXT --> GEMINI
    GEMINI --> GEMINIAPI
    GEMINIAPI --> GEMINI
    GEMINI --> AIROUTE
    AIROUTE --> AIUI
```

### Architecture Principles

- REST-based backend communication.
- Separation of API routes and business logic.
- Persistent relational data storage.
- Authentication-aware application access.
- Dedicated AI service integration.
- Financial context preparation before LLM invocation.
- Environment-based configuration for deployment.
- Separation of financial records from AI-generated interpretations.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend Language | Python |
| API Framework | FastAPI |
| ORM | SQLAlchemy |
| Production Database | PostgreSQL |
| Development / Fallback Database | SQLite |
| AI Provider | Google Gemini |
| AI SDK | `google-genai` |
| Authentication | JWT-based authentication |
| Frontend | JavaScript |
| Styling | CSS |
| API Architecture | REST |
| Backend Deployment | Render |
| Frontend Deployment | Netlify |
| Version Control | Git and GitHub |

---

## API Overview

Baitraze exposes backend API functionality for authentication, financial management, project operations, and AI-assisted summaries.

The following endpoint categories describe the application's API organization. Consult the current backend route definitions or OpenAPI documentation for exact paths, HTTP methods, and request schemas.

| API Area | Responsibility |
|---|---|
| Authentication | User registration, login, and authentication |
| Personal Expenses | Create, retrieve, update, and manage personal expense records |
| Projects | Create and manage financial projects and project settings |
| Payments | Record purchases and instalment payment activity |
| Collaboration | Manage supplier and stakeholder participation |
| Reports | Retrieve financial reporting and summaries |
| AI Insights | Generate contextual project and spending summaries |

### API Documentation

When the backend is running with FastAPI's documentation enabled, Swagger UI is typically available at:

```text
https://baitraze.onrender.com/docs
```

ReDoc is typically available at:

```text
https://baitraze.onrender.com/redoc
```

These paths depend on the deployed FastAPI configuration.

---

## AI Request and Response Design

AI requests should be grounded in authorized application context rather than allowing the model to independently invent financial records.

### Conceptual Request

```json
{
  "project_id": "project_identifier",
  "request_type": "project_summary",
  "period": "monthly"
}
```

### Conceptual Response

```json
{
  "summary": "A contextual summary of the selected project's financial activity.",
  "insights": [
    "Observations derived from the supplied financial records."
  ],
  "period": "monthly"
}
```

**Note:** These are illustrative payloads describing the intended API interaction, not verified copies of the deployed endpoint's actual request and response schemas.

---

## Data Integrity and AI Guardrails

Financial applications require reliable records and careful handling of sensitive information.

Baitraze's engineering approach emphasizes:

- Backend-controlled financial calculations.
- Authentication and authorization.
- Project-specific access boundaries.
- Structured financial data retrieval.
- Controlled context passed to external AI services.
- Environment-based API key management.
- Validation of incoming requests.
- Clear separation between recorded transactions and AI-generated observations.

The Gemini integration should not be treated as the authoritative source for balances, totals, or accounting records.

---

## Database and Persistence

Baitraze uses SQLAlchemy to support relational data persistence.

### PostgreSQL

PostgreSQL is used for production persistence, supporting structured financial records and application data.

### SQLite

SQLite provides a lightweight alternative for development or fallback configurations.

The persistence configuration allows the application to operate across different environments without making the language model responsible for financial data storage.

---

## Deployment Architecture

Baitraze is deployed using separate frontend and backend services.

| Component | Platform |
|---|---|
| Frontend | Netlify |
| Backend API | Render |
| Production Persistence | PostgreSQL |
| Development / Fallback Persistence | SQLite |
| AI Inference | Google Gemini API |

The frontend communicates with the FastAPI backend over HTTP.

External AI credentials are configured on the backend and should never be exposed through frontend environment variables or browser code.

---

## Running Locally

### Prerequisites

- Python
- pip
- Git
- PostgreSQL for PostgreSQL-based local development, or SQLite for supported fallback configurations
- Google Gemini API credentials for AI functionality

### Clone the Repository

```bash
git clone https://github.com/realjeffvictor/baitraze.git
```

### Navigate into the Project

```bash
cd baitraze
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

### Activate the Environment

Linux / macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

Use the repository's actual dependency file:

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create and configure the backend environment file according to the application's settings.

Typical configuration categories include:

- Database connection
- JWT authentication secret
- Gemini API key
- Application environment
- CORS configuration

Never commit production secrets or API keys to GitHub.

### Start the Application

Use the actual application entry point and startup command configured in the repository.

---

## Project Structure

The following illustrates a logical organization of the application's components. Refer to the repository for the exact directory and module names.

```text
baitraze/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── services/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── core/
│   ├── requirements.txt
│   └── ...
├── frontend/
│   ├── ...
├── README.md
└── ...
```

---

## Testing and Evaluation

Reliable financial and AI applications require both software testing and output validation.

Recommended evaluation areas include:

### Backend Testing

- Authentication and authorization behavior.
- Expense creation and retrieval.
- Project-level data isolation.
- Currency configuration.
- Financial calculation correctness.
- Invalid request handling.
- Database persistence behavior.

### AI Evaluation

- Summary consistency with source financial records.
- Unsupported statement detection.
- Correct interpretation of supplied spending context.
- Relevance of generated insights.
- Response schema validation.
- Error handling when the AI provider is unavailable.

### Performance Measurement

Useful measurements for future published benchmarks include:

- API response latency.
- Gemini request latency.
- Token consumption per AI request.
- AI request failure rate.
- Summary factual consistency.
- Cost per generated summary.

No performance or model-quality benchmark is claimed here without measured test results.

---

## Project Motivation

Baitraze originated from a practical financial accountability challenge: managing a building project while its owner was away.

Tracking purchases, expenses, instalment payments, and supplier records highlighted the importance of having a centralized, transparent financial management system.

The project grew into a broader platform for personal spending and multi-currency project accountability, with AI integration helping users understand their financial records more effectively.

---

## Project Status

**Deployed Application with Implemented AI Features**

Baitraze includes financial management capabilities and integrated Gemini-powered AI summaries and insights.

The application continues to evolve through improvements to financial workflows, AI reliability, reporting, data integrity, and user experience.

---

## Roadmap

- Expand personal finance capabilities.
- Improve multi-currency financial reporting.
- Strengthen AI output evaluation and validation.
- Improve financial data visualization.
- Expand reconciliation and audit capabilities.
- Add automated backend and AI integration tests.
- Measure AI latency, token usage, and factual consistency.
- Improve production observability and error monitoring.

  Live Deployment: https://baitraze.netlify.app/
  API Documentation: https://baitraze.onrender.com

---

## Author

**Victor Isaac**

- [LinkedIn](https://www.linkedin.com/in/victoronjefuisaac)
- [Email](mailto:vicjeff27@gmail.com)
- [Portfolio](https://realjeffvictor.github.io)
- [GitHub](https://github.com/realjeffvictor)

---

**Baitraze — Every transaction accounted for. Every project financially transparent.**
