# Backend - Sky Transport Service Recommender

Python-based backend with DynamoDB database, recommender rules engine, and Claude AI bot.

## Setup

### Prerequisites

- Python 3.14+
- pip
- AWS account (for DynamoDB)
- Anthropic API key

### Installation

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << 'EOF'
ANTHROPIC_API_KEY=sk-ant-your_actual_key_here
EOF
```

### Environment Variables

```env
ANTHROPIC_API_KEY=sk-ant-...  # Required for bot
AWS_REGION=us-east-1           # Optional
AWS_ACCESS_KEY_ID=...          # Optional (if using real DynamoDB)
AWS_SECRET_ACCESS_KEY=...      # Optional (if using real DynamoDB)
```

## Running Locally

### Local Flask Server

```bash
python3 local_server.py
```

Server runs on http://localhost:5001

Endpoints:
- GET /health - Health check
- POST /recommend - Get service recommendations
- POST /bot - Chat with compliance bot
- GET /test - Sample recommendations

### Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_recommender.py -v

# Run with coverage
pytest tests/ --cov=src
```

Test files:
- test_services_db.py (10 tests)
- test_recommender.py (25 tests)
- test_lambda_recommender.py (19 tests)
- test_lambda_bot.py (14 tests)

## Project Structure

```
backend/
├── src/
│   ├── __init__.py
│   ├── services_db.py           # DynamoDB client
│   ├── services_data.py         # 24 services data
│   ├── recommender.py           # Rules engine
│   ├── lambda_recommender.py    # Lambda handler
│   └── lambda_bot.py            # Bot handler
│
├── tests/
│   ├── test_services_db.py
│   ├── test_recommender.py
│   ├── test_lambda_recommender.py
│   └── test_lambda_bot.py
│
├── scripts/
│   └── seed_services.py         # Seed DynamoDB
│
├── local_server.py              # Flask dev server
├── requirements.txt
├── .env                         # Not in repo
└── README.md
```

## Modules

### Module 1: Services Database

**File:** src/services_db.py

24 compliance services stored in DynamoDB.

Services include:
- Service ID
- Name
- Category (federal, state, hazmat)
- Priority (1-24)
- Deadline (ASAP, July-Aug, etc.)
- Cost ($0-$300)
- Description

```python
from services_db import get_all_services, get_service

services = get_all_services()
service = get_service('DOT_NUMBER')
```

### Module 2: Recommender

**File:** src/recommender.py

Rules engine with 12+ business rules.

Input profile:
```python
profile = {
    'state': 'CA',
    'fleet_size': 2,
    'operation_type': 'interstate',
    'gvwr': 80000,
    'cargo_type': 'general'
}
```

Usage:
```python
from recommender import get_recommendations

recs = get_recommendations(profile)
# Returns list of recommended services sorted by priority
```

Rules:
- DOT Number (always required)
- Interstate services (MC, IRP, IFTA, UCR, BOC-3)
- Weight-based (Form 2290 for >=55k GVW)
- State-specific (CA, TX, KY, CT, NY)
- Cargo-based (Hazmat licenses)
- New carrier safety audit

### Module 3: Lambda Recommender

**File:** src/lambda_recommender.py

AWS Lambda handler for HTTP requests.

Handler:
```python
def lambda_handler(event, context):
    # Receives profile JSON
    # Returns recommendations
    # Handles Decimal serialization
```

Deploy to AWS Lambda:
```bash
zip lambda_recommender.zip -r src/ requirements.txt
aws lambda update-function-code --function-name sky-recommender \
  --zip-file fileb://lambda_recommender.zip
```

### Module 4: Bot Handler

**File:** src/lambda_bot.py

Claude AI bot with compliance knowledge.

Features:
- Context-aware responses
- Conversation history
- Service identification
- Multi-turn chat

Usage:
```python
from lambda_bot import SupportBot

bot = SupportBot(api_key='sk-ant-...')
result = bot.chat(
    question="Do I need Form 2290?",
    profile=profile,
    recommendations=recs
)
```

System prompt includes:
- 24 services with details
- State-specific rules
- Compliance deadlines
- Cost information
- Common mistakes

## Testing

### Test Structure

Each module has corresponding tests:
- Services DB tests: CRUD operations
- Recommender tests: Business rules
- Lambda tests: HTTP handling
- Bot tests: API integration (mocked)

### Running Tests

```bash
# All tests
pytest tests/ -v

# Specific category
pytest tests/test_recommender.py::TestRuleEngine -v

# With output
pytest tests/ -v -s

# Coverage report
pytest tests/ --cov=src --cov-report=html
```

### Mock vs Real

- Bot tests use mocked Anthropic client
- Services tests use real DynamoDB (or mock)
- Lambda tests simulate AWS environment
- All tests run without AWS credentials

## Local Development Server

**File:** local_server.py

Flask development server that mimics Lambda functions.

```bash
python3 local_server.py
```

Features:
- Loads .env for API key
- CORS enabled for frontend
- Debug mode on
- Error logging
- Health check endpoint

Endpoints:
```
GET  /health           -> Health check
POST /recommend        -> Service recommendations
POST /bot              -> Chat with bot
GET  /test             -> Sample data
```

## Seeding Data

Populate DynamoDB with services:

```bash
python3 scripts/seed_services.py
```

Creates table (if needed) and inserts 24 services.

## Dependencies

Core:
- boto3 - AWS SDK for DynamoDB
- flask - Local development server
- flask-cors - CORS support
- anthropic - Claude API

Development:
- pytest - Testing framework
- python-dotenv - Environment variables

See requirements.txt for versions.

## Performance

- Get service: <100ms
- Get all services: <200ms
- Recommend services: <500ms
- Bot response: 2-5s (API latency)

## Troubleshooting

### DynamoDB Connection Error

```
ClientError: An error occurred (ResourceNotFoundException)
```

Fix: Ensure AWS credentials or use mock DynamoDB.

### API Key Error

```
ANTHROPIC_API_KEY not found in environment
```

Fix: Create .env file with valid API key.

### Import Errors

```
ModuleNotFoundError: No module named 'boto3'
```

Fix: Run `pip install -r requirements.txt`

### Test Failures

```
FAILED tests/test_bot.py::test_bot_response
```

Fix: Check .env has valid ANTHROPIC_API_KEY

## Deployment to AWS

See main README for full deployment guide.

Quick steps:
1. Create Lambda functions in AWS console
2. Upload code and set environment variables
3. Create API Gateway endpoints
4. Test with curl/Postman
5. Frontend calls API Gateway URLs

## Git Commits

Commits by module:

```
Module 1: DynamoDB Services Database
Module 2: Service Recommender Rules Engine
Module 3: AWS Lambda Recommender Function
Module 4: Support Bot with Claude AI
Complete Local Testing - All Modules Working
```

## Code Standards

- Python 3.14+ syntax
- Type hints in docstrings
- Error handling with try/except
- Logging for debugging
- 50+ unit tests
- PEP 8 style guide

## Future Improvements

- AsyncIO for concurrent requests
- Caching layer for frequent queries
- Rate limiting
- Request logging
- More detailed error messages
- GraphQL API option
- WebSocket for real-time chat

## Support

Questions? Check:
1. Requirements.txt for dependencies
2. Test files for usage examples
3. Docstrings in source files
4. Error messages and logs

## License

Internal use only for Sky Transport Solutions.