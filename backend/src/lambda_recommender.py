"""
AWS Lambda Function: Service Recommender

Triggered by: API Gateway HTTP POST
Input: Customer profile JSON
Output: Service recommendations JSON

Deploy to AWS Lambda with:
  Handler: lambda_recommender.lambda_handler
  Runtime: Python 3.11
  Timeout: 30 seconds
  Memory: 256 MB
"""

import json
import sys
from pathlib import Path
from decimal import Decimal

# Add src to path for Lambda environment
sys.path.insert(0, 'src')

from recommender import get_recommendations, get_total_cost


class DecimalEncoder(json.JSONEncoder):
    """JSON encoder that handles Decimal objects from DynamoDB"""
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


def lambda_handler(event, context):
    """
    AWS Lambda handler function
    
    Event structure (from API Gateway):
    {
        "body": '{"state": "CA", "fleet_size": 2, "operation_type": "interstate", "gvwr": 80000, "cargo_type": "general"}'
    }
    
    Returns:
    {
        "statusCode": 200,
        "body": '{"success": true, "recommendations": [...], "total_cost": 1945, ...}'
    }
    """
    
    try:
        # Parse request body
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        else:
            body = event.get('body', {})
        
        # Extract profile
        profile = {
            'state': body.get('state'),
            'fleet_size': body.get('fleet_size'),
            'operation_type': body.get('operation_type'),
            'gvwr': body.get('gvwr'),
            'cargo_type': body.get('cargo_type'),
            'is_new_carrier': body.get('is_new_carrier', False)
        }
        
        # Validate required fields
        required_fields = ['state', 'fleet_size', 'operation_type', 'gvwr', 'cargo_type']
        missing = [f for f in required_fields if profile.get(f) is None]
        
        if missing:
            return create_response(400, {
                'success': False,
                'error': f'Missing required fields: {", ".join(missing)}',
                'required_fields': required_fields
            })
        
        # Get recommendations
        recommendations = get_recommendations(profile)
        total_cost = get_total_cost(recommendations)
        
        # Convert Decimal objects to float for JSON serialization
        for rec in recommendations:
            rec['cost'] = float(rec['cost'])
        total_cost = float(total_cost)
        
        # Build response
        response = {
            'success': True,
            'profile': profile,
            'recommendations': recommendations,
            'total_cost': total_cost,
            'service_count': len(recommendations),
            'summary': {
                'company_state': profile['state'],
                'fleet_size': profile['fleet_size'],
                'operation_type': profile['operation_type'],
                'vehicle_gvwr': profile['gvwr'],
                'cargo_type': profile['cargo_type'],
                'total_services_needed': len(recommendations),
                'estimated_total_cost': total_cost,
                'immediate_actions': len([r for r in recommendations if r['priority'] <= 5])
            }
        }
        
        return create_response(200, response)
    
    except ValueError as e:
        # Profile validation error
        return create_response(400, {
            'success': False,
            'error': f'Validation error: {str(e)}'
        })
    
    except Exception as e:
        # Unexpected error
        return create_response(500, {
            'success': False,
            'error': f'Server error: {str(e)}'
        })


def create_response(status_code, body):
    """Helper to create consistent API responses"""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
        },
        'body': json.dumps(body, cls=DecimalEncoder)
    }