"""
AWS Lambda Function: Support Bot

Uses Claude API to answer customer questions about compliance services.
Has context about their profile and recommended services.

Triggered by: API Gateway HTTP POST
Input: {question, profile, recommendations}
Output: {answer, confidence, sources}

Deploy to AWS Lambda with:
  Handler: lambda_bot.lambda_handler
  Runtime: Python 3.11
  Timeout: 30 seconds
  Memory: 256 MB
  Environment: ANTHROPIC_API_KEY=your_key
"""

import json
import sys
import os
from pathlib import Path
from decimal import Decimal

# Load environment variables for local testing
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Add src to path for Lambda environment
sys.path.insert(0, 'src')

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None


class DecimalEncoder(json.JSONEncoder):
    """JSON encoder that handles Decimal objects from DynamoDB"""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


COMPLIANCE_KNOWLEDGE = """
You are a compliance expert for Sky Transport Solutions.

YOU KNOW THESE SERVICES DEEPLY:

FEDERAL REQUIREMENTS:
- DOT Number: Required for ALL commercial vehicles. Free. Foundation for everything.
- MC Authority: Motor Carrier authority for interstate for-hire operations. $300.
- IRP: International Registration Plan for multi-state vehicle registration. $400.
- IFTA: International Fuel Tax Agreement quarterly reporting. Free, but required.
- UCR: Unified Carrier Registration for interstate commerce. $300. Oct-Dec deadline.
- Form 2290: Federal tax for vehicles ≥55k GVW. $100. Due July-Aug annually.
- BOC-3: Blanket of Coverage for interstate carriers.
- Drug & Alcohol: DOT-required testing program. $195.
- EPN: Employer Pull Notice for driver license monitoring. Free.
- DQF: Driver Qualification Files - maintain driver documentation.
- MCS-150: Motor Carrier Safety Report. Biennial update.
- Vehicle Maintenance: FMCSA-required maintenance records.
- Hours of Service: Driver hours tracking compliance.

CALIFORNIA SPECIFIC:
- CARB ARB: California Air Resources Board certificate (>14k GVW). $250. Due 12/31.
- Clean Truck Check (SB210): CA emissions testing (>14k GVW). $150. Every 2 years.
- CA Number: California Highway Patrol identifier.

STATE SPECIFIC:
- Texas: TxMCCS - Texas Motor Carrier Credentialing System.
- Kentucky: Weight Distance Permit (>26k GVW). $200.
- Connecticut: HUT Permit - weight distance permit. $150.
- New York: HUT Permit - weight distance permit. $250.

HAZMAT:
- Hazmat License: License for transporting dangerous materials. $200.
- PHMSA: Pipeline and Hazardous Materials Safety Admin registration.

YOUR APPROACH:
1. Read the customer's question carefully
2. Use their profile context (state, fleet size, operation type, GVW, cargo)
3. Reference their recommended services
4. Give specific, actionable advice
5. Mention deadlines and costs when relevant
6. Link related services together
7. Warn about common mistakes
8. Ask clarifying questions if uncertain
9. Never make up compliance requirements
10. Always err on the side of over-compliance, not under

CUSTOMER CONTEXT PROVIDED:
- State of operation
- Fleet size
- Operation type (intrastate/interstate)
- Vehicle GVW
- Cargo type
- Services recommended for them
"""


class SupportBot:
    """Support bot using Claude API"""
    
    def __init__(self, api_key=None):
        """Initialize bot with optional API key"""
        if not Anthropic:
            raise RuntimeError("anthropic library not installed")
        
        # Use provided API key or get from environment
        api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY not found in environment or arguments")
        
        # Initialize client with API key
        self.client = Anthropic(api_key=api_key)
        self.conversation_history = []
    
    def chat(self, question, profile=None, recommendations=None):
        """
        Answer a customer question about compliance services
        
        Args:
            question: Customer's question
            profile: Customer profile dict (state, fleet_size, gvwr, etc.)
            recommendations: List of recommended services
        
        Returns:
            Dict with answer, confidence, and sources
        """
        
        # Build context from profile and recommendations
        context = self._build_context(profile, recommendations)
        
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": question
        })
        
        try:
            # Call Claude API
            response = self.client.messages.create(
                model="claude-opus-4-8",
                max_tokens=800,
                system=COMPLIANCE_KNOWLEDGE + "\n\n" + context,
                messages=self.conversation_history
            )
            
            # Extract answer
            answer = response.content[0].text
            
            # Add to history for context in next message
            self.conversation_history.append({
                "role": "assistant",
                "content": answer
            })
            
            # Identify relevant services mentioned
            sources = self._identify_sources(answer, recommendations)
            
            return {
                'success': True,
                'answer': answer,
                'confidence': 'high',
                'sources': sources,
                'usage': {
                    'input_tokens': response.usage.input_tokens,
                    'output_tokens': response.usage.output_tokens
                }
            }
        
        except Exception as e:
            return {
                'success': False,
                'answer': None,
                'error': str(e),
                'confidence': 'low'
            }
    
    def _build_context(self, profile, recommendations):
        """Build customer-specific context for Claude"""
        
        if not profile:
            return ""
        
        context = "CUSTOMER PROFILE:\n"
        context += f"- State: {profile.get('state', '?')}\n"
        context += f"- Fleet Size: {profile.get('fleet_size', '?')} trucks\n"
        context += f"- Operation Type: {profile.get('operation_type', '?')}\n"
        context += f"- Vehicle GVW: {profile.get('gvwr', '?')} lbs\n"
        context += f"- Cargo Type: {profile.get('cargo_type', '?')}\n"
        context += f"- New Carrier: {profile.get('is_new_carrier', False)}\n"
        
        if recommendations:
            context += f"\nRECOMMENDED SERVICES FOR THEM:\n"
            for i, rec in enumerate(recommendations[:10], 1):
                context += f"{i}. {rec.get('name')} (Deadline: {rec.get('deadline')}, Cost: ${rec.get('cost')})\n"
            
            if len(recommendations) > 10:
                context += f"... and {len(recommendations) - 10} more services\n"
        
        context += "\nUse this context when answering questions. Be specific to their situation."
        
        return context
    
    def _identify_sources(self, answer, recommendations):
        """Identify which services are mentioned in the answer"""
        
        if not recommendations:
            return []
        
        sources = []
        answer_lower = answer.lower()
        
        for rec in recommendations:
            service_name = rec.get('name', '').lower()
            service_id = rec.get('service_id', '').lower()
            
            if service_name in answer_lower or service_id in answer_lower:
                sources.append({
                    'service_id': rec['service_id'],
                    'service_name': rec['name']
                })
        
        return sources
    
    def reset_conversation(self):
        """Reset conversation history"""
        self.conversation_history = []


def lambda_handler(event, context):
    """
    AWS Lambda handler for support bot
    
    Event structure:
    {
        "body": '{"question": "Do I need Form 2290?", "profile": {...}, "recommendations": [...]}'
    }
    """
    
    try:
        # Parse request
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        else:
            body = event.get('body', {})
        
        question = body.get('question')
        profile = body.get('profile')
        recommendations = body.get('recommendations')
        
        # Validate
        if not question:
            return create_response(400, {
                'success': False,
                'error': 'Missing question'
            })
        
        # Create bot and get answer
        bot = SupportBot()
        result = bot.chat(question, profile, recommendations)
        
        if result['success']:
            return create_response(200, result)
        else:
            return create_response(500, result)
    
    except Exception as e:
        return create_response(500, {
            'success': False,
            'error': f'Server error: {str(e)}'
        })


def create_response(status_code, body):
    """Create consistent API response"""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
        },
        'body': json.dumps(body, cls=DecimalEncoder)
    }