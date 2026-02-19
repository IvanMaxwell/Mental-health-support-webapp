import unittest
import os
import sys
from unittest.mock import MagicMock, patch

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Mock Django settings BEFORE importing engine
from django.conf import settings
if not settings.configured:
    settings.configure(
        GEMINI_API_KEY='fake-key',
        GEMINI_MODEL_NAME='gemini-2.0-flash',
        DEBUG=True
    )

from ai_engine.engine import AIEngine

class TestEmotionDetectionStrict(unittest.TestCase):
    def setUp(self):
        # Patch the Client to avoid real API initialization
        with patch('google.genai.Client'):
            self.engine = AIEngine()

    @patch('google.genai.Client')
    def test_detection_parsing_logic(self, mock_client_class):
        """Verify that the engine correctly parses various AI response formats."""
        # Force the engine instance to use this specific mock client
        mock_client = mock_client_class.return_value
        self.engine.client = mock_client
        
        # Scenario 1: Perfect JSON Response
        mock_response = MagicMock()
        mock_response.text = '{"emotion": "luna", "confidence": 0.95}'
        mock_client.models.generate_content.return_value = mock_response
        
        emotion, conf = self.engine.detect_emotion(text="I am very sad today")
        self.assertEqual(emotion, 'luna')
        self.assertEqual(conf, 0.95)

        # Scenario 2: Mapped Emotion (Anger -> Ember)
        mock_response.text = '{"emotion": "anger", "confidence": 0.8}'
        emotion, conf = self.engine.detect_emotion(text="I am angry")
        self.assertEqual(emotion, 'ember') # Should be mapped to persona key
        self.assertEqual(conf, 0.8)

        # Scenario 3: Malformed JSON Fallback
        mock_response.text = 'The emotion is definitely SAGE with confidence 0.7'
        emotion, conf = self.engine.detect_emotion(text="I'm scared")
        self.assertEqual(emotion, 'sage')
        self.assertEqual(conf, 0.4) # Fallback confidence

    def test_real_world_multimodal_integration(self):
        """
        Verify the structure of the prompt and contents sent to Gemini.
        This ensures we don't regress on multimodal support.
        """
        with patch.object(self.engine.client.models, 'generate_content') as mock_gen:
            mock_res = MagicMock()
            mock_res.text = '{"emotion": "sunny", "confidence": 0.99}'
            mock_gen.return_value = mock_res
            
            # Test with text and image
            self.engine.detect_emotion(text="happy", image_base64="data:image/jpeg;base64,AAAA")
            
            # Check the call arguments
            args, kwargs = mock_gen.call_args
            contents = kwargs['contents']
            
            # Verify structure: Prompt, Text, Image Part
            self.assertTrue(any("JSON" in str(c) for c in contents))
            self.assertTrue(any("happy" in str(c) for c in contents))
            self.assertTrue(any("inline_data" in str(c) for c in contents))

if __name__ == '__main__':
    unittest.main()
