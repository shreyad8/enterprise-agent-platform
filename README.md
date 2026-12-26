# Enterprise AI Agent Platform

A modular, MCP-based platform designed to enable AI agents to discover and execute enterprise workflows across structured business data, calendars, and internal knowledge bases.

The project focuses on building reliable, extensible AI infrastructure through standardized tool interfaces, input validation, recoverable error handling, semantic retrieval, and automated testing.

**Current Status:** Phase 2 complete — multi-server MCP infrastructure implemented and tested. LLM-driven agent orchestration is under development.

---

## Project Motivation

Enterprise workflows often require employees to navigate multiple applications, manually retrieve information, and combine results across different data sources.

This project explores how AI agents can streamline these workflows through a unified tool infrastructure that enables them to:

- Discover available tools dynamically.
- Select appropriate tools based on natural-language requests.
- Retrieve and analyze structured and unstructured enterprise data.
- Execute multi-step workflows across different applications.
- Handle invalid inputs and execution failures reliably.
- Provide measurable and transparent execution outcomes.

The platform uses the Model Context Protocol (MCP) to standardize communication between AI applications and external tools, allowing new capabilities to be introduced without redesigning the entire system.

---

## Current Implementation

The platform currently contains three independently implemented MCP servers exposing a total of 16 tools.

| MCP Server | Description | Available Tools |
|---|---|---:|
| Enterprise Analytics | Structured data analysis and revenue aggregation | 9 |
| Enterprise Calendar | Calendar retrieval, conflict detection, and availability analysis | 4 |
| Enterprise Knowledge | Semantic document search and retrieval | 3 |
| **Total** | | **16** |

Each server exposes structured tool definitions, supports independent execution through MCP clients, and includes automated tests.

The current implementation uses synthetic enterprise data to support reproducible development and testing without relying on confidential business information or external service credentials.

---

## System Architecture

### Current Architecture

```mermaid
flowchart TD
    A[MCP Client] --> B[Analytics MCP Server]
    A --> C[Calendar MCP Server]
    A --> D[Knowledge MCP Server]

    B --> E[Sales CSV Dataset]
    C --> F[Calendar JSON Dataset]
    D --> G[Company Documents]

    G --> H[Text Chunking]
    H --> I[Sentence Transformer Embeddings]
    I --> J[FAISS Vector Index]
```

The three MCP servers operate independently. Clients discover available tools, retrieve tool definitions, and execute functions through standardized MCP interfaces.

### Planned Architecture

```mermaid
flowchart TD
    A[React and TypeScript Frontend] --> B[FastAPI Backend]

    B --> C[Agent Orchestration Layer]
    C --> D[LLM]
    C --> E[MCP Client]

    E --> F[Analytics MCP Server]
    E --> G[Calendar MCP Server]
    E --> H[Knowledge MCP Server]

    F --> I[Structured Business Data]
    G --> J[Calendar Data and APIs]
    H --> K[Enterprise Documents]

    C --> L[Evaluation and Monitoring]
    C --> M[Validation and Approval Controls]
    B --> N[Persistent Database]
```

The planned orchestration layer will enable an LLM to discover tools dynamically, select appropriate functionality, execute multi-step workflows, and generate responses from tool outputs.

---

## Features

### 1. Enterprise Analytics MCP Server

Provides structured analytical operations over a synthetic business sales dataset using pandas.

Available tools:

| Tool | Functionality |
|---|---|
| `calculate_total_revenue` | Calculate total revenue across sales records |
| `calculate_average_revenue` | Calculate average revenue per sales record |
| `revenue_by_department` | Aggregate revenue by department |
| `revenue_for_department` | Calculate revenue for a specified department |
| `filter_sales_by_date` | Retrieve sales records within a specified date range |
| `revenue_by_product` | Aggregate revenue by product |
| `top_selling_products` | Rank products by total revenue |
| `compare_monthly_revenue` | Compare revenue and percentage changes between months |
| `summarize_sales` | Generate descriptive revenue statistics |

Implementation highlights:

- Structured analytical operations using pandas.
- Typed tool definitions and parameter constraints.
- Date-range and input validation.
- Centralized data-loading logic.
- Handling of missing datasets and unavailable monthly records.
- Recoverable MCP tool errors.
- Automated unit and integration tests.

### 2. Enterprise Calendar MCP Server

Provides scheduling and availability analysis using simulated calendar events.

Available tools:

| Tool | Functionality |
|---|---|
| `list_events` | Retrieve calendar events within a specified date range |
| `search_events` | Search events by title or department |
| `check_availability` | Determine whether a requested time interval conflicts with existing events |
| `find_free_slots` | Identify available time windows that accommodate a requested meeting duration |

Implementation highlights:

- Calendar event retrieval and keyword search.
- Interval-based scheduling conflict detection.
- Free-slot identification within configured working hours.
- Handling of overlapping calendar events.
- Date and time validation.
- Read-only scheduling operations.
- Recoverable error handling for unavailable calendar data.

The current implementation assumes a single local timezone and working hours of 9:00 AM to 5:00 PM. Integration with external calendar APIs and explicit timezone handling are planned extensions.

### 3. Enterprise Knowledge MCP Server

Provides retrieval capabilities over synthetic company documents using sentence-transformer embeddings and FAISS vector search.

Available tools:

| Tool | Functionality |
|---|---|
| `search_company_documents` | Perform semantic search across internal company documents |
| `search_company_policies` | Retrieve relevant passages from policy documents |
| `retrieve_document` | Retrieve the full contents of an approved document |

The current knowledge base includes:

- Employee expense reimbursement policy.
- Employee leave policy.
- Employee onboarding guide.

Retrieval pipeline:

```mermaid
flowchart LR
    A[Company Documents] --> B[Text Chunking]
    B --> C[Document Embeddings]
    C --> D[FAISS Index]

    E[Search Query] --> F[Query Embedding]
    F --> D

    D --> G[Similarity Ranking]
    G --> H[Retrieved Passages and Source Metadata]
```

Implementation highlights:

- Character-based text chunking with overlapping passages.
- Local embedding generation using `all-MiniLM-L6-v2`.
- FAISS-based vector similarity search.
- L2 normalization for cosine similarity retrieval.
- Source document metadata and similarity scores.
- Policy-specific document filtering.
- Embedding model caching.
- Document access restricted to approved files.
- Isolated retrieval tests using deterministic mock embeddings.

The knowledge server currently implements the retrieval component of a retrieval-augmented generation (RAG) pipeline. LLM-based answer generation is planned for the agent orchestration phase.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Agent Infrastructure | Model Context Protocol (MCP) |
| Data Analysis | pandas, NumPy |
| Input Validation | Pydantic |
| Embeddings | Sentence Transformers |
| Vector Search | FAISS |
| Data Storage | CSV, JSON, text documents |
| Testing | pytest, pytest-cov |
| Version Control | Git, GitHub |

Planned technologies and components:

- FastAPI for application backend development.
- React and TypeScript for the frontend.
- LLM APIs for agent reasoning and tool selection.
- SQLite and PostgreSQL for persistent application data.
- Docker for containerization.
- GitHub Actions for automated testing and CI/CD.
- Cloud deployment.

---

## Repository Structure

```text
enterprise-agent-platform/
├── agent/
│   └── orchestrator.py
│
├── backend/
│   └── main.py
│
├── mcp_servers/
│   ├── __init__.py
│   ├── analytics_server.py
│   ├── calendar_server.py
│   └── knowledge_server.py
│
├── data/
│   ├── sales.csv
│   ├── calendar.json
│   └── documents/
│       ├── expense_policy.txt
│       ├── leave_policy.txt
│       └── onboarding_guide.txt
│
├── evaluations/
│
├── tests/
│   ├── test_analytics_server.py
│   ├── test_calendar_server.py
│   └── test_knowledge_server.py
│
├── test_client.py
├── test_all_servers.py
├── .gitignore
├── requirements.txt
└── README.md
```

The agent, backend, and evaluation directories are reserved for subsequent development phases.

---

## Installation and Setup

### Prerequisites

- Python 3.11 or newer.
- Git.
- Internet access for the initial sentence-transformer model download.

The current implementation has been developed and tested on macOS using Python 3.12.4.

### 1. Clone the repository

```bash
git clone https://github.com/shreyad8/enterprise-agent-platform.git
cd enterprise-agent-platform
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

The current implementation does not require an LLM API key or external enterprise service credentials.

On the first knowledge-server search, the sentence-transformer model may need to download its model files. Subsequent executions can use the locally cached model.

---

## Usage

### Discover and Test All MCP Servers

Run the multi-server test client from the repository root:

```bash
python test_all_servers.py
```

The client:

1. Launches each MCP server independently.
2. Discovers the server's available tools.
3. Retrieves tool names and descriptions.
4. Executes a representative tool call.
5. Displays the returned results or execution errors.

### Example Analytics Request

Tool:

```text
calculate_total_revenue
```

Expected result using the sample dataset:

```text
7200.0
```

### Example Calendar Request

Tool:

```text
find_free_slots
```

Arguments:

```json
{
    "date": "2026-01-12",
    "duration_minutes": 30
}
```

Expected result using the sample calendar:

```json
[
    {
        "start": "2026-01-12T09:00:00",
        "end": "2026-01-12T10:00:00"
    },
    {
        "start": "2026-01-12T11:00:00",
        "end": "2026-01-12T13:00:00"
    },
    {
        "start": "2026-01-12T14:00:00",
        "end": "2026-01-12T17:00:00"
    }
]
```

### Example Knowledge Request

Tool:

```text
search_company_documents
```

Arguments:

```json
{
    "query": "How do I request reimbursement?",
    "top_k": 1
}
```

The tool retrieves a semantically relevant passage and returns its source filename, chunk identifier, text, and similarity score. For this example, the relevant source is the expense reimbursement policy.

These demonstrations execute tools directly through an MCP client. Natural-language tool selection and autonomous multi-step execution will be introduced in Phase 3.

---

## Testing and Validation

The project includes automated unit and integration tests to verify calculation accuracy, scheduling logic, retrieval functionality, input validation, and error recovery.

### Run the Complete Test Suite

```bash
python -m pytest tests/ -v
```

### Run Individual Test Suites

Analytics:

```bash
python -m pytest tests/test_analytics_server.py -v
```

Calendar:

```bash
python -m pytest tests/test_calendar_server.py -v
```

Knowledge:

```bash
python -m pytest tests/test_knowledge_server.py -v
```

### Generate a Coverage Report

```bash
python -m pytest tests/ \
    --cov=mcp_servers \
    --cov-report=term-missing
```

### Test Coverage

At the completion of Phase 2, the project achieved **88% overall statement coverage** across its MCP server implementations.

| Component | Statements | Uncovered Statements | Coverage |
|---|---:|---:|---:|
| Analytics MCP Server | 84 | 7 | 92% |
| Calendar MCP Server | 88 | 11 | 88% |
| Knowledge MCP Server | 91 | 14 | 85% |
| **Total** | **263** | **32** | **88%** |

The test suite includes 27 test cases covering:

- Analytical calculation accuracy.
- Revenue aggregation and filtering.
- Date and time validation.
- Valid and invalid MCP tool arguments.
- Scheduling conflict detection.
- Calendar availability calculations.
- Document loading and retrieval.
- Text chunking.
- Vector search functionality.
- Policy-specific document filtering.
- Missing-data error handling.
- Recovery following failed tool calls.

### Testing Approach

The project uses isolated pytest fixtures and temporary datasets to ensure reproducible tests without modifying the application's source data.

Unit tests verify individual functions, while MCP integration tests verify tool execution and error handling through the client-server interface.

The knowledge retrieval tests use mocked embeddings to validate vector search behavior independently of the sentence-transformer model. Real embedding retrieval is exercised separately through the multi-server test client.

Statement coverage measures which code is executed during testing. It does not independently establish model accuracy, retrieval quality, or production readiness.

---

## Engineering Design Decisions

### Modular Tool Infrastructure

Each enterprise domain is implemented as an independent MCP server. This separates domain-specific functionality from the future agent orchestration layer.

New tools and servers can be introduced without requiring a complete redesign of the application.

### Structured Tool Interfaces

Tools use descriptive names, documented functionality, typed parameters, and input constraints to support predictable execution.

These interfaces will also serve as the basis for future experiments examining how tool names, descriptions, and schemas influence LLM tool selection.

### Deterministic Execution

Analytical calculations and scheduling decisions are performed by explicit Python functions rather than generated directly by an LLM.

This design separates probabilistic model reasoning from deterministic task execution.

### Recoverable Error Handling

Expected failures, such as missing data, invalid time intervals, and unavailable documents, are communicated through structured MCP tool errors.

The goal is to allow an agent to recognize execution failures and respond appropriately rather than terminating the entire workflow.

### Test Isolation

Automated tests use independent fixtures, temporary files, and mocked dependencies when appropriate.

This improves reproducibility and reduces dependency on external services during development.

### Local Development and Synthetic Data

The initial implementation uses synthetic business data and locally generated embeddings to minimize external dependencies and enable reproducible experimentation.

External integrations will be introduced after the core agent infrastructure has been implemented and evaluated.

---

## Evaluation Strategy

A key objective of the project is to evaluate the reliability and efficiency of LLM-driven tool execution.

The planned evaluation framework will measure:

| Metric | Description |
|---|---|
| Tool Selection Accuracy | Whether the agent selects the appropriate tool or tools |
| Argument Accuracy | Whether the agent supplies correct parameters |
| Execution Success Rate | Percentage of tool calls that execute successfully |
| End-to-End Task Success | Whether the completed workflow satisfies the user's request |
| Retrieval Quality | Relevance of retrieved documents and passages |
| Latency | Time required to complete a request |
| Cost | Estimated LLM usage cost per request |
| Error Recovery | Ability to continue or recover following tool failures |

Planned experiments include:

- Comparing different LLMs for tool-selection performance.
- Evaluating the effect of tool descriptions and names.
- Assessing the effect of structured input schemas.
- Measuring performance as the number of available tools increases.
- Comparing single-tool and multi-tool workflows.
- Evaluating robustness against ambiguous and invalid requests.
- Measuring trade-offs between accuracy, latency, and cost.

The evaluation framework and benchmark dataset are planned for future development phases. No LLM tool-selection performance results have been reported at the current stage.

---

## Development Roadmap

### Phase 1 — MCP Fundamentals

- [x] Set up the project environment and repository.
- [x] Implement the initial analytics MCP server.
- [x] Establish MCP client-server communication.
- [x] Implement structured error handling.
- [x] Develop initial unit and integration tests.

### Phase 2 — Enterprise Tool Infrastructure

- [x] Expand analytics functionality.
- [x] Implement calendar MCP server.
- [x] Implement scheduling and conflict-detection logic.
- [x] Implement knowledge MCP server.
- [x] Develop document chunking and semantic retrieval.
- [x] Expose 16 tools across three MCP servers.
- [x] Implement automated testing and measure coverage.
- [x] Verify multi-server discovery and execution.

### Phase 3 — Agent Orchestration

- [ ] Integrate an LLM provider.
- [ ] Implement dynamic MCP tool discovery.
- [ ] Translate MCP tool schemas into LLM-compatible tool definitions.
- [ ] Implement model-driven tool selection.
- [ ] Develop the agent execution loop.
- [ ] Support multi-step and multi-tool workflows.
- [ ] Implement execution limits and initial failure recovery.

### Phase 4 — Agent Evaluation

- [ ] Develop a benchmark dataset of enterprise requests.
- [ ] Evaluate tool-selection accuracy.
- [ ] Evaluate argument generation and execution reliability.
- [ ] Compare LLMs and tool-description strategies.
- [ ] Measure runtime, latency, and cost.
- [ ] Document experimental results.

### Phase 5 — Security and Reliability

- [ ] Implement tool-level permission controls.
- [ ] Introduce human-in-the-loop approval workflows.
- [ ] Add retry logic and execution timeouts.
- [ ] Implement audit logging and monitoring.
- [ ] Introduce protections against untrusted retrieved instructions.
- [ ] Develop additional edge-case and failure-recovery tests.

### Phase 6 — Application Development and Deployment

- [ ] Implement FastAPI backend endpoints.
- [ ] Develop React and TypeScript frontend.
- [ ] Introduce persistent application storage.
- [ ] Integrate supported external enterprise APIs.
- [ ] Develop authentication and access controls.
- [ ] Containerize the application.
- [ ] Configure automated testing and CI/CD.
- [ ] Deploy the application to a cloud environment.

### Phase 7 — Product Analytics

- [ ] Instrument application usage events.
- [ ] Measure successful workflow completion and activation.
- [ ] Develop usage and performance dashboards.
- [ ] Conduct product and reliability experiments.
- [ ] Publish project documentation and demonstration.

---

## Current Limitations

The current implementation is a development-stage MCP tool platform, not yet a production-ready autonomous AI application.

Current limitations include:

- Enterprise datasets and calendar events are synthetic.
- LLM-driven tool selection and multi-step orchestration have not yet been implemented.
- Calendar functionality assumes a single local timezone and fixed working hours.
- External calendar and enterprise application APIs have not yet been integrated.
- The FAISS index is rebuilt for each search rather than persisted.
- Document retrieval uses a fixed, local document collection.
- Full user authentication, authorization, and tenant isolation have not yet been implemented.
- Retrieval quality and LLM tool-selection performance have not yet been systematically benchmarked.

These limitations are being addressed incrementally through the development roadmap.

---

## Author

**Shreya Dasari**

M.S. in Analytics, University of Southern California  
B.A. in Biology, Minor in Data Science, Scripps College

Interests: AI Engineering, Agentic AI, Machine Learning, Applied AI Research, Software Engineering, and Data Analytics.
