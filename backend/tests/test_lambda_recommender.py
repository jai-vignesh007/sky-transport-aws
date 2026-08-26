"""
Tests for AWS Lambda Recommender Function

Test the Lambda handler directly without deploying to AWS
"""

import json
import pytest
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))

# Import the Lambda handler
sys.path.insert(0, str(Path(__file__).parent.parent))
from lambda_recommender import lambda_handler


class TestLambdaBasics:
    """Test basic Lambda function behavior"""
    
    def test_lambda_handles_valid_request(self):
        """Test Lambda with valid customer profile"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 2,
                'operation_type': 'interstate',
                'gvwr': 80000,
                'cargo_type': 'general'
            })
        }
        context = {}
        
        response = lambda_handler(event, context)
        
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert body['success'] == True
        assert 'recommendations' in body
        assert len(body['recommendations']) > 0
    
    def test_lambda_response_structure(self):
        """Test that Lambda response has correct structure"""
        event = {
            'body': json.dumps({
                'state': 'TX',
                'fleet_size': 1,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        
        # Check response structure
        assert 'statusCode' in response
        assert 'headers' in response
        assert 'body' in response
        assert response['headers']['Content-Type'] == 'application/json'
        assert response['headers']['Access-Control-Allow-Origin'] == '*'
    
    def test_lambda_body_is_json(self):
        """Test that Lambda body is valid JSON"""
        event = {
            'body': json.dumps({
                'state': 'FL',
                'fleet_size': 1,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        body = json.loads(response['body'])
        
        assert isinstance(body, dict)
        assert 'success' in body


class TestLambdaProfiles:
    """Test Lambda with different customer profiles"""
    
    def test_california_interstate_profile(self):
        """Test CA interstate carrier"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 5,
                'operation_type': 'interstate',
                'gvwr': 80000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        body = json.loads(response['body'])
        
        assert body['success'] == True
        assert body['service_count'] > 15
        assert body['total_cost'] > 0
    
    def test_texas_intrastate_profile(self):
        """Test TX intrastate carrier"""
        event = {
            'body': json.dumps({
                'state': 'TX',
                'fleet_size': 2,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        body = json.loads(response['body'])
        
        assert body['success'] == True
        assert body['service_count'] > 0
    
    def test_hazmat_cargo_profile(self):
        """Test carrier with hazmat cargo"""
        event = {
            'body': json.dumps({
                'state': 'AZ',
                'fleet_size': 1,
                'operation_type': 'interstate',
                'gvwr': 80000,
                'cargo_type': 'hazmat'
            })
        }
        
        response = lambda_handler(event, {})
        body = json.loads(response['body'])
        
        assert body['success'] == True
        # Should include hazmat services
        service_ids = [r['service_id'] for r in body['recommendations']]
        assert 'HAZMAT_LICENSE' in service_ids


class TestLambdaErrorHandling:
    """Test Lambda error handling"""
    
    def test_missing_required_field(self):
        """Test error when required field is missing"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 1,
                # Missing operation_type
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert body['success'] == False
        assert 'error' in body
    
    def test_invalid_operation_type(self):
        """Test error with invalid operation_type"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 1,
                'operation_type': 'invalid',
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert body['success'] == False
    
    def test_invalid_cargo_type(self):
        """Test error with invalid cargo_type"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 1,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'invalid_cargo'
            })
        }
        
        response = lambda_handler(event, {})
        
        assert response['statusCode'] == 400
    
    def test_invalid_json_body(self):
        """Test error with malformed JSON"""
        event = {
            'body': 'not valid json'
        }
        
        response = lambda_handler(event, {})
        
        # Should handle gracefully
        assert response['statusCode'] in [400, 500]
    
    def test_empty_body(self):
        """Test error with empty body"""
        event = {
            'body': json.dumps({})
        }
        
        response = lambda_handler(event, {})
        
        assert response['statusCode'] == 400


class TestLambdaResponseContent:
    """Test Lambda response content"""
    
    def test_response_includes_recommendations(self):
        """Test that response includes recommendations array"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 1,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        body = json.loads(response['body'])
        
        assert 'recommendations' in body
        assert isinstance(body['recommendations'], list)
        assert len(body['recommendations']) > 0
    
    def test_each_recommendation_has_details(self):
        """Test that each recommendation has required fields"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 1,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        body = json.loads(response['body'])
        
        required_fields = ['service_id', 'name', 'priority', 'deadline', 'cost', 'reason']
        
        for rec in body['recommendations']:
            for field in required_fields:
                assert field in rec, f"Missing {field} in recommendation"
    
    def test_response_includes_summary(self):
        """Test that response includes summary data"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 2,
                'operation_type': 'interstate',
                'gvwr': 80000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        body = json.loads(response['body'])
        
        assert 'summary' in body
        summary = body['summary']
        assert summary['fleet_size'] == 2
        assert summary['operation_type'] == 'interstate'
        assert summary['total_services_needed'] > 0
        assert summary['estimated_total_cost'] > 0
    
    def test_response_includes_total_cost(self):
        """Test that response includes total cost"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 1,
                'operation_type': 'interstate',
                'gvwr': 80000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        body = json.loads(response['body'])
        
        assert 'total_cost' in body
        assert body['total_cost'] > 0


class TestLambdaInputHandling:
    """Test Lambda input handling variations"""
    
    def test_string_fleet_size_converted(self):
        """Test that string numbers are handled"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': '2',  # String instead of int
                'operation_type': 'interstate',
                'gvwr': 80000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        
        # Should handle gracefully (either convert or error)
        assert response['statusCode'] in [200, 400]
    
    def test_dict_body_not_string(self):
        """Test when body is already a dict (not JSON string)"""
        event = {
            'body': {
                'state': 'CA',
                'fleet_size': 1,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'general'
            }
        }
        
        response = lambda_handler(event, {})
        
        assert response['statusCode'] == 200


class TestLambdaCorsHeaders:
    """Test CORS headers"""
    
    def test_cors_headers_present(self):
        """Test that CORS headers are in response"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 1,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        
        assert 'Access-Control-Allow-Origin' in response['headers']
        assert response['headers']['Access-Control-Allow-Origin'] == '*'
    
    def test_content_type_header(self):
        """Test that Content-Type is application/json"""
        event = {
            'body': json.dumps({
                'state': 'CA',
                'fleet_size': 1,
                'operation_type': 'intrastate',
                'gvwr': 33000,
                'cargo_type': 'general'
            })
        }
        
        response = lambda_handler(event, {})
        
        assert response['headers']['Content-Type'] == 'application/json'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])