# A2A Furniture Demo

An end-to-end AI Engineering portfolio project demonstrating multi-agent orchestration, Agent2Agent (A2A) communication, RAG, and distributed business workflows between two independent companies.

The project simulates a furniture distributor collaborating with an independent furniture supplier to process customer enquiries, clarify product requirements, generate quotations, and place orders.

## Table of Contents

- [1. Project Overview](#1-project-overview)
- [2. Project Goals](#2-project-goals)
- [3. Business Scenario](#3-business-scenario)
- [4. System Architecture](#4-system-architecture)
- [5. Technology Stack](#5-technology-stack)
- [6. Company Responsibilities](#6-company-responsibilities)
- [7. Customer Workflow](#7-customer-workflow)
- [8. Quotation and Pricing](#8-quotation-and-pricing)
- [9. A2A Communication](#9-a2a-communication)
- [10. Agent Architecture](#10-agent-architecture)
- [11. RAG Architecture](#11-rag-architecture)
- [12. Database Design](#12-database-design)
- [13. Reliability and Error Handling](#13-reliability-and-error-handling)
- [14. Email Integration](#14-email-integration)
- [15. Observability](#15-observability)
- [16. Evaluation and Testing](#16-evaluation-and-testing)
- [17. Repository Structure](#17-repository-structure)
- [18. Local Development](#18-local-development)
- [19. CI/CD](#19-cicd)
- [20. Demo Scenarios](#20-demo-scenarios)
- [21. Security](#21-security)
- [22. Out of Scope](#22-out-of-scope)
- [23. Future Improvements](#23-future-improvements)

---

## 1. Project Overview

The project consists of two independent business entities:

| Entity | Description |
|---|---|
| Distributor | Furniture retailer interacting with customers |
| Supplier | Independent furniture manufacturer supplying products to the distributor |

Each company has its own:

- Backend application.
- AI agent.
- PostgreSQL database.
- Docker environment.
- Configuration and dependencies.

The companies communicate exclusively through the A2A protocol.

The Distributor does not have direct access to the Supplier's database or internal services.

## 2. Project Goals

The primary objective is to demonstrate practical AI Engineering skills through a realistic business scenario.

**AI Engineering**
- Multi-agent orchestration using LangGraph.
- Stateful agent workflows.
- Retrieval-Augmented Generation (RAG).
- Hybrid retrieval and reranking.
- LLM tool calling.
- Structured outputs.
- Conversation summarization.
- Agent evaluation and regression testing.

**Distributed Systems**
- A2A communication between independent services.
- Asynchronous task management.
- API-key authentication.
- Idempotent operations.
- Retry mechanisms.
- Independent databases.
- Cross-system consistency and recovery.

**Integrations**
- MCP integration with Gmail.
- OpenAI API integration.
- Cohere Rerank API.
- PostgreSQL with pgvector.

## 3. Business Scenario

A customer wants to purchase furniture from the Distributor's webshop.

The customer selects products, quantities, materials, dimensions and delivery preferences through structured webshop forms.

The Distributor Agent sends the enquiry to the Supplier Agent.

The Supplier evaluates the request against its product catalogue, material specifications, prices and production availability.

If clarification is necessary, the Distributor Agent communicates with the customer through a clarification chat.

Once the Supplier can provide a quotation, the Distributor presents it to the customer.

After customer acceptance, the Distributor Agent requests order placement from the Supplier Agent.

The Supplier creates the order and returns its external order ID.

The Distributor stores the reference and allows the customer to retrieve the latest Supplier order status.

## 4. System Architecture

### High-level architecture

```mermaid
flowchart TB
    Customer([Customer])

    subgraph Distributor["Distributor Company - Docker Environment"]
        Frontend["Webshop Frontend<br/>HTML / JavaScript"]
        API["Distributor Backend<br/>FastAPI"]
        DAgent["Distributor Agent<br/>LangGraph"]
        DDB[("Distributor PostgreSQL<br/>Business Data + pgvector")]
        Gmail["Gmail MCP Integration"]
        RAG["RAG Pipeline<br/>OpenAI Embeddings<br/>Cohere Reranking"]

        Frontend <--> API
        API <--> DDB
        API <--> DAgent
        DAgent <--> RAG
        RAG <--> DDB
        API <--> Gmail
    end

    subgraph Supplier["Supplier Company - Docker Environment"]
        SAPI["Supplier Backend<br/>FastAPI / A2A"]
        SAgent["Supplier Agent"]
        SDB[("Supplier PostgreSQL<br/>Products, Pricing, Orders")]

        SAPI <--> SAgent
        SAgent <--> SDB
    end

    Customer <--> Frontend
    DAgent <-->|"A2A / HTTP / API Key"| SAPI
```

### Company isolation

The two companies are deployed as separate Docker environments.

- Independent PostgreSQL instances.
- Independent database credentials.
- No shared database.
- No direct database access between companies.
- Communication exclusively through A2A.
- Supplier A2A endpoint is internal to the Docker network initially.

A future deployment can expose the Supplier endpoint through HTTPS without changing the business workflow.

## 5. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, JavaScript |
| Backend | Python, FastAPI |
| Agent orchestration | LangGraph |
| LLM provider | OpenAI |
| Agent communication | A2A Python SDK |
| Structured database | PostgreSQL |
| Vector search | pgvector |
| Full-text search | PostgreSQL FTS |
| Embeddings | OpenAI Embeddings |
| Reranking | Cohere Rerank |
| External integration | MCP + Gmail |
| Containerization | Docker, Docker Compose |
| Testing | pytest |
| CI/CD | GitHub Actions |
| Container registry | GitHub Container Registry |

Both companies use independently configurable model settings, initially using the same OpenAI model.

## 6. Company Responsibilities

### Distributor

The Distributor owns the customer-facing business workflow.

Responsibilities:

- Webshop and customer interaction.
- Product selection and enquiry creation.
- Clarification conversations.
- Customer-facing quotations.
- Commission and shipping calculations.
- Customer email communication.
- Order placement requests.
- Local order references and status snapshots.
- RAG-based customer documentation retrieval.

### Supplier

The Supplier owns product availability, pricing and manufacturing.

Responsibilities:

- Product catalogue.
- Product specifications.
- Material information.
- Production availability.
- Supplier price calculations.
- Quotation generation.
- Material availability guarantee (conceptual).
- Order placement.
- Manufacturing status management.

The Supplier does not manage customer communication, shipping or logistics tracking.

## 7. Customer Workflow

### 7.1 Enquiry creation

The customer:

1. Browses the webshop.
2. Selects products.
3. Specifies quantities and product attributes.
4. Selects delivery or pickup.
5. Submits the enquiry.

Product selection is structured. Customers do not initially submit free-text product enquiries.

### 7.2 Supplier evaluation

The Distributor Agent sends the structured enquiry to the Supplier Agent through A2A.

The Supplier evaluates:

- Product availability.
- Requested materials.
- Product specifications.
- Quantities.
- Production availability.

The Supplier can return:

- A complete quotation.
- A partial quotation.
- Clarification requirements.
- A rejection.

### 7.3 Clarification

If the Supplier cannot fulfil the exact request, it can propose alternatives.

Example:

> The requested oak table is currently unavailable. We can provide the same table in walnut. Would you accept this alternative?

The Distributor Agent presents the question in the clarification chat.

The customer can respond naturally.

The Agent interprets the response and updates the structured enquiry state.

If the customer requests a price comparison, the Distributor asks the Supplier for the alternative price and presents the updated quotation.

Clarification rounds are unlimited.

The clarification workflow is restricted to resolving outstanding supplier questions. General customer support and open-ended conversations are out of scope.

### 7.4 Quotation acceptance

The customer can accept a quotation through:

- An acceptance action in the clarification chat.
- A dedicated webshop page reached through the Finalize Order action.

Both use the same backend acceptance mechanism.

### 7.5 Order placement

After customer acceptance:

1. Distributor marks the enquiry as accepted.
2. Distributor Agent requests order placement through A2A.
3. Supplier validates the accepted quotation.
4. Supplier creates the order in its database.
5. Supplier returns its order ID.
6. Distributor stores the Supplier order ID.
7. Webshop displays the placed order.

The Distributor does not mark an order as placed merely because an A2A request was sent. Supplier confirmation is required.

### 7.6 Status synchronization

The customer can click **Update status** in the webshop.

The workflow:

1. Distributor Agent requests the latest Supplier order status.
2. Supplier retrieves the status from its database.
3. Supplier returns the result.
4. Distributor updates its local snapshot.
5. Webshop displays the latest status.

No webhooks or automatic status polling are implemented.

## 8. Quotation and Pricing

### 8.1 Pricing responsibilities

The Supplier calculates the product and production prices.

The Distributor calculates the customer-facing price.

### 8.2 Distributor pricing rules

| Rule | Value |
|---|---:|
| Fixed commission | 10% |
| Commission rounding | Nearest whole euro |
| Standard shipping | €50 |
| Free shipping threshold | Distributor price above €200 |
| Pickup | Free |

The Distributor price is:

`Supplier Price + Distributor Commission`

The final customer price is:

`Distributor Price + Shipping Cost`

The free-shipping threshold uses the Distributor price, before shipping.

### 8.3 Delivery estimation

Two dates are maintained:

| Date | Definition |
|---|---|
| Supplier delivery date | Date when the product is ready |
| Distributor delivery date | Supplier date + shipping duration |

For pickup, the collection date is the Supplier delivery date.

The shipping duration is configurable; the final fixed number of days remains to be determined.

The Supplier is not responsible for transportation or shipping tracking.

### 8.4 Price guarantees

Once the Supplier provides a quotation:

- Product prices are locked.
- Availability is guaranteed conceptually.
- The quotation has no expiration.
- Subsequent Supplier price changes do not affect existing quotations.

Material reservation is a business assumption for the demo, not an implemented inventory reservation mechanism.

### 8.5 Quotation versioning

Every logical quotation can have multiple immutable versions.

Example:

| Version | Product | Price | Status |
|---|---|---:|---|
| V1 | Oak table | €500 | Superseded |
| V2 | Walnut table | €450 | Superseded |
| V3 | Beech table | €420 | Presented |

Only one quotation version can be presented at a time.

When a new version is generated:

- Previous version becomes superseded.
- New version becomes presented.
- Previous versions remain available for history.
- Only the current presented version can be accepted.

The accepted quotation version is referenced by the Supplier order.

## 9. A2A Communication

The Distributor and Supplier communicate through the Agent2Agent protocol using the Python A2A SDK.

### 9.1 Authentication

API-key authentication is used.

- API key transmitted through HTTP headers.
- Supplier validates incoming requests.
- Secrets stored in environment variables.
- Invalid or missing keys are rejected.

### 9.2 Asynchronous tasks

A2A operations use task IDs because business operations may require multiple processing steps.

Typical lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Submitted
    Submitted --> Working
    Working --> InputRequired
    InputRequired --> Working
    Working --> Completed
    Working --> Failed
    Completed --> [*]
    Failed --> [*]
```

The Distributor stores the relevant A2A task references and resumes workflows using their results.

### 9.3 Idempotency

Requests that may create business records use idempotency keys.

Requirements:

- Unique key per business operation.
- Supplier stores processed keys.
- Duplicate requests return the original result.
- Duplicate order creation is prevented.
- Retries use exponential backoff.
- Permanent errors are not automatically retried.

This is especially important when the Supplier creates an order but the Distributor fails to persist the response.

In that situation, retrying must return the original Supplier order ID.

### 9.4 Order status ownership

The Supplier is the source of truth for order status.

Supported Supplier statuses:

| Status | Meaning |
|---|---|
| `OPEN` | Order accepted and registered |
| `IN_PRODUCTION` | Manufacturing started |
| `READY_FOR_PICKUP` | Product ready for collection or carrier pickup |
| `CLOSED` | Supplier order completed |

Placed orders cannot be cancelled.

The Supplier does not track shipping or transportation.

## 10. Agent Architecture

### 10.1 Distributor Agent

Orchestration: LangGraph.

Responsibilities:

- Customer interaction.
- Clarification management.
- Structured requirement interpretation.
- RAG retrieval.
- Supplier communication.
- Quotation workflow.
- Order placement orchestration.

LangGraph provides:

- Stateful workflow execution.
- PostgreSQL checkpoint persistence.
- Workflow recovery after restarts.
- Conversation context management.
- Conversation summarization.

The complete conversation history remains stored in PostgreSQL.

Older messages can be summarized to keep LLM context manageable.

Business-critical information is maintained separately as structured state, including:

- Product requirements.
- Quantities.
- Specifications.
- Quotation versions.
- Supplier task IDs.
- Order IDs.
- Order status.

### 10.2 Supplier Agent

The Supplier Agent follows a hybrid architecture.

The LLM handles:

- Request interpretation.
- Clarification requirements.
- Structured response generation.

Deterministic backend functions handle:

- Product lookups.
- Price calculations.
- Availability checks.
- Production date calculations.
- Quotation creation.
- Order placement.
- Database transactions.

PostgreSQL is the authoritative source of Supplier business information.

No Supplier RAG system is implemented.

### 10.3 Model configuration

Both agents initially use OpenAI models.

Model configurations are independent per company.

The model provider and model selection should be configurable without changing business logic.

## 11. RAG Architecture

RAG is implemented exclusively on the Distributor side.

Its purpose is to retrieve customer-facing company documentation.

Example knowledge sources:

- Shipping policies.
- Return policies.
- Customer FAQs.
- Company information.
- Customer-facing procedures.

### 11.1 Document ingestion

Supported source formats:

- PDF.
- Markdown.

PDF files are converted to Markdown before processing.

Ingestion pipeline:

```mermaid
flowchart TD
    A["PDF / Markdown Documents"] --> B["PDF to Markdown Conversion"]
    B --> C["Content Normalization"]
    C --> D["Structural Chunking"]
    D --> E["Fixed-size Splitting"]
    E --> F["OpenAI Embeddings"]
    F --> G["PostgreSQL + pgvector"]
    E --> H["PostgreSQL Full-text Index"]
```

### 11.2 Chunking

Hybrid chunking strategy:

1. Split documents by headings and sections.
2. Preserve paragraphs where possible.
3. Split oversized sections into fixed-size chunks.
4. Apply configurable overlap.
5. Store document metadata and section information.

### 11.3 Retrieval

Hybrid retrieval:

1. PostgreSQL full-text search.
2. pgvector semantic search.
3. Merge candidate results.
4. Cohere Rerank.
5. Return the most relevant context to the Distributor Agent.

### 11.4 Storage

PostgreSQL + pgvector is used for both structured Distributor data and vector storage.

No separate vector database is required.

### 11.5 Document management

- Initial documents are preloaded.
- Reindexing is triggered manually.
- No document upload interface.
- Original documents remain available in the document directory.

## 12. Database Design

Each company maintains its own PostgreSQL database.

### 12.1 Distributor database

Conceptual entities:

| Entity | Responsibility |
|---|---|
| Customers / Sessions | Anonymous customer identification |
| Enquiries | Customer enquiries and lifecycle |
| Enquiry Items | Selected products and requirements |
| Conversations | Chat history |
| Messages | Individual conversation messages |
| Quotations | Logical quotation |
| Quotation Versions | Immutable quotation snapshots |
| Quotation Items | Version-specific product details |
| Orders | Local order references |
| Agent Checkpoints | LangGraph state persistence |
| RAG Documents | Document metadata |
| RAG Chunks | Text chunks and embeddings |

### 12.2 Supplier database

Conceptual entities:

| Entity | Responsibility |
|---|---|
| Products | Product catalogue |
| Materials | Available materials |
| Product Specifications | Dimensions and attributes |
| Product Pricing | Supplier prices |
| Production Availability | Production availability |
| Quotations | Supplier quotation records |
| Quotation Items | Quoted products |
| Orders | Supplier orders |
| Order Items | Ordered products |
| A2A Idempotency Records | Duplicate request prevention |

### 12.3 Quotation versioning

The logical quotation and its versions are separate records.

Each quotation version contains a snapshot of:

- Supplier price.
- Distributor commission.
- Shipping cost.
- Final customer price.
- Product details.
- Quantities.
- Delivery dates.
- Supplier task reference.
- Status.

Historical versions are immutable.

The accepted quotation version is linked to the resulting Supplier order.

## 13. Reliability and Error Handling

The system demonstrates practical distributed-system reliability without introducing unnecessary infrastructure.

### A2A failures

- Retry transient errors.
- Exponential backoff.
- Maximum retry count.
- Idempotency keys.
- Persistent task references.
- Recovery using LangGraph checkpoints.

### Database failures

- Use database transactions for related operations.
- Preserve Supplier order IDs and idempotency records.
- Avoid duplicate order creation.
- Recover Distributor state after failed persistence.

### Email failures

- Automatically retry transient failures.
- Maximum three attempts.
- Exponential backoff.
- Mark delivery as failed after exhausting retries.

### Service restarts

- PostgreSQL-backed LangGraph checkpoints.
- Restore workflow state.
- Resume pending tasks.
- Reconcile outstanding A2A task references before repeating business operations.

## 14. Email Integration

The Distributor uses Gmail through an MCP integration.

Email responsibilities:

- Customer notifications.
- Quotation communication.
- Clarification notifications.
- Order confirmation.

Email sending is initiated by the Distributor workflow.

Transient delivery failures are retried automatically.

The Supplier does not access Gmail or customer email accounts.

## 15. Observability

The project focuses on useful technical visibility rather than a full monitoring platform.

### Application logging

- Structured application logs.
- Error logs stored in text files.
- Timestamps and severity levels.
- Execution duration.
- Tool-call errors.

### AI execution visibility

The demo UI provides a technical execution log showing:

- Agent execution steps.
- A2A requests and responses.
- A2A task IDs.
- Tool calls and results.
- Workflow state transitions.
- Token consumption.
- Estimated API cost.
- Execution duration.

No internal chain-of-thought or hidden model reasoning is exposed.

No observability dashboard or distributed tracing infrastructure is required.

## 16. Evaluation and Testing

### 16.1 Agent evaluation

A fixed test dataset validates expected agent behaviour.

Example scenarios:

- Valid product request.
- Missing product information.
- Unsupported material.
- Partial availability.
- Full availability.
- Unknown product.
- Invalid customer input.
- Supplier service unavailable.
- Clarification acceptance.
- Clarification rejection.

Tests use predefined expected outcomes and automated assertions.

No LLM-as-judge is required initially.

### 16.2 RAG evaluation

Both manual and automated evaluation are used.

Metrics:

- Precision@K.
- Recall@K.
- Mean Reciprocal Rank (MRR).

Evaluation compares retrieval results against predefined relevant documents and chunks.

### 16.3 Automated tests

| Test type | Scope |
|---|---|
| Unit tests | Business rules, pricing, commission, shipping |
| Integration tests | PostgreSQL, A2A, Gmail and RAG |
| End-to-end tests | Complete customer-to-supplier workflows |

A small collection of approximately 5–10 end-to-end scenarios is sufficient.

## 17. Repository Structure

Proposed repository structure:

```text
a2a-demo/
│
├── distributor/
│   ├── frontend/
│   │   ├── index.html
│   │   ├── js/
│   │   └── css/
│   │
│   ├── backend/
│   │   ├── api/
│   │   ├── agent/
│   │   ├── workflows/
│   │   ├── mcp/
│   │   └── services/
│   │
│   ├── db/
│   │   ├── migrations/
│   │   └── seed/
│   │
│   ├── rag/
│   │   ├── ingestion/
│   │   ├── retrieval/
│   │   ├── documents/
│   │   └── evaluation/
│   │
│   ├── tests/
│   ├── Dockerfile
│   └── docker-compose.yml
│
├── supplier/
│   ├── backend/
│   │   ├── api/
│   │   ├── agent/
│   │   └── services/
│   │
│   ├── db/
│   │   ├── migrations/
│   │   └── seed/
│   │
│   ├── tests/
│   ├── Dockerfile
│   └── docker-compose.yml
│
├── tests/
│   └── e2e/
│
├── docs/
│   ├── architecture.md
│   ├── a2a-contracts.md
│   ├── workflows.md
│   └── database-design.md
│
├── scripts/
│   ├── reset-demo.sh
│   └── reindex-rag.sh
│
├── .github/
│   └── workflows/
│
├── docker-compose.yml
├── .env.example
├── .gitignore
├── LICENSE
└── README.md
```

The structure is illustrative and can be adjusted during implementation.

## 18. Local Development

### Prerequisites

- Docker.
- Docker Compose.
- OpenAI API key.
- Cohere API key.
- Gmail MCP integration credentials.

### Configuration

Copy `.env.example` and configure the required environment variables.

Each company has independent configuration and credentials.

### Starting the project

The root Docker Compose configuration starts both company environments.

```bash
docker compose up --build
```

Individual company environments can also be started independently using their respective Compose files.

### Resetting demo data

A manual reset command restores predefined seed data and clears demo transactions.

The reset operation affects both companies' databases.

### RAG reindexing

A separate command triggers document ingestion and reindexing.

## 19. CI/CD

GitHub Actions handles automated testing and Docker image building.

Pipeline:

```mermaid
flowchart TD
    A["Push / Pull Request"] --> B["Run Unit Tests"]
    B --> C["Run Integration Tests"]
    C --> D["Build Distributor Image"]
    D --> E["Build Supplier Image"]
    E --> F["Publish Images to GHCR"]
```

Container images are published to GitHub Container Registry.

Images are versioned using Git tags and commit identifiers.

Automatic deployment is not part of the initial scope.

## 20. Demo Scenarios

The project supports both free exploration and predefined demonstration scenarios.

| Scenario | Expected behaviour |
|---|---|
| Full order | All requested products are available |
| Partial order | Some products are unavailable |
| Clarification | Supplier proposes an alternative |
| Alternative pricing | Customer requests a cheaper alternative |
| Rejection | Customer rejects all proposed alternatives |
| Successful order | Customer accepts quotation and Supplier creates an order |
| Status update | Distributor retrieves the latest Supplier status |
| Recovery | Failed A2A request is safely retried without duplicate orders |

The demo should make the interaction between the two independent companies visible.

## 21. Security

Initial security requirements:

- API-key authentication for A2A.
- Secrets stored in environment variables.
- Separate database credentials.
- Internal Docker networking.
- No direct cross-company database access.
- Unguessable customer session/access tokens.
- Server-side quotation acceptance validation.
- Idempotent order placement.
- No exposure of API keys in frontend code.
- No exposure of internal agent reasoning.

The project is a portfolio demonstration, not a production-ready commercial webshop.

## 22. Out of Scope

The following features are intentionally excluded to keep the project focused.

| Feature | Reason |
|---|---|
| Real inventory reservation | Availability is assumed when Supplier generates a quotation |
| Supplier admin interface | Seed data is sufficient |
| Supplier RAG | Structured database is more appropriate |
| Customer registration | Anonymous sessions are sufficient |
| Shipping company integration | Logistics is a separate business responsibility |
| Shipping tracking | Supplier does not manage transportation |
| Webhooks | Manual status synchronization is sufficient |
| Automatic enquiry expiration | Enquiries remain open indefinitely |
| Scheduled follow-up emails | Not relevant to the core demonstration |
| Automatic status polling | User-triggered status refresh is sufficient |
| RAG document upload UI | Preloaded documents and manual reindexing are sufficient |
| Monitoring dashboard | Application logs and execution visibility are sufficient |
| Automatic production deployment | CI builds and tests are sufficient |

## 23. Future Improvements

Potential extensions after the initial demonstration:

- Integration with an external logistics provider.
- Public deployment of the Supplier A2A endpoint.
- OAuth2 or JWT authentication.
- Real inventory reservation.
- Additional LLM providers.
- More advanced RAG evaluation.
- Automated deployment pipeline.
- Customer accounts and order history.
- Supplier administration interface.

These are future possibilities, not requirements for the initial project.
