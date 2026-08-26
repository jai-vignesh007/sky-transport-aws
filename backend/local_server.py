"""
Local Testing Server

Runs recommender + bot logic locally without AWS Lambda.
Allows frontend to test full flow: form → recommendations → chat

Run with:
  cd backend
  python3 local_server.py

Then frontend calls http://localhost:5001
"""

import json
import sys
import os
from pathlib import Path
from decimal import Decimal
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Add src to path
src_path = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_path))

from flask import Flask, request, jsonify
from flask_cors import CORS
from recommender import get_recommendations, get_total_cost
from lambda_recommender import lambda_handler as recommender_handler
from lambda_bot import lambda_handler as bot_handler

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend


class DecimalEncoder(json.JSONEncoder):
    """Handle Decimal objects from DynamoDB"""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Local test server running'})


@app.route('/recommend', methods=['POST', 'OPTIONS'])
def recommend():
    """
    Recommender endpoint
    
    POST /recommend
    Body: {state, fleet_size, operation_type, gvwr, cargo_type}
    """
    
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        data = request.get_json()
        
        # Create Lambda-style event
        event = {
            'body': json.dumps(data)
        }
        
        # Call Lambda handler
        response = recommender_handler(event, None)
        
        # Parse response
        status_code = response['statusCode']
        body = json.loads(response['body'])
        
        return jsonify(body), status_code
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/bot', methods=['POST', 'OPTIONS'])
def bot():
    """
    Bot endpoint
    
    POST /bot
    Body: {question, profile, recommendations}
    """
    
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        data = request.get_json()
        
        # Create Lambda-style event
        event = {
            'body': json.dumps(data)
        }
        
        # Call Lambda handler
        response = bot_handler(event, None)
        
        # Parse response
        status_code = response['statusCode']
        body = json.loads(response['body'])
        
        return jsonify(body), status_code
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/test', methods=['GET'])
def test():
    """Test endpoint - returns sample recommendation"""
    try:
        profile = {
            'state': 'CA',
            'fleet_size': 2,
            'operation_type': 'interstate',
            'gvwr': 80000,
            'cargo_type': 'general'
        }
        
        recs = get_recommendations(profile)
        
        # Convert Decimal to float
        for rec in recs:
            rec['cost'] = float(rec['cost'])
        
        total_cost = float(get_total_cost(recs))
        
        return jsonify({
            'success': True,
            'message': 'Test recommendation generated',
            'profile': profile,
            'recommendations': recs,
            'total_cost': total_cost,
            'service_count': len(recs)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    print("=" * 60)
    print("Sky Transport Local Test Server")
    print("=" * 60)
    print()
    print("✓ Recommender endpoint:  http://localhost:5001/recommend")
    print("✓ Bot endpoint:          http://localhost:5001/bot")
    print("✓ Health check:          http://localhost:5001/health")
    print("✓ Test endpoint:         http://localhost:5001/test")
    print()
    print("Endpoints ready for frontend (localhost:3000)")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print()
    
    app.run(host='localhost', port=5001, debug=True)