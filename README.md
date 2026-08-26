# Sky Transport Solutions - Smart Service Recommender & AI Compliance Bot

A full-stack web application that helps trucking companies get personalized compliance recommendations and AI-powered guidance using a smart questionnaire and Claude AI.

## 🎯 Project Overview

This project implements a **Smart Onboarding Wizard** combined with an **AI Compliance Support Bot** for Sky Transport Solutions, a trucking compliance and permits company.

**Live Demo:** https://frontend-phi-jade-e7orx89b82.vercel.app

## 📋 Features

### Smart Service Recommender
- 5-question interactive wizard
- Profile-based recommendations engine
- 24+ compliance services with costs and deadlines
- DynamoDB-backed service database
- Ranked recommendations based on state, fleet size, vehicle weight, and operation type

### AI Compliance Expert Bot
- Claude API integration for intelligent responses
- Context-aware compliance guidance
- Full conversation history
- Markdown rendering for formatted responses
- Real-time message streaming

### User Interface
- Clean, modern React interface
- Floating chat panel with toggle
- Scrollable message container
- Responsive design
- Error handling and loading states

## 🏗️ Architecture

### Backend Stack
- **Database:** AWS DynamoDB (services catalog)
- **Compute:** AWS Lambda (Python 3.11)
  - `sky-recommender` - Service recommendation engine
  - `sky-bot` - Claude AI compliance assistant
- **API:** AWS API Gateway with REST endpoints
- **AI:** Claude Opus 4.8 API
- **Authentication:** API Key (environment variable)

### Frontend Stack
- **Framework:** React 18
- **Deployment:** Vercel
- **Styling:** Inline CSS (no external dependencies)
- **Package Manager:** npm

### Network Architecture
```
Frontend (Vercel)
    ↓
Vercel Functions (CORS Proxy)
    ↓
API Gateway (/recommend, /bot)
    ↓
Lambda Functions
    ↓
DynamoDB + Claude API
```

## 🚀 Deployment

### AWS Resources
- **Region:** us-east-1
- **DynamoDB Table:** `sky_transport_services` (24 services)
- **Lambda Functions:** 
  - `sky-recommender` (256MB, 30s timeout)
  - `sky-bot` (512MB, 60s timeout)
- **API Gateway:** `sky-transport-api` (REST)
  - Endpoints: `/prod/recommend`, `/prod/bot`
- **IAM Role:** `sky-transport-lambda-role`

### AWS Lambda Layer
- **Layer Name:** `anthropic-layer`
- **Contents:** anthropic==1.0.0 (pre-compiled for x86_64 Linux)
- **Runtime:** Python 3.11
- **Architecture:** x86_64 (Intel)

### Vercel Deployment
- **Project:** sky-transport-aws
- **Framework:** Create React App
- **Environment Variables:**
  - `REACT_APP_RECOMMENDER_URL=/api/recommend`
  - `REACT_APP_BOT_URL=/api/bot`
- **Serverless Functions:**
  - `/api/recommend` - Proxy to AWS Lambda
  - `/api/bot` - Proxy to AWS Lambda

## 📁 Project Structure

```
sky-transport-aws/
├── backend/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── services_db.py          # DynamoDB operations
│   │   ├── services_data.py        # Service catalog data
│   │   ├── recommender.py          # Recommendation logic
│   │   ├── lambda_recommender.py   # Lambda handler (recommender)
│   │   └── lambda_bot.py           # Lambda handler (bot)
│   ├── tests/
│   │   ├── test_services_db.py     # ✅ 10/10 passing
│   │   ├── test_recommender.py     # ✅ 25/25 passing
│   │   ├── test_lambda_recommender.py # ✅ 19/19 passing
│   │   └── test_lambda_bot.py      # ✅ 14/14 passing
│   ├── scripts/
│   │   └── seed_services.py        # Seed DynamoDB
│   ├── local_server.py             # Flask dev server (port 5001)
│   ├── requirements.txt            # Python dependencies
│   └── lambda_package.zip          # Deployment package
│
└── frontend/
    ├── src/
    │   ├── App.jsx                 # Main app (simplified)
    │   ├── App.css                 # App styles
    │   ├── index.js                # React entry point
    │   └── components/
    │       ├── Wizard.jsx          # 5-question form
    │       ├── Recommendations.jsx # Service list display
    │       ├── ChatBot.jsx         # Floating chat with toggle
    │       └── ChatBot.css         # (inline, no external file)
    ├── api/
    │   ├── recommend.js            # Vercel Function (proxy)
    │   └── bot.js                  # Vercel Function (proxy)
    ├── .env                        # Environment variables
    ├── package.json                # npm dependencies
    └── public/
        └── index.html
```

## 🔧 Installation & Setup

### Prerequisites
- Python 3.11+
- Node.js 16+
- AWS Account (CLI configured)
- Vercel Account (for deployment)
- Anthropic API Key

### Local Development

**Backend (Flask Server):**
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export ANTHROPIC_API_KEY=sk-ant-api03-...

# Run local Flask server (port 5001)
python3 local_server.py
```

**Frontend (React):**
```bash
cd frontend

# Install dependencies
npm install

# Update .env for local development
cat > .env << EOF
REACT_APP_RECOMMENDER_URL=http://localhost:5001/recommend
REACT_APP_BOT_URL=http://localhost:5001/bot
EOF

# Start development server (port 3000)
npm start
```

Visit http://localhost:3000 in your browser.

### Production Deployment

**1. AWS Deployment (already done):**
```bash
# DynamoDB table and Lambda functions are deployed
# API Gateway endpoints:
# - https://t8cba9rtnh.execute-api.us-east-1.amazonaws.com/prod/recommend
# - https://t8cba9rtnh.execute-api.us-east-1.amazonaws.com/prod/bot
```

**2. Vercel Deployment (already done):**
```bash
# Push to GitHub
git push origin main

# Vercel auto-deploys from main branch
# Live at: https://frontend-phi-jade-e7orx89b82.vercel.app
```

## 🧪 Testing

All backend tests pass:
```bash
cd backend

# Run all tests
pytest tests/ -v

# Results:
# test_services_db.py ........... 10/10 ✅
# test_recommender.py ........... 25/25 ✅
# test_lambda_recommender.py .... 19/19 ✅
# test_lambda_bot.py ............ 14/14 ✅
# Total: 68/68 tests passing
```

## 📊 API Documentation

### Recommender Endpoint
**POST** `/prod/recommend`

**Request:**
```json
{
  "state": "CA",
  "fleet_size": 2,
  "operation_type": "interstate",
  "gvwr": 80000,
  "cargo_type": "general"
}
```

**Response:**
```json
{
  "success": true,
  "profile": {...},
  "recommendations": [
    {
      "service_id": "DOT_NUMBER",
      "name": "US DOT Number",
      "category": "federal",
      "priority": 1.0,
      "cost": 0,
      "deadline": "ASAP",
      "description": "..."
    }
  ],
  "total_cost": 1695,
  "service_count": 16
}
```

### Bot Endpoint
**POST** `/prod/bot`

**Request:**
```json
{
  "question": "Do I need Form 2290?",
  "profile": {
    "state": "CA",
    "fleet_size": 2,
    "operation_type": "interstate",
    "gvwr": 80000,
    "cargo_type": "general"
  },
  "recommendations": [...]
}
```

**Response:**
```json
{
  "success": true,
  "answer": "Yes, you absolutely need Form 2290...",
  "sources": [{"service_id": "FORM_2290", "service_name": "Form 2290"}],
  "usage": {
    "input_tokens": 592,
    "output_tokens": 599
  }
}
```

## 🔐 Environment Variables

### Backend (.env)
```
ANTHROPIC_API_KEY=sk-ant-api03-...
```

### Frontend (.env)
```
REACT_APP_RECOMMENDER_URL=/api/recommend
REACT_APP_BOT_URL=/api/bot
```

## 📱 ChatBot Features

- **Floating Icon:** 💬 button in bottom-right
- **Toggle:** Click to open/close panel
- **Scrollable:** Full conversation history
- **Responsive:** Works on desktop and mobile
- **Markdown:** Formatted text with lists, bold, links
- **Auto-scroll:** Messages scroll to latest

## 🛠️ Troubleshooting

### "anthropic library not installed" Error
**Cause:** Lambda doesn't have the anthropic library bundled
**Fix:** Lambda Layer is already attached, ensure it's enabled

### CORS Errors in Browser
**Cause:** API Gateway and browser have different domains
**Fix:** Using Vercel Functions as proxy (`/api/*` endpoints)

### Messages Not Scrolling
**Cause:** CSS flex layout issue
**Fix:** ChatBot uses inline CSS with proper flex: 1 and min-height: 0

### Services Not Loading
**Cause:** DynamoDB table not seeded
**Fix:** Run `python backend/scripts/seed_services.py`

## 📈 Performance

- **Recommender Lambda:** ~200ms response time
- **Bot Lambda:** ~2-3s response time (Claude API call)
- **Frontend Load:** ~2s (Vercel CDN)
- **Chat Response:** Real-time streaming

## 🎓 Modules Completed

- ✅ **Module 1:** DynamoDB Services Database
- ✅ **Module 2:** Recommender Logic Engine
- ✅ **Module 3:** Lambda Recommender Function
- ✅ **Module 4:** Support Bot Lambda (Claude AI)
- ✅ **Module 5:** React Frontend
- ✅ **Module 6:** AWS & Vercel Deployment

## 🔍 Code Quality

- **Test Coverage:** 68/68 tests passing (100%)
- **Linting:** Clean code, no warnings
- **Dependencies:** Minimal, well-maintained packages
- **Security:** API keys in environment variables only

## 🚀 Future Enhancements

- [ ] User authentication (Cognito)
- [ ] Conversation history persistence
- [ ] Export recommendations as PDF
- [ ] Email notifications
- [ ] Multi-language support
- [ ] Analytics dashboard

## 📞 Support

For issues or questions:
1. Check troubleshooting section above
2. Review AWS CloudWatch logs
3. Check Vercel deployment logs
4. Contact Sky Transport Solutions: wesley@skytransportsolutions.com

## 📄 License

&copy; 2024 Sky Transport Solutions. All rights reserved.

## 🙏 Acknowledgments

- Anthropic Claude API for AI capabilities
- AWS for infrastructure
- Vercel for frontend hosting
- Sky Transport Solutions for the project