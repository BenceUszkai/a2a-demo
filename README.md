# A2A Demo Project

The goal of this project is to demonstrate my AI engineering skills.

The project contains **2 independent entities**:
- **Distributor:** A furniture distributor company (`distributor`).
- **Supplier:** An independent furniture supplier (`supplier`).

---

## Live Demo

- **Webshop (Distributor):** `[Live URL — coming soon]`
- **Demo Mode (For Recruiters & Reviewers):** To let you test the full A2A clarification loop immediately without cloning the repo or setting up `.env` API keys, the hosted version will run in **Demo Mode** (using a simulated email inbox / sandboxed credentials so you can preview sent emails directly in the UI).
- **Demo Video / GIF:** `[Link — recommended fallback]`

---

## Tech Stack

- **Distributor Webshop:** Plain HTML, JavaScript *(backup plan: Angular)*
- **Backend:** FastAPI
- **Databases:** PostgreSQL (separate instances/DBs for Distributor and Supplier)
- **Email Integration:** MCP + Gmail *(owned by the Distributor Webshop backend; simulated preview in Demo Mode)*
- **Distributor Agent:** **LangGraph** (stateful workflow, PostgreSQL checkpointer, human-in-the-loop pause/resume, and `max_loop = 5` enforcement)
- **Supplier Agent:** **PydanticAI** (type-safe policy evaluation via RAG with strict structured outputs)
- **Agent-to-Agent Protocol:** **A2A Python SDK (`a2a-sdk`)** connecting the two independent FastAPI services

---

## Repository Structure

> **Design note:** There is intentionally **no `shared/` folder**—both entities remain completely isolated to mimic two independent companies communicating strictly over the A2A protocol.

```text
a2a-furniture-demo/
├── distributor/
│   ├── webshop/
│   │   ├── frontend/        # Plain HTML, JS (backup: Angular)
│   │   └── backend/         # FastAPI API
│   │       └── mcp/         # MCP + Gmail server/client & Demo Mode previewer
│   ├── agent/               # LangGraph agent (stateful, max 5 loops; A2A only)
│   ├── db/                  # PostgreSQL schema & migrations (catalog, enquiries, orders)
│   ├── rag/                 # Vector DB / RAG pipeline (policies & workflows)
│   ├── docs/                # Distributor policy & workflow docs
│   ├── eval/                # Logging & evaluation scripts
│   ├── tests/               # Unit & integration tests
│   ├── pyproject.toml       # Independent dependencies
│   └── Dockerfile
├── supplier/
│   ├── agent/               # PydanticAI agent & A2A server
│   ├── db/                  # PostgreSQL schema & migrations (specs, lead times, orders)
│   ├── rag/                 # Vector DB / RAG pipeline (policy rules & exceptions)
│   ├── docs/                # Supplier policy docs (e.g., oversized items)
│   ├── eval/                # Logging & evaluation scripts
│   ├── tests/               # Unit & integration tests
│   ├── pyproject.toml       # Independent dependencies
│   └── Dockerfile
├── hosting/                 # Deployment configs (Render/Fly/etc.)
├── .env.example
├── .gitignore
├── docker-compose.yml
├── LICENSE
└── README.md
```

---

## Entities & Components

| Entity | Components |
| :--- | :--- |
| **Distributor** | Webshop (Frontend + Backend with MCP + Gmail), PostgreSQL DB, RAG DB, **LangGraph** AI Agent |
| **Supplier** | **PydanticAI** AI Agent, PostgreSQL DB, RAG DB *(planned later: Admin UI)* |

Both entities include:
- Logging
- Evaluations (eval)
- RAG
- Documentation about policies and workflows

### Data Separation: PostgreSQL vs. RAG
- **PostgreSQL (Structured Data):** Fixed product attributes such as materials, colors, sizes/dimensions, and lead times are stored as relational records for deterministic lookups and filtering.
- **RAG (Unstructured Policy Docs):** Business rules, shipping constraints, and exceptions (e.g., oversized-item pickup requirements) are stored in policy documents and retrieved by the agents during evaluation.

---

## System Architecture

```mermaid
flowchart LR
    Customer([Customer]) -->|Browse & Submit| Webshop[Distributor Webshop<br/>HTML/JS + FastAPI]

    subgraph Distributor ["Distributor Entity"]
        Webshop <--> DDB[(Distributor PostgreSQL<br/>Specs, Enquiries, Orders)]
        Webshop <--> Mail[MCP + Gmail]
        Webshop <--> DAgent[Distributor AI Agent<br/>LangGraph]
        DAgent <--> DRAG[(Distributor RAG DB<br/>Policies)]
        DLog[Logging / Eval / Docs] -.-> DAgent
    end

    subgraph Supplier ["Supplier Entity"]
        SAgent[Supplier AI Agent<br/>PydanticAI] <--> SDB[(Supplier PostgreSQL<br/>Specs, Lead Times, Orders)]
        SAgent <--> SRAG[(Supplier RAG DB<br/>Policies)]
        SLog[Logging / Eval / Docs] -.-> SAgent
        AdminUI[Admin UI<br/>Planned] -.-> SDB
    end

    DAgent <==>|A2A Python SDK| SAgent
```

---

## Workflow

1. The user explores the website, selects items with checkboxes, chooses quantities from a dropdown (`1–10`), selects wood/material (oak, walnut, etc.) from a dropdown, and selects a color.
2. The user clicks **"Finalize Enquiry"**.
3. The user enters personal details, shipping address, and delivery method (`pickup` / `deliver`).
4. The user clicks **Submit**.
5. The enquiry is saved in the `SUBMITTED` state in the **Distributor DB**.
6. The submitted enquiry invokes the **Distributor Agent (LangGraph)** to clarify the details with the **Supplier Agent (PydanticAI)** via the **A2A Python SDK**.

---

## Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Web as Distributor Webshop
    participant DAgent as Distributor Agent (LangGraph)
    participant SAgent as Supplier Agent (PydanticAI)

    User->>Web: Submit enquiry (items, qty, material, color, delivery)
    Web->>DAgent: Save as SUBMITTED & invoke agent
    DAgent->>SAgent: Send enquiry via A2A SDK

    loop Clarification needed (max 5 loops)
        SAgent-->>DAgent: Return structured open questions (A2A SDK)
        DAgent-->>Web: Request customer clarification
        Web-->>User: Email with questions & clarification link (MCP + Gmail)
        User->>Web: Open subpage & answer via chatbot (or cancel)
        Web->>DAgent: Resume LangGraph workflow with answers
        DAgent->>SAgent: Send updated answers via A2A SDK
    end

    alt Confirmed (Happy Path)
        SAgent-->>DAgent: Confirm deliverability & exact creation date
        DAgent-->>Web: Notify confirmation
        Web-->>User: Send email to finalize order (MCP + Gmail)
        User->>Web: Click Confirm (calls API)
        Web->>DAgent: Set enquiry ORDER_PLACED & create order record
        DAgent->>SAgent: Submit order via A2A SDK
        SAgent-->>DAgent: Save in Supplier DB & return External Order ID
        DAgent->>Web: Save External Order ID for package tracking
    else Max Loops Reached (5)
        SAgent-->>DAgent: Reject order
    end
```

### Happy Path
- The Supplier Agent checks structured specs in **PostgreSQL** and policy rules in **RAG**, then confirms everything is deliverable and gives an exact date to create the product(s).
- Once confirmation arrives from the supplier, the Distributor Agent notifies the Distributor Webshop, which sends an email to the user (via MCP + Gmail) to finalize the order.
- The user clicks **Confirm**, which calls the backend API to set the enquiry to confirmed / `ORDER_PLACED`, run the agent order-placement logic, and create an order record in the **Distributor DB**.
- The Distributor Agent submits the order to the Supplier Agent over **A2A**.
- The Supplier Agent saves it to the **Supplier DB**.
- The Supplier Agent notifies the Distributor Agent about the successful order placement and returns the **External Order ID**.
- The Distributor Agent saves the External Order ID to track the package state.

### Package Tracking Update Flow
- Users can trigger a status refresh from the webshop UI:
  `Button click` → `Backend API call` → `Distributor Agent call` → `Agent response updates DB` → `UI updates state`.

### Human-in-the-Loop (HITL) Rules
- **No Expiry / Deadline:** Customers can confirm, clarify, or reject enquiries without a timeout.
- **Clarification Link Security (Demo):** Links are intentionally unsecured in this demo for frictionless testing. In a production application, access would be restricted to an authenticated user.
- **Order Finalization Action:** Clicking the confirmation button/link calls the API to mark the enquiry as confirmed / `ORDER_PLACED`, executes the agent placement logic, and persists the new order record in the DB.

### Path Where Clarification Is Necessary
- The Supplier Agent evaluates the order against structured specs (**PostgreSQL**) and **RAG** policies and, in case of open questions, replies to the Distributor Agent with structured questions to clarify with the customer.
- The Distributor Agent pauses its **LangGraph** state and notifies the Distributor Webshop, which sends an email (via MCP + Gmail) with the questions to the customer and provides a link to clarify them.
- The link leads to a website subpage where a chatbot clarifies the questions with the customer.
- After clarification, the Distributor Agent resumes its workflow and sends the answers to the Supplier Agent via **A2A**.
- **Max loop number is 5:**
  - If there are no open questions: continues with the **Happy Path**.
  - If the max loop number is reached: the order is **rejected**.
- The user also has the option here to **cancel** the enquiry.

---

## Enquiry & Order State Machine

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED: User submits enquiry
    SUBMITTED --> EVALUATING: Invokes LangGraph & PydanticAI Agents

    EVALUATING --> CONFIRMED: Everything deliverable (date given)
    EVALUATING --> NEEDS_CLARIFICATION: Open questions (loop < 5)
    EVALUATING --> REJECTED: Max loop limit reached (loop == 5)

    NEEDS_CLARIFICATION --> EVALUATING: User answers via chatbot
    NEEDS_CLARIFICATION --> CANCELLED: User cancels enquiry

    CONFIRMED --> ORDER_PLACED: User confirms via API & ID returned
    ORDER_PLACED --> TRACKING: Package state updated via UI
    TRACKING --> [*]
    REJECTED --> [*]
    CANCELLED --> [*]
```

---

## Supplier Docs (Policy Examples)
- Oversized items can't be shipped; **pickup is required**.
