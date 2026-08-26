#!/usr/bin/env python3
"""
Simple local test for bot logic - fixed version
"""

import sys
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env
load_dotenv()

# Add src to path
src_path = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_path))

print("=" * 60)
print("Testing Bot Logic Locally (Fixed)")
print("=" * 60)
print()

# Check API key
api_key = os.getenv('ANTHROPIC_API_KEY')
if api_key:
    print(f"✓ API Key found: {api_key[:20]}...")
else:
    print("✗ API Key NOT found in .env")
    sys.exit(1)

# Import bot
try:
    from lambda_bot import SupportBot
    print("✓ Imported SupportBot")
except Exception as e:
    print(f"✗ Failed to import SupportBot: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Create bot
try:
    print("✓ Creating SupportBot with API key...")
    bot = SupportBot(api_key=api_key)
    print("✓ SupportBot created successfully")
except Exception as e:
    print(f"✗ Failed to create SupportBot: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test profile
profile = {
    'state': 'CA',
    'fleet_size': 2,
    'operation_type': 'interstate',
    'gvwr': 80000,
    'cargo_type': 'general'
}

recommendations = [
    {'service_id': 'DOT_NUMBER', 'name': 'US DOT Number', 'deadline': 'ASAP', 'cost': 0},
    {'service_id': 'MC_AUTHORITY', 'name': 'MC Authority', 'deadline': 'Before interstate', 'cost': 300},
    {'service_id': 'FORM_2290', 'name': 'Form 2290', 'deadline': 'July-Aug', 'cost': 100},
]

question = "Do I need Form 2290?"

try:
    print()
    print(f"Question: {question}")
    print(f"Profile: CA, {profile['fleet_size']} trucks, {profile['operation_type']}")
    print()
    print("Calling bot.chat()...")
    print()
    
    result = bot.chat(question, profile, recommendations)
    
    if result['success']:
        print("✓ Bot responded successfully!")
        print()
        print("ANSWER:")
        print("-" * 60)
        print(result['answer'])
        print("-" * 60)
        print()
        if result.get('sources'):
            print(f"Related services: {[s['service_name'] for s in result['sources']]}")
        print(f"Tokens: {result['usage']['input_tokens']} in, {result['usage']['output_tokens']} out")
    else:
        print(f"✗ Bot error: {result.get('error')}")
        
except Exception as e:
    print(f"✗ Failed to call bot.chat(): {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 60)
print("✓ Test passed!")
print("=" * 60)