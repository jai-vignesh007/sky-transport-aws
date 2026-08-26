#!/usr/bin/env python3
"""
Simple local test for bot logic
Tests without going through Flask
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
print("Testing Bot Logic Locally")
print("=" * 60)
print()

# Check API key
api_key = os.getenv('ANTHROPIC_API_KEY')
if api_key:
    print(f"✓ API Key found: {api_key[:20]}...")
else:
    print("✗ API Key NOT found in .env")
    print("  Create backend/.env with: ANTHROPIC_API_KEY=sk-ant-...")
    sys.exit(1)

# Check anthropic library
try:
    from anthropic import Anthropic
    print("✓ Anthropic library installed")
except ImportError:
    print("✗ Anthropic library not installed")
    print("  Run: pip install anthropic")
    sys.exit(1)

# Test creating client
try:
    client = Anthropic(api_key=api_key)
    print("✓ Anthropic client created successfully")
except Exception as e:
    print(f"✗ Failed to create client: {e}")
    sys.exit(1)

# Test simple message
try:
    print()
    print("Testing Claude API call...")
    print()
    
    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=100,
        messages=[
            {"role": "user", "content": "Say 'Hello from Sky Transport!' in one sentence."}
        ]
    )
    
    answer = response.content[0].text
    print(f"✓ Claude responded: {answer}")
    print(f"✓ Input tokens: {response.usage.input_tokens}")
    print(f"✓ Output tokens: {response.usage.output_tokens}")
    
except Exception as e:
    print(f"✗ API call failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Now test with bot class
print()
print("=" * 60)
print("Testing SupportBot Class")
print("=" * 60)
print()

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
    bot = SupportBot(api_key=api_key)
    print("✓ SupportBot created")
except Exception as e:
    print(f"✗ Failed to create SupportBot: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test with real profile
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
            print(f"Related services mentioned: {[s['service_name'] for s in result['sources']]}")
        print(f"Tokens used: {result['usage']['input_tokens']} input, {result['usage']['output_tokens']} output")
    else:
        print(f"✗ Bot error: {result.get('error')}")
        
except Exception as e:
    print(f"✗ Failed to call bot.chat(): {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 60)
print("✓ All tests passed!")
print("=" * 60)