# Sky Transport Service Recommender

AI-powered compliance service recommendation system for trucking companies. Helps new and existing carriers identify which compliance services they need based on their operation profile.

## Overview

Sky Transport Solutions needed a way to help customers navigate 100+ compliance services. This app provides:

- Interactive wizard (5 questions about their operation)
- AI-powered recommendations based on compliance rules
- Chat bot for asking detailed compliance questions
- Real-time pricing and deadline information

## Features

- Multi-step wizard form for customer profiling
- Rules-based service recommender (24 services, 12+ business rules)
- Claude AI-powered compliance expert chat
- Real-time service details with expandable cards
- Floating chat interface with side panel
- Responsive design (desktop and mobile)
- Full error handling and loading states
- Markdown-formatted AI responses

## Project Structure

```
sky-transport-aws/
├── backend/                 # Python backend
│   ├── src/
│   │   ├── services_db.py  # DynamoDB client
│   │   ├── recommender.py  # Rules engine
│   │   ├── lambda_recommender.py  # Lambda handler
│   │   └── lambda_bot.py   # Bot handler
│   ├── tests/              # Unit tests (50+)
│   ├── scripts/            # Data seeding
│   ├── local_server.py     # Local Flask server
│   ├── requirements.txt
│   ├── .env               # API keys (not in repo)
│   └── README.md
│
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/    # Wizard, Recommendations, ChatBot
│   │   ├── App.jsx       # Main component
│   │   ├── App.css       # Styling
│   │   └── index.js      # Entry point
│   ├── public/           # Static files
│   ├── .env              # API URLs
│   ├── package.json
│   └── README.md
│
└── README.md             # This file
```

## Tech Stack

- **Backend**: Python 3.14, Flask, AWS Lambda
- **Database**: AWS DynamoDB
- **AI**: Anthropic Claude API
- **Frontend**: React 18, Vanilla CSS
- **Testing**: pytest (50+ tests)
- **Deployment**: AWS Lambda, API Gateway, Vercel

## Quick Start

### Local Development

**Backend Setup:**
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
echo "ANTHROPIC_API_KEY=sk-ant-your_key_here" > .env

# Run local server
python3 local_server.py
```

Server runs on http://localhost:5001

**Frontend Setup:**
```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cat > .env << 'EOF'
REACT_APP_RECOMMENDER_URL=http://localhost:5001/recommend
REACT_APP_BOT_URL=http://localhost:5001/bot
EOF

# Start dev server
npm start
```

App runs on http://localhost:3000

## API Endpoints

### Recommender
**POST /recommend**

Request:
```json
{
  "state": "CA",
  "fleet_size": 2,
  "operation_type": "interstate",
  "gvwr": 80000,
  "cargo_type": "general"
}
```

Response:
```json
{
  "success": true,
  "recommendations": [...],
  "total_cost": 1945,
  "service_count": 15
}
```

### Bot
**POST /bot**

Request:
```json
{
  "question": "Do I need Form 2290?",
  "profile": {...},
  "recommendations": [...]
}
```

Response:
```json
{
  "success": true,
  "answer": "Yes, absolutely...",
  "sources": [{"service_id": "FORM_2290", "service_name": "Form 2290"}]
}
```

## Services Database

24 compliance services across categories:

- Federal (DOT, MC Authority, IRP, IFTA, UCR, etc.)
- California (CARB, Clean Truck, CA Number)
- Texas (TxMCCS)
- Kentucky, Connecticut, New York (permits)
- Hazmat (licenses, PHMSA)

Each service includes:
- Priority ranking
- Cost estimate
- Deadline
- Description
- Compliance category

## Modules Completed

Module 1: DynamoDB Services Database
- 24 services in database
- Full CRUD operations
- 10/10 tests passing

Module 2: Recommender Rules Engine
- 12+ business rules
- State-specific logic
- Weight-based rules (GVWR)
- Cargo-type rules
- 25 tests passing

Module 3: AWS Lambda Recommender
- HTTP endpoint
- Input validation
- Error handling
- Decimal serialization
- 19 tests passing

Module 4: Support Bot (Claude AI)
- Context-aware responses
- Conversation history
- Service source identification
- Multi-turn chat
- 14 tests passing

Module 5: React Frontend
- 5-step wizard form
- Service recommendations display
- Expandable service cards
- Floating chat button
- Side panel chat interface
- Markdown rendering
- Responsive design

## Testing

Run all tests:
```bash
cd backend
pytest tests/ -v
```

Current test coverage:
- Services DB: 10 tests
- Recommender: 25 tests
- Lambda Recommender: 19 tests
- Lambda Bot: 14 tests
- Total: 68 tests, all passing

## Deployment

See DEPLOYMENT.md for AWS and Vercel deployment instructions.

Quick summary:
1. Deploy Lambda functions to AWS
2. Set up API Gateway endpoints
3. Deploy frontend to Vercel
4. Update frontend .env with live API URLs
5. Test end-to-end

## Environment Variables

**Backend (.env)**
```
ANTHROPIC_API_KEY=sk-ant-...
AWS_REGION=us-east-1 (optional)
```

**Frontend (.env)**
```
REACT_APP_RECOMMENDER_URL=https://api.example.com/recommend
REACT_APP_BOT_URL=https://api.example.com/bot
```

## Development Notes

- Python 3.14 requires latest anthropic and httpx versions
- DynamoDB returns numbers as Decimal objects (JSON serialization handled)
- Claude API requires valid API key for bot functionality
- Frontend uses plain CSS (no external UI library)
- All tests use mocked/local data for development

## Performance

- Recommender response: <500ms
- Bot response: 2-5s (Claude API latency)
- Frontend bundle size: ~45KB
- DynamoDB queries: <100ms

## Known Limitations

- DynamoDB only stores 24 pre-defined services
- Bot requires valid Claude API key
- No user authentication (assumed internal use)
- No database persistence for chat history
- GVWR is estimated for profiles without real vehicle data

## Future Enhancements

- Multi-user support with authentication
- User account creation and profile saving
- Chat history persistence
- Integration with real SAFER API
- More states and services
- Mobile app version
- Compliance timeline calendar
- Service implementation tracking

## Author

Built as pre-employment evaluation project.
Includes Modules 1-5 complete and tested locally.
Module 6 (AWS deployment) in progress.