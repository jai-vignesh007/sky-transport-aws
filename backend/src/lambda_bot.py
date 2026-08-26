import json
import sys
import os
from decimal import Decimal
# from dotenv import load_dotenv removed for Lambda

# load_dotenv() not needed in Lambda

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


COMPLIANCE_KNOWLEDGE = """
You are a compliance expert for Sky Transport Solutions.

FEDERAL REQUIREMENTS:
- DOT Number: Required for ALL commercial vehicles. Free.
- MC Authority: Motor Carrier authority for interstate. $300.
- IRP: International Registration Plan. $400.
- IFTA: International Fuel Tax Agreement. Free.
- UCR: Unified Carrier Registration. $300.
- Form 2290: Federal tax for vehicles >=55k GVW. $100.
- Drug & Alcohol: DOT-required testing. $195.

CALIFORNIA:
- CARB ARB: CA Air Resources Board (>14k GVW). $250.
- Clean Truck Check (SB210). $150.
- CA Number: CA Highway Patrol identifier.

STATE SPECIFIC:
- Texas: TxMCCS
- Kentucky: Weight Distance Permit (>26k GVW). $200.
- Connecticut: HUT Permit. $150.
- New York: HUT Permit. $250.

HAZMAT:
- Hazmat License: $200.
- PHMSA registration.

YOUR APPROACH:
1. Read the question carefully
2. Use customer profile (state, fleet size, GVW, cargo)
3. Reference recommended services
4. Give specific, actionable advice
5. Mention deadlines and costs
"""


class SupportBot:
    def __init__(self, api_key=None):
        if not Anthropic:
            raise RuntimeError("anthropic library not installed")
        
        api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY not found")
        
        self.client = Anthropic(api_key=api_key)
        self.conversation_history = []
    
    def chat(self, question, profile=None, recommendations=None):
        context = self._build_context(profile, recommendations)
        
        self.conversation_history.append({
            "role": "user",
            "content": question
        })
        
        try:
            response = self.client.messages.create(
                model="claude-opus-4-8",
                max_tokens=800,
                system=COMPLIANCE_KNOWLEDGE + "\n\n" + context,
                messages=self.conversation_history
            )
            
            answer = response.content[0].text
            
            self.conversation_history.append({
                "role": "assistant",
                "content": answer
            })
            
            sources = self._identify_sources(answer, recommendations)
            
            return {
                'success': True,
                'answer': answer,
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
                'error': str(e)
            }
    
    def _build_context(self, profile, recommendations):
        if not profile:
            return ""
        
        context = "CUSTOMER PROFILE:\n"
        context += f"- State: {profile.get('state', '?')}\n"
        context += f"- Fleet Size: {profile.get('fleet_size', '?')}\n"
        context += f"- Operation Type: {profile.get('operation_type', '?')}\n"
        context += f"- Vehicle GVW: {profile.get('gvwr', '?')} lbs\n"
        context += f"- Cargo Type: {profile.get('cargo_type', '?')}\n"
        
        if recommendations:
            context += f"\nRECOMMENDED SERVICES:\n"
            for i, rec in enumerate(recommendations[:10], 1):
                context += f"{i}. {rec.get('name')} (Cost: ${rec.get('cost')})\n"
        
        return context
    
    def _identify_sources(self, answer, recommendations):
        if not recommendations:
            return []
        
        sources = []
        answer_lower = answer.lower()
        
        for rec in recommendations:
            service_name = rec.get('name', '').lower()
            if service_name in answer_lower:
                sources.append({
                    'service_id': rec['service_id'],
                    'service_name': rec['name']
                })
        
        return sources


def lambda_handler(event, context):
    try:
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        else:
            body = event.get('body', {})
        
        question = body.get('question')
        profile = body.get('profile')
        recommendations = body.get('recommendations')
        
        if not question:
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'success': False, 'error': 'Missing question'})
            }
        
        bot = SupportBot()
        result = bot.chat(question, profile, recommendations)
        
        status = 200 if result['success'] else 500
        
        return {
            'statusCode': status,
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
            'body': json.dumps(result, cls=DecimalEncoder)
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'success': False, 'error': f'Server error: {str(e)}'})
        }

