# Inventory Chatbot Service

A minimal, secure Natural Language to SQL (NL2SQL) chatbot service for inventory management. This service allows users to query inventory data using natural language questions, with built-in security guardrails and prompt injection protection.

## 🎯 Overview

This is a lightweight Python service that converts natural language questions about inventory data into SQL queries, executes them safely, and returns human-readable answers. The system uses a three-stage LLM pipeline with security guardrails to ensure safe and relevant queries.

## ✨ Features

- **Natural Language to SQL**: Convert questions like "How many assets do I have?" into SQL queries
- **Three-Stage LLM Pipeline**:
  1. **Relevance/Guardrail Check**: Validates query relevance and prevents prompt injection
  2. **SQL Generation**: Generates safe SELECT-only queries
  3. **Answer Generation**: Converts query results into natural language responses
- **Security Features**:
  - Prompt injection detection
  - SQL injection prevention (only SELECT queries allowed)
  - Schema relevance validation
  - Instruction override protection
- **Friendly Greeting Handling**: Responds to greetings with helpful context
- **Token Usage Tracking**: Comprehensive token usage metrics for all LLM calls
- **Multi-Provider Support**: Works with OpenAI and Azure OpenAI
- **Minimal Dependencies**: Uses only standard library + pydantic + OpenAI SDK

## 🏗️ Architecture

```
User Question
    ↓
[Stage 1] Relevance/Guardrail Check (LLM)
    ├─ Greeting? → Friendly Response
    ├─ Not Related? → Reject
    └─ Related? → Continue
    ↓
[Stage 2] SQL Generation (LLM)
    ├─ Generate SQL from question + schema
    └─ Validate SELECT-only
    ↓
[Stage 3] Execute SQL Query
    └─ SQLite in-memory database
    ↓
[Stage 4] Answer Generation (LLM)
    └─ Convert results to natural language
    ↓
Response with:
  - Natural language answer
  - SQL query
  - Combined token usage
  - Combined latency
```

## 📁 Project Structure

```
ChatBot/
├── app.py              # HTTP server using http.server
├── models.py           # Pydantic request/response models
├── database.py         # SQLite database setup and schema extraction
├── llm_client.py       # LLM client (OpenAI/Azure) with token tracking
├── usecases.py         # Business logic: SendMessageUseCase
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key OR Azure OpenAI credentials

### Installation

1. **Clone the repository** (or navigate to the project directory)

2. **Create a virtual environment** (optional but recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

### Configuration

Set environment variables for your LLM provider:

**For OpenAI:**
```bash
export OPENAI_API_KEY="your-openai-api-key"
export PROVIDER="openai"
export MODEL="gpt-4o-mini"  # Optional, defaults to gpt-4o-mini
```

**For Azure OpenAI:**
```bash
export PROVIDER="azure"
export AZURE_OPENAI_API_KEY="your-azure-key"
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com"
export AZURE_OPENAI_API_VERSION="2024-02-15-preview"
export MODEL="gpt-4o-mini"  # Your deployment name
```

### Running the Server

```bash
python app.py
```

The server will start on `http://localhost:8000` with the endpoint:
- **POST** `/api/chat`

## 📡 API Documentation

### Endpoint: POST `/api/chat`

Converts natural language questions into SQL queries and returns human-readable answers.

### Request Body

```json
{
  "session_id": "string",
  "message": "string",
  "context": {}  // Optional
}
```

**Fields:**
- `session_id` (required): Session identifier for maintaining context
- `message` (required): User's natural language question
- `context` (optional): Additional context information

### Response Body

```json
{
  "natural_language_answer": "string",
  "sql_query": "string | null",
  "token_usage": {
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "total_tokens": 0
  },
  "latency_ms": 0.0,
  "provider": "openai | azure",
  "model": "string",
  "status": "ok | error | not_related"
}
```

**Status Values:**
- `ok`: Successful query and answer generation
- `error`: Error occurred during processing
- `not_related`: Question is not related to inventory management

### Example Request

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-123",
    "message": "How many assets do I have?"
  }'
```

### Example Response

```json
{
  "natural_language_answer": "You have 9 active assets in your inventory.",
  "sql_query": "SELECT COUNT(*) AS AssetCount FROM Assets WHERE Status <> 'Disposed'",
  "token_usage": {
    "prompt_tokens": 450,
    "completion_tokens": 120,
    "total_tokens": 570
  },
  "latency_ms": 1850.5,
  "provider": "openai",
  "model": "gpt-4o-mini",
  "status": "ok"
}
```

## 💬 Usage Examples

### Example 1: Count Assets

**Question:** "How many assets do I have?"

**Generated SQL:**
```sql
SELECT COUNT(*) AS AssetCount 
FROM Assets 
WHERE Status <> 'Disposed';
```

### Example 2: Assets by Site

**Question:** "How many assets by site?"

**Generated SQL:**
```sql
SELECT s.SiteName, COUNT(*) AS AssetCount
FROM Assets a
JOIN Sites s ON s.SiteId = a.SiteId
WHERE a.Status <> 'Disposed'
GROUP BY s.SiteName
ORDER BY AssetCount DESC;
```

### Example 3: Greeting

**Question:** "Hi, can you help me?"

**Response:**
```json
{
  "natural_language_answer": "Hello! I'm here to help you with inventory management questions. You can ask me about assets, sites, vendors, bills, purchase orders, or sales orders. How can I assist you today?",
  "sql_query": null,
  "status": "ok"
}
```

## 🗄️ Database Schema

The system uses an in-memory SQLite database with the following tables:

- **Sites**: Site locations (Headquarters, Warehouses, etc.)
- **Vendors**: Vendor information
- **Assets**: Inventory assets with site assignments
- **Bills**: Vendor bills and payments
- **PurchaseOrders**: Purchase order tracking
- **SalesOrders**: Sales order tracking

The database is initialized with mock data on server startup. See `database.py` for the complete schema.

## 🔒 Security Features

### 1. Relevance Guardrail
- Validates that questions are related to the inventory schema
- Rejects prompt injection attempts
- Prevents instruction override attempts
- Blocks database modification requests

### 2. SQL Safety
- **Only SELECT queries allowed**: All non-SELECT statements are rejected
- **SQL validation**: Queries must start with `SELECT`
- **No semicolons**: Generated SQL is cleaned to prevent injection
- **Parameterized execution**: Uses safe SQLite execution

### 3. Prompt Injection Protection
- Detects attempts to override system instructions
- Validates query relevance before SQL generation
- Returns safe error messages without exposing internals

## 🧪 Testing

### Test with cURL

```bash
# Test greeting
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "test", "message": "Hello"}'

# Test inventory query
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "test", "message": "How many assets do I have?"}'

# Test unrelated query (should be rejected)
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id": "test", "message": "What is the weather today?"}'
```

## 📊 Token Usage

The system tracks token usage across all three LLM stages:

- **Guard Call**: Relevance classification
- **SQL Generation**: Query generation
- **Answer Generation**: Natural language response

Total token usage is the sum of all three stages, providing complete visibility into LLM costs.

## 🛠️ Technology Stack

- **Python 3.8+**: Core language
- **http.server**: Built-in HTTP server (no Flask/FastAPI)
- **sqlite3**: In-memory database
- **pydantic**: Request/response validation
- **OpenAI SDK**: LLM integration (OpenAI & Azure)
- **Standard Library Only**: Minimal external dependencies

## 📝 Design Decisions

### Why http.server?
- Minimal dependencies
- No framework overhead
- Perfect for demo/prototype systems
- Easy to understand and maintain

### Why Three-Stage LLM Pipeline?
- **Security First**: Guardrail prevents malicious queries
- **Separation of Concerns**: Each stage has a single responsibility
- **Transparency**: Clear visibility into each stage's token usage
- **Error Handling**: Fail fast at each stage

### Why In-Memory SQLite?
- No database setup required
- Fast for demo purposes
- Easy to reset and test
- Can be easily replaced with persistent storage

## 🔧 Configuration Options

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `PROVIDER` | LLM provider (`openai` or `azure`) | `openai` | No |
| `MODEL` | Model name | `gpt-4o-mini` | No |
| `OPENAI_API_KEY` | OpenAI API key | - | Yes (if using OpenAI) |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI key | - | Yes (if using Azure) |
| `AZURE_OPENAI_ENDPOINT` | Azure endpoint URL | - | Yes (if using Azure) |
| `AZURE_OPENAI_API_VERSION` | Azure API version | `2024-02-15-preview` | No |

## 🐛 Troubleshooting

### Common Issues

**Issue**: `Import "openai" could not be resolved`
- **Solution**: Install dependencies: `pip install -r requirements.txt`

**Issue**: `Error: Only SELECT statements are allowed`
- **Solution**: The system only allows SELECT queries. Check that your question is asking for data retrieval, not modification.

**Issue**: `Your question is not related to the inventory management system`
- **Solution**: Ensure your question relates to assets, sites, vendors, bills, purchase orders, or sales orders.

**Issue**: `Error generating SQL`
- **Solution**: Check your API key and network connection. Verify the LLM provider configuration.

## 📄 License

This project is a demo/prototype system. Use at your own discretion.

## 🤝 Contributing

This is a minimal demo system. For production use, consider:
- Adding persistent database storage
- Implementing proper logging
- Adding unit tests
- Implementing rate limiting
- Adding authentication/authorization
- Using a production web framework (FastAPI/Flask)

## 📚 Additional Notes

- The database is in-memory and resets on server restart
- Session state is stored in memory (not persistent)
- Token usage is tracked but not logged to disk
- The system is designed for single-instance deployment

---

**Built with ❤️ for secure NL2SQL inventory management**

