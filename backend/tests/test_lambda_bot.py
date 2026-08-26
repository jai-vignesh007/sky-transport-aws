"""
Tests for Support Bot Lambda Function

Mock Claude API calls for testing without using API quota
"""

import json
import pytest
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add src to path
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))

# Import handler
sys.path.insert(0, str(Path(__file__).parent.parent))
from lambda_bot import lambda_handler, SupportBot


# Sample profiles and recommendations for testing
SAMPLE_PROFILE = {
    'state': 'CA',
    'fleet_size': 2,
    'operation_type': 'interstate',
    'gvwr': 80000,
    'cargo_type': 'general'
}

SAMPLE_RECOMMENDATIONS = [
    {
        'service_id': 'DOT_NUMBER',
        'name': 'US DOT Number',
        'priority': 1,
        'deadline': 'ASAP',
        'cost': 0
    },
    {
        'service_id': 'MC_AUTHORITY',
        'name': 'MC Authority',
        'priority': 2,
        'deadline': 'Before interstate',
        'cost': 300
    },
    {
        'service_id': 'FORM_2290',
        'name': 'Form 2290',
        'priority': 6,
        'deadline': 'July-Aug',
        'cost': 100
    },
    {
        'service_id': 'CARB_ARB_CERTIFICATE',
        'name': 'CARB ARB Certificate',
        'priority': 7,
        'deadline': '12/31',
        'cost': 250
    }
]


class TestSupportBotBasics:
    """Test basic support bot functionality"""
    
    @patch('lambda_bot.Anthropic')
    def test_bot_initializes(self, mock_anthropic):
        """Test that bot initializes without error"""
        bot = SupportBot()
        assert bot is not None
        assert bot.conversation_history == []
    
    @patch('lambda_bot.Anthropic')
    def test_bot_chat_returns_answer(self, mock_anthropic):
        """Test that bot returns an answer"""
        # Mock the Anthropic API
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Yes, you need Form 2290 because your GVW is 80,000 lbs.")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        result = bot.chat("Do I need Form 2290?", SAMPLE_PROFILE, SAMPLE_RECOMMENDATIONS)
        
        assert result['success'] == True
        assert 'answer' in result
        assert result['answer'] is not None
        assert len(result['answer']) > 0
    
    @patch('lambda_bot.Anthropic')
    def test_bot_response_structure(self, mock_anthropic):
        """Test response has required fields"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Test answer")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        result = bot.chat("Test question", SAMPLE_PROFILE, SAMPLE_RECOMMENDATIONS)
        
        assert 'answer' in result
        assert 'confidence' in result
        assert 'sources' in result
        assert 'usage' in result
        assert isinstance(result['sources'], list)


class TestBotQuestions:
    """Test bot answering different questions"""
    
    @patch('lambda_bot.Anthropic')
    def test_bot_answers_form_2290_question(self, mock_anthropic):
        """Test bot answers Form 2290 question"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Yes, Form 2290 is required for your 80,000 lb vehicle. Due July-Aug annually.")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        result = bot.chat("Do I need Form 2290?", SAMPLE_PROFILE, SAMPLE_RECOMMENDATIONS)
        
        assert result['success'] == True
        assert 'Form 2290' in result['answer'] or 'form 2290' in result['answer'].lower()
    
    @patch('lambda_bot.Anthropic')
    def test_bot_answers_carb_question(self, mock_anthropic):
        """Test bot answers CARB requirement question"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Yes, CARB ARB Certificate is required in California for vehicles over 14,000 lbs GVW. Deadline 12/31 annually.")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        result = bot.chat("What about CARB requirements?", SAMPLE_PROFILE, SAMPLE_RECOMMENDATIONS)
        
        assert result['success'] == True
    
    @patch('lambda_bot.Anthropic')
    def test_bot_maintains_conversation_history(self, mock_anthropic):
        """Test that bot maintains conversation history"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Test answer")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        
        # First question
        bot.chat("First question?", SAMPLE_PROFILE)
        assert len(bot.conversation_history) == 2  # user + assistant
        
        # Second question
        bot.chat("Follow-up question?", SAMPLE_PROFILE)
        assert len(bot.conversation_history) == 4  # 2 more messages


class TestLambdaHandler:
    """Test Lambda handler"""
    
    @patch('lambda_bot.Anthropic')
    def test_lambda_handles_question(self, mock_anthropic):
        """Test Lambda handler with valid question"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Test answer to your question")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        event = {
            'body': json.dumps({
                'question': 'Do I need Form 2290?',
                'profile': SAMPLE_PROFILE,
                'recommendations': SAMPLE_RECOMMENDATIONS
            })
        }
        
        response = lambda_handler(event, {})
        
        assert response['statusCode'] == 200
        body = json.loads(response['body'])
        assert body['success'] == True
        assert 'answer' in body
    
    @patch('lambda_bot.Anthropic')
    def test_lambda_error_missing_question(self, mock_anthropic):
        """Test Lambda error when question missing"""
        event = {
            'body': json.dumps({
                'profile': SAMPLE_PROFILE
                # Missing question
            })
        }
        
        response = lambda_handler(event, {})
        
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert body['success'] == False
    
    @patch('lambda_bot.Anthropic')
    def test_lambda_cors_headers(self, mock_anthropic):
        """Test CORS headers in response"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Test answer")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        event = {
            'body': json.dumps({
                'question': 'Test question?',
                'profile': SAMPLE_PROFILE
            })
        }
        
        response = lambda_handler(event, {})
        
        assert 'Access-Control-Allow-Origin' in response['headers']
        assert response['headers']['Content-Type'] == 'application/json'


class TestBotContextBuilding:
    """Test that bot uses context correctly"""
    
    @patch('lambda_bot.Anthropic')
    def test_bot_uses_profile_context(self, mock_anthropic):
        """Test that Claude receives profile context"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Answer using context")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        bot.chat("Question?", SAMPLE_PROFILE, SAMPLE_RECOMMENDATIONS)
        
        # Verify Claude was called with proper context
        assert mock_client.messages.create.called
        call_args = mock_client.messages.create.call_args
        
        # Check that system prompt includes knowledge and context
        system_prompt = call_args.kwargs['system']
        assert 'COMPLIANCE KNOWLEDGE' in system_prompt or 'CUSTOMER PROFILE' in system_prompt
    
    @patch('lambda_bot.Anthropic')
    def test_bot_identifies_service_sources(self, mock_anthropic):
        """Test that bot identifies mentioned services"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Form 2290 and MC Authority are both required")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        result = bot.chat("What do I need?", SAMPLE_PROFILE, SAMPLE_RECOMMENDATIONS)
        
        # Should identify at least one service source
        assert isinstance(result['sources'], list)


class TestErrorHandling:
    """Test error handling"""
    
    def test_lambda_handles_invalid_json(self):
        """Test Lambda handles malformed JSON"""
        event = {
            'body': 'not valid json'
        }
        
        response = lambda_handler(event, {})
        
        # Should handle gracefully
        assert response['statusCode'] in [400, 500]
    
    @patch('lambda_bot.Anthropic')
    def test_bot_handles_api_error(self, mock_anthropic):
        """Test bot handles Claude API errors gracefully"""
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = Exception("API Error")
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        result = bot.chat("Question?", SAMPLE_PROFILE)
        
        assert result['success'] == False
        assert 'error' in result


class TestConversationFlow:
    """Test multi-turn conversation"""
    
    @patch('lambda_bot.Anthropic')
    def test_conversation_with_context(self, mock_anthropic):
        """Test that bot remembers context across messages"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="Answer 1")]
        mock_response.usage.input_tokens = 100
        mock_response.usage.output_tokens = 50
        mock_client.messages.create.return_value = mock_response
        
        mock_anthropic.return_value = mock_client
        
        bot = SupportBot()
        
        # First message
        result1 = bot.chat("What's my first priority?", SAMPLE_PROFILE)
        assert result1['success'] == True
        
        # Second message should remember first
        mock_response.content = [MagicMock(text="Answer 2")]
        result2 = bot.chat("How much will that cost?", SAMPLE_PROFILE)
        assert result2['success'] == True
        
        # Verify conversation history grows
        assert len(bot.conversation_history) > 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])