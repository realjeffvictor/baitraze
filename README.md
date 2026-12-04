
# Baitraze

**Every transaction accounted for. Every project financially transparent.**

Baitraze is a financial accountability and expense management platform designed to help individuals, project owners, and stakeholders track spending, manage instalment payments, monitor project finances, and maintain transparent financial records.

The platform supports personal financial management and project-based expense tracking, with multi-currency support that allows users to manage projects using their preferred currency.

It combines expense tracking, supplier collaboration, financial reporting, and planned AI-powered insights to make financial management more organized, transparent, and accountable.

---

## Why Baitraze?

Managing money, especially across multiple projects and stakeholders, requires more than recording transactions.

Baitraze addresses the challenges of tracking expenses, monitoring payments, reconciling purchases, and keeping everyone involved informed.

Whether managing a personal budget, supervising a construction project, or coordinating expenses across different stakeholders, Baitraze provides a structured way to maintain financial accountability.

### Multi-Currency Support

Baitraze is designed for users managing finances in different countries and currencies.

When creating a project, users can select their preferred currency from the available options, including:

- Nigerian Naira (NGN — ₦)
- United States Dollar (USD — $)
- British Pound Sterling (GBP — £)
- Euro (EUR — €)
- Japanese Yen (JPY — ¥)
- Chinese Yuan Renminbi (CNY — ¥)

Each project uses its selected currency for recording and presenting its financial information.

This makes Baitraze suitable for projects with different financial requirements rather than limiting the platform to one country's currency.

---

## Core Features

| Feature | Description |
|---|---|
| Personal Expense Tracking | Record and monitor individual spending. |
| Project Financial Management | Track project budgets, purchases, expenses and total spending. |
| Multi-Currency Projects | Select a preferred currency when creating a project. |
| Instalment Payments | Record purchases and monitor payments made in instalments. |
| Supplier Collaboration | Invite suppliers to review and respond to transaction records. |
| Transaction Verification | Allow suppliers to accept or dispute submitted records. |
| Stakeholder Access | Invite project owners, viewers and other participants with appropriate access. |
| Financial Reports | Generate daily, weekly, monthly and overall financial reports. |
| Expense Reconciliation | Review transaction records and resolve discrepancies. |
| Audit History | Maintain a history of financial record activities. |
| AI Financial Assistant | Planned intelligent spending insights, project summaries and financial guidance. |

---

## AI-Powered Financial Intelligence

Baitraze is being developed beyond traditional expense tracking, with an AI layer designed to help users understand their financial activities and make more informed decisions.

### 1. Intelligent Spending Insights

The planned AI assistant will analyze available financial records to help users:

- Understand personal and project spending patterns.
- Identify unusual or unexpected expenses.
- Highlight spending trends.
- Understand where money is being allocated.
- Receive summaries of financial activities.

### 2. AI Project Summaries

For project owners and stakeholders, AI will help transform financial records into understandable summaries, including:

- Total project expenditure.
- Breakdown of spending categories.
- Purchase and payment summaries.
- Outstanding instalment payments.
- Financial activity over selected periods.
- Key observations from project records.

### 3. Financial Education Assistant

The AI assistant is also intended to provide accessible financial education, helping users understand budgeting, expense management, record keeping, reconciliation and responsible financial practices.

### AI Engineering Direction

The planned AI architecture will use:

- LLM integration for financial explanations and summaries.
- Context-aware prompts grounded in authorized transaction records.
- Structured financial data supplied by backend services.
- Controlled access to user and project information.
- Human review of AI-generated insights.
- Output validation to reduce unsupported financial claims.

**Important:** AI-generated insights are intended to support financial understanding, not replace professional financial advice or verified accounting records.

---

## System Architecture

```mermaid
flowchart TB
    U[Users and Stakeholders]

    subgraph FRONTEND["Frontend"]
        UI[JavaScript Interface]
        CSS[CSS Styling]
        DASH[Personal and Project Dashboards]
        REPORT[Financial Reports]
    end

    subgraph BACKEND["Backend - Python / FastAPI"]
        API[REST API]
        AUTH[Authentication and Authorization]
        EXP[Expense and Payment Services]
        PROJECT[Project Management]
        COLLAB[Stakeholder and Supplier Services]
        RECON[Reconciliation and Audit Services]
        REPORTS[Report Generation]
        CURRENCY[Project Currency Management]
    end

    subgraph DATABASE["Database Layer"]
        DB[(SQLite)]
    end

    subgraph AI["AI Intelligence Layer - Planned"]
        CONTEXT[Financial Context Preparation]
        LLM[LLM Integration]
        INSIGHTS[Spending Insights]
        SUMMARY[Project Summaries]
        EDUCATION[Financial Education]
    end

    OUTPUT[Reports and AI Insights]

    U --> UI
    UI --> CSS
    UI --> DASH
    UI --> REPORT

    DASH --> API
    REPORT --> API

    API --> AUTH
    API --> EXP
    API --> PROJECT
    API --> COLLAB
    API --> RECON
    API --> REPORTS
    API --> CURRENCY

    AUTH --> DB
    EXP --> DB
    PROJECT --> DB
    COLLAB --> DB
    RECON --> DB
    REPORTS --> DB
    CURRENCY --> DB

    DB --> CONTEXT
    CONTEXT --> LLM
    LLM --> INSIGHTS
    LLM --> SUMMARY
    LLM --> EDUCATION

    INSIGHTS --> OUTPUT
    SUMMARY --> OUTPUT
    EDUCATION --> OUTPUT
    REPORTS --> OUTPUT
```

The architecture separates user interfaces, backend business logic, database persistence, reporting, currency management and the planned AI services.

---

## Financial Accountability Workflow

```mermaid
flowchart TD
    A[Create Personal or Project Record]
    B[Select Project Currency]
    C[Record Purchase or Expense]
    D[Record Full or Instalment Payment]
    E[Submit Transaction for Review]
    F[Supplier Reviews Transaction]
    G{Supplier Response}
    H[Transaction Accepted]
    I[Transaction Disputed]
    J[Resolve Discrepancy]
    K[Update Financial Records]
    L[Generate Reports]
    M[AI Financial Insights - Planned]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|Accept| H
    G -->|Dispute| I
    I --> J
    J --> K
    H --> K
    K --> L
    K --> M
```

---

## Technology Stack

| Category | Technology |
|---|---|
| Backend | Python |
| API Framework | FastAPI |
| Frontend | JavaScript |
| Styling | CSS |
| Database | SQLite |
| ORM / Data Access | SQLAlchemy |
| Currency Support | Multi-currency project configuration |
| AI Integration Direction | Large Language Models (LLMs), prompt engineering and context-aware financial analysis |
| Reporting | PDF and Word document generation |
| Deployment | Render, Netlify |
| Version Control | Git and GitHub |

---

## Security and Data Integrity

Financial information requires careful handling. Baitraze is designed around accountability, controlled access and reliable record keeping.

Key engineering priorities include:

- Authentication and user-specific access.
- Role-based access for project participants.
- Separation of personal and project financial records.
- Controlled supplier and stakeholder permissions.
- Project-specific currency configuration.
- Transaction acceptance and dispute workflows.
- Audit history for financial activities.
- Secure handling of external API credentials.
- Backend validation of financial operations.

---

## Project Status

**Active Development**

Baitraze is an independently developed financial accountability platform.

The core application focuses on expense tracking, project financial management, multi-currency support, instalment payments, stakeholder collaboration and reporting.

The AI financial assistant is part of the planned expansion of the platform.

---

## Roadmap

- [ ] Expand personal spending management.
- [ ] Improve multi-currency financial management.
- [ ] Improve financial dashboards and reporting.
- [ ] Introduce AI-powered spending analysis.
- [ ] Develop intelligent project financial summaries.
- [ ] Integrate an AI financial education assistant.
- [ ] Introduce context-aware financial recommendations.
- [ ] Expand reconciliation and audit capabilities.
- [ ] Improve financial data visualization.

---

## Why I Started Baitraze

Baitraze was inspired by a practical financial accountability challenge: managing a building project while the project owner was away.

Keeping track of purchases, instalment payments, expenses and supplier records demonstrated the importance of transparent financial information and the difficulty of ensuring every transaction was properly accounted for.

That experience inspired the idea of building a platform that could make financial accountability easier, not just for construction projects, but also for personal spending and projects across different industries and countries.

Baitraze is built around one central idea: financial accountability should not be limited by the size of a project or the currency being used.

---

## Author

**Victor Isaac**

- [LinkedIn](https://www.linkedin.com/in/victoronjefuisaac)
- [Email](mailto:vicjeff27@gmail.com)
- [Portfolio](https://realjeffvictor.github.io)

---

**Baitraze — Every transaction accounted for. Every project financially transparent.**
