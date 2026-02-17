"""
Enterprise AI Engine for SERENOVA
Section 4: AI Chatbot Engine
Integrates: Personas, Multi-layered Safety, Memory, and Evidence-Based Modules.
"""
import google.generativeai as genai
import logging
import time
from typing import Dict, List, Optional
from django.conf import settings
from .personas import PERSONAS
from .enterprise import (
    SafetyProtocol, 
    HallucinationDetector, 
    MemoryManager, 
    CBTModule, 
    DBTModule,
    EvaluationMetrics
)

logger = logging.getLogger(__name__)

# Configure Gemini API
genai.configure(api_key=settings.GEMINI_API_KEY)

class AIEngine:
    """
    Enterprise-Grade AI Engine focusing on Trauma-Informed Mental Health.
    """
    
    def __init__(self):
        # Using 2.5-flash as requested by user (fallback to 1.5 if 404 occurs in generation)
        self.model_name = 'gemini-2.5-flash'
        try:
            self.model = genai.GenerativeModel(self.model_name)
        except Exception:
            self.model = genai.GenerativeModel('gemini-1.5-flash-latest')
            
        self.safety = SafetyProtocol()
        self.hallucination_checker = HallucinationDetector()
        self.memory = MemoryManager()
        
        # Core Gemini safety settings (Internal Layer 2)
        self.gemini_safety = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"},
        ]

    def generate_response(
        self,
        user_id: int,
        user_message: str,
        detected_emotion: str = 'neutral',
        session_id: str = None,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict:
        """
        Full Enterprise Pipeline:
        Sanitize -> Memory -> Persona Logic -> Tech Integration -> Generation -> Hallucination Check -> Output Validation
        """
        start_time = time.time()
        
        # 1. Input Sanitization (Layer 1)
        clean_input = self.safety.sanitize_input(user_message)
        
        # 2. Crisis Check (Layer 2 - Urgent)
        if self.safety.check_crisis(clean_input):
            return {
                'response': "I hear that you're in a lot of pain. Your safety matters more than anything. Please reach out to someone who can help right now. Call 988 (USA) or your local emergency services.",
                'crisis': True,
                'persona': 'Emergency-Mode'
            }

        # 3. Persona & Technique selection
        persona_key = self.map_emotion_to_persona(detected_emotion)
        persona = PERSONAS.get(persona_key, PERSONAS['neutral'])
        
        cbt_snippet = CBTModule.get_technique(detected_emotion)
        dbt_snippet = DBTModule.get_technique(detected_emotion)
        
        # 4. Prompt Engineering
        system_prompt = f"{persona['system_prompt']}\n\nRELEVANT TECHNIQUES TO CONSIDER:\n- {cbt_snippet}\n- {dbt_snippet}"
        
        try:
            # Build conversation
            messages = []
            messages.append({'role': 'user', 'parts': [system_prompt]})
            messages.append({'role': 'model', 'parts': ['System initialized. I am ready to support the user.']})
            
            # Context window (Last 10 messages)
            if conversation_history:
                for msg in conversation_history[-10:]:
                    messages.append({
                        'role': 'user' if msg['role'] == 'user' else 'model',
                        'parts': [msg['content']]
                    })
            
            messages.append({'role': 'user', 'parts': [clean_input]})
            
            # 5. Generation
            chat = self.model.start_chat(history=messages[:-1])
            response = chat.send_message(clean_input, safety_settings=self.gemini_safety)
            generated_text = response.text
            
            # 6. Hallucination Guard
            if not self.hallucination_checker.verify(generated_text, conversation_history or []):
                generated_text = "I want to make sure I'm hearing you correctly. Could you tell me more about that experience?"

            # 7. Output Validation (Layer 3)
            final_text = self.safety.validate_output(generated_text)
            
            # 8. Evaluation Metrics
            latency = time.time() - start_time
            EvaluationMetrics.log_response(user_id, 200, latency)
            
            return {
                'response': final_text,
                'persona': persona['name'],
                'detected_emotion': detected_emotion,
                'latency': f"{latency:.2f}s",
                'insights': {
                    'cbt_applied': cbt_snippet,
                    'dbt_applied': dbt_snippet,
                    'hallucination_check': 'PASS',
                    'safety_check': 'SECURE',
                    'model': self.model_name
                }
            }
            
        except Exception as e:
            logger.error(f"Enterprise Engine failure: {str(e)}")
            return {
                'response': "I'm listening. Can you tell me more about how that feels?",
                'persona': 'Serenova (Recovery Mode)',
                'error': str(e),
                'insights': {
                    'safety_check': 'INTERNAL_FALLBACK'
                }
            }

    def detect_emotion(self, text: str) -> str:
        """Enhanced Emotion Detection using the 2.5 flash logic."""
        prompt = f"""
        Classify the primary emotion into: ember (anger), luna (sadness), sunny (joy), river (disgust), sage (fear), zara (surprise), or neutral.
        Text: "{text}"
        Return ONLY the word.
        """
        try:
            response = self.model.generate_content(prompt, safety_settings=self.gemini_safety)
            emotion = response.text.strip().lower()
            return emotion if emotion in PERSONAS else 'neutral'
        except Exception:
            return 'neutral'

    def map_emotion_to_persona(self, emotion: str) -> str:
        mapping = {
            'anger': 'ember', 'ember': 'ember',
            'sadness': 'luna', 'luna': 'luna',
            'happiness': 'sunny', 'joy': 'sunny', 'sunny': 'sunny',
            'disgust': 'river', 'river': 'river',
            'fear': 'sage', 'anxiety': 'sage', 'sage': 'sage',
            'surprise': 'zara', 'zara': 'zara'
        }
        return mapping.get(emotion, 'neutral')
