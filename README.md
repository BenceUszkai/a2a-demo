# A2A Demo Project

The goal of this project is to demonstrate my AI engineering skills.

The project contains **2 independent entities**:
- **Distributor:** A furniture distributor company (`distributor`).
- **Supplier:** An independent furniture supplier (`supplier`).

## Entities & Components

| Entity | Components |
| :--- | :--- |
| **Distributor** | Webshop (Frontend + Backend), DB, RAG DB, AI Agent |
| **Supplier** | AI Agent, DB, RAG DB *(planned later: Admin UI)* |

Both entities include:
- Logging
- Evaluations (eval)
- RAG
- Documentation about policies and workflows

---

## System Architecture

```mermaid
flowchart LR
    Customer([Customer]) -->|Browse & Submit| Webshop[Distributor Webshop<br/>Frontend + Backend]

    subgraph Distributor ["Distributor Entity"]
        Webshop <--> DDB[(Distributor DB)]
        Webshop <--> DAgent[Distributor AI Agent]
        DAgent <--> DRAG[(Distributor RAG DB)]
        DLog[Logging / Eval / Docs] -.-> DAgent
    end

    subgraph Supplier ["Supplier Entity"]
        SAgent[Supplier AI Agent] <--> SDB[(Supplier DB)]
        SAgent <--> SRAG[(Supplier RAG DB)]
        SLog[Logging / Eval / Docs] -.-> SAgent
        AdminUI[Admin UI<br/>Planned] -.-> SDB
    end

    DAgent <==>|A2A Communication| SAgent
```

---

## Workflow

1. The user explores the website, selects items with checkboxes, chooses quantities from a dropdown (`1–10`), selects wood/material (oak, walnut, etc.) from a dropdown, and selects a color.
2. The user clicks **"Finalize Enquiry"**.
3. The user enters personal details, shipping address, and delivery method (`pickup` / `deliver`).
4. The user clicks **Submit**.
5. The enquiry is saved in the `SUBMITTED` state in the **Distributor DB**.
6. The submitted enquiry invokes the **Distributor Agent** to clarify the details with the **Supplier Agent**.

---

## Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant Web as Distributor Webshop
    participant DAgent as Distributor Agent
    participant SAgent as Supplier Agent

    User->>Web: Submit enquiry (items, qty, material, color, delivery)
    Web->>DAgent: Save as SUBMITTED & invoke agent
    DAgent->>SAgent: Send enquiry for evaluation

    loop Clarification needed (max 5 loops)
        SAgent-->>DAgent: Return open questions (e.g., policy conflict)
        DAgent-->>User: Email with questions & clarification link
        User->>Web: Open subpage & answer via chatbot (or cancel)
        Web->>DAgent: Forward customer answers
        DAgent->>SAgent: Send updated answers
    end

    alt Confirmed (Happy Path)
        SAgent-->>DAgent: Confirm deliverability & exact creation date
        DAgent-->>User: Send email to finalize order
        User->>Web: Confirm & finalize order
        Web->>DAgent: Save order in Distributor DB
        DAgent->>SAgent: Submit order to Supplier Agent
        SAgent-->>DAgent: Save in Supplier DB & return External Order ID
        DAgent->>Web: Save External Order ID for package tracking
    else Max Loops Reached (5)
        SAgent-->>DAgent: Reject order
    end
```

### Happy Path
- The Supplier Agent confirms everything is deliverable and gives an exact date to create the product(s).
- Once confirmation arrives from the supplier, the Distributor Agent sends an email to the user to finalize the order.
- Upon confirmation, the enquiry is finalized and the order is created and saved to the **Distributor DB**.
- The Distributor Agent submits the order to the Supplier Agent.
- The Supplier Agent saves it to the **Supplier DB**.
- The Supplier Agent notifies the Distributor Agent about the successful order placement and returns the **Order ID**.
- The Distributor Agent saves the external Order ID to track the package state.
- The package state can be updated via a button on the website.

### Path Where Clarification Is Necessary
- The Supplier Agent evaluates the order and, in case of open questions, replies to the Distributor Agent to clarify them with the customer.
- The Distributor Agent sends an email with the questions to the customer and provides a link to clarify them.
- The link leads to a website subpage where a chatbot clarifies the questions with the customer.
- After clarification, the Distributor Agent sends the answers to the Supplier Agent.
- **Max loop number is 5:**
  - If there are no open questions: continues with the **Happy Path**.
  - If the max loop number is reached: the order is **rejected**.
- The user also has the option here to **cancel** the enquiry.

---

## Enquiry & Order State Machine

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED: User submits enquiry
    SUBMITTED --> EVALUATING: Invokes Distributor & Supplier Agents

    EVALUATING --> CONFIRMED: Everything deliverable (date given)
    EVALUATING --> NEEDS_CLARIFICATION: Open questions (loop < 5)
    EVALUATING --> REJECTED: Max loop limit reached (loop == 5)

    NEEDS_CLARIFICATION --> EVALUATING: User answers via chatbot
    NEEDS_CLARIFICATION --> CANCELLED: User cancels enquiry

    CONFIRMED --> ORDER_PLACED: User finalizes & ID returned
    ORDER_PLACED --> TRACKING: Package state updated via UI
    TRACKING --> [*]
    REJECTED --> [*]
    CANCELLED --> [*]
```

---

## Supplier Docs (Policy Examples)
- Oversized items can't be shipped; **pickup is required**.
