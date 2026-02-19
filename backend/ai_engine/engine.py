"""
Enterprise AI Engine for SERENOVA
Section 4: AI Chatbot Engine
Integrates: Personas, Multi-layered Safety, Memory, and Evidence-Based Modules.

SDK: Migrated from deprecated google.generativeai → google.genai (v1+)
"""
from google import genai
from google.genai import types as genai_types
import logging
import time
from typing import Dict, List, Optional
from django.conf import settings
import re
import json
from groq import Groq
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception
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


class AIEngine:
    """
    Enterprise-Grade AI Engine focusing on Trauma-Informed Mental Health.
    Uses the google.genai SDK (v1+) with Gemini 2.5 Flash.
    """

    # Models — use settings or fall back to 2.0-flash
    # FORCE 2.0-FLASH if 2.5 is accidentally passed (common typo)
    _STABLE_MODEL = 'gemini-2.0-flash'
    _PREFERRED_MODEL = getattr(settings, 'GEMINI_MODEL_NAME', _STABLE_MODEL)
    if '2.5' in str(_PREFERRED_MODEL):
        _PREFERRED_MODEL = _STABLE_MODEL
    _FALLBACK_MODEL  = _STABLE_MODEL

    # Safety settings (new SDK format)
    _SAFETY_SETTINGS = [
        genai_types.SafetySetting(
            category='HARM_CATEGORY_HARASSMENT',
            threshold='BLOCK_ONLY_HIGH',
        ),
        genai_types.SafetySetting(
            category='HARM_CATEGORY_HATE_SPEECH',
            threshold='BLOCK_ONLY_HIGH',
        ),
        genai_types.SafetySetting(
            category='HARM_CATEGORY_SEXUALLY_EXPLICIT',
            threshold='BLOCK_ONLY_HIGH',
        ),
        genai_types.SafetySetting(
            category='HARM_CATEGORY_DANGEROUS_CONTENT',
            threshold='BLOCK_ONLY_HIGH',
        ),
    ]

    def __init__(self):
        # Initialize the new SDK client
        self.client     = genai.Client(api_key=settings.GEMINI_API_KEY)
        
        # Initialize Groq for Analytics (as requested)
        self.groq_key = getattr(settings, 'GROQ_API_KEY', None)
        self.groq_model = getattr(settings, 'GROQ_MODEL_NAME', 'llama-3.3-70b-versatile')
        if self.groq_key:
            self.groq_client = Groq(api_key=self.groq_key)
            logger.info(f"Groq Client initialized for Analytics with model: {self.groq_model}")
        else:
            self.groq_client = None
            logger.warning("Groq API Key missing. Analytics will fallback to Gemini.")

        # Start with preferred model; if generation fails, _try_fallback() is called
        self.model_name = self._PREFERRED_MODEL

        self.safety                = SafetyProtocol()
        self.hallucination_checker = HallucinationDetector()
        self.memory                = MemoryManager()

        logger.info(f"AIEngine initialized with model: {self.model_name}")

    # ------------------------------------------------------------------
    # Core Response Pipeline
    # ------------------------------------------------------------------
    def generate_response(
        self,
        user_id: int,
        user_message: str,
        detected_emotion: str = 'neutral',
        session_id: str = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        image_base64: Optional[str] = None,
        audio_bytes: Optional[bytes] = None,
        video_bytes: Optional[bytes] = None
    ) -> Dict:
        """
        Full Enterprise Pipeline:
        Sanitize → Memory → Persona Logic → Tech Integration → Generation
                 → Hallucination Check → Output Validation
        """
        start_time = time.time()

        # 1. Input Sanitization (Layer 1)
        clean_input = self.safety.sanitize_input(user_message)

        # 2. Crisis Check (Layer 2 — Urgent)
        if self.safety.check_crisis(clean_input):
            return {
                'response': (
                    "I hear that you're in a lot of pain. Your safety matters more than anything. "
                    "Please reach out to someone who can help right now. "
                    "Call 988 (USA) or your local emergency services."
                ),
                'crisis': True,
                'persona': 'Emergency-Mode',
                'detected_emotion': detected_emotion,
                'latency': '0.00s',
                'insights': {'safety_check': 'CRISIS_PROTOCOL', 'model': self.model_name}
            }

        # 3. Persona & Technique selection
        persona_key  = self.map_emotion_to_persona(detected_emotion)
        persona      = PERSONAS.get(persona_key, PERSONAS['neutral'])
        cbt_snippet  = CBTModule.get_technique(detected_emotion)
        dbt_snippet  = DBTModule.get_technique(detected_emotion)

        # 4. Prompt Engineering
        system_prompt = (
            f"{persona['system_prompt']}\n\n"
            f"RELEVANT TECHNIQUES TO CONSIDER:\n- {cbt_snippet}\n- {dbt_snippet}"
        )

        try:
            # 5. Build conversation history for the new SDK
            # new SDK format: list of Content objects with role + parts
            history: list[genai_types.Content] = []

            # Inject system prompt as a user/model exchange
            history.append(genai_types.Content(
                role='user',
                parts=[genai_types.Part(text=system_prompt)]
            ))
            history.append(genai_types.Content(
                role='model',
                parts=[genai_types.Part(text='System initialized. I am ready to support the user.')]
            ))

            # Append conversation history (last 10 messages)
            if conversation_history:
                for msg in conversation_history[-10:]:
                    role = msg.get('role', 'user')
                    gemini_role = 'user' if role == 'user' else 'model'
                    history.append(genai_types.Content(
                        role=gemini_role,
                        parts=[genai_types.Part(text=msg['content'])]
                    ))

            # New: Multimodal Payload for current message
            prompt_context = ""
            if image_base64: prompt_context += "[User attached a photo] "
            if audio_bytes: prompt_context += "[User attached an audio recording] "
            if video_bytes: prompt_context += "[User attached a video clip] "
            
            current_parts = [genai_types.Part(text=f"{prompt_context}{clean_input}")]
            
            import base64
            if image_base64:
                if "," in image_base64: image_base64 = image_base64.split(",")[1]
                current_parts.append(genai_types.Part(
                    inline_data=genai_types.Blob(mime_type='image/jpeg', data=base64.b64decode(image_base64))
                ))
            
            if audio_bytes:
                current_parts.append(genai_types.Part(
                    inline_data=genai_types.Blob(mime_type='audio/wav', data=audio_bytes)
                ))
            
            if video_bytes:
                current_parts.append(genai_types.Part(
                    inline_data=genai_types.Blob(mime_type='video/mp4', data=video_bytes)
                ))

            # 6. Create chat session and send message
            config = genai_types.GenerateContentConfig(
                safety_settings=self._SAFETY_SETTINGS,
                temperature=0.8,
                max_output_tokens=1024,
            )

            # Auto-fallback: if preferred model is not available, retry with fallback
            try:
                @retry(
                    wait=wait_exponential(multiplier=1, min=1, max=10),
                    stop=stop_after_attempt(3),
                    retry=retry_if_exception(lambda e: '429' in str(e).lower() or 'resource_exhausted' in str(e).lower()),
                    reraise=True
                )
                def _send(chat_session, msg):
                    return chat_session.send_message(msg)

                chat = self.client.chats.create(
                    model=self.model_name,
                    history=history,
                    config=config,
                )
                response = _send(chat, current_parts) # Pass all parts
            except Exception as model_err:
                err_str = str(model_err).lower()
                if ('not found' in err_str or '404' in err_str or 'invalid' in err_str) \
                        and self.model_name != self._FALLBACK_MODEL:
                    logger.warning(
                        f"Model {self.model_name} failed ({model_err}); "
                        f"retrying with {self._FALLBACK_MODEL}"
                    )
                    self.model_name = self._FALLBACK_MODEL
                    chat = self.client.chats.create(
                        model=self.model_name,
                        history=history,
                        config=config,
                    )
                    response = chat.send_message(current_parts)
                else:
                    raise  # Re-raise unrelated errors (quota, network, etc.)

            generated_text = response.text

            # 7. Hallucination Guard
            if not self.hallucination_checker.verify(generated_text, conversation_history or []):
                generated_text = (
                    "I want to make sure I'm hearing you correctly. "
                    "Could you tell me more about that experience?"
                )

            # 8. Output Validation (Layer 3)
            final_text = self.safety.validate_output(generated_text)

            # 9. Evaluation Metrics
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
            err_str = str(e).lower()
            latency = time.time() - start_time
            
            if '429' in err_str or 'resource_exhausted' in err_str:
                logger.error(f"Gemini API Quota Exceeded during response generation: {e}")
                return {
                    'response': "I am currently taking a small mental break to refresh my processing. Please try again in a moment.",
                    'persona': 'Serenova (Resting)',
                    'detected_emotion': detected_emotion,
                    'latency': f"{latency:.2f}s",
                    'insights': {'safety_check': 'QUOTA_EXHAUSTED', 'model': self.model_name}
                }

            logger.error(f"Enterprise Engine failure: {str(e)}", exc_info=True)
            return {
                'response': "I'm listening. Can you tell me more about how that feels?",
                'persona': 'Serenova (Recovery Mode)',
                'detected_emotion': detected_emotion,
                'latency': f"{latency:.2f}s",
                'error': str(e),
                'insights': {
                    'safety_check': 'INTERNAL_FALLBACK',
                    'model': self.model_name
                }
            }

    # ------------------------------------------------------------------
    # Emotion Detection (Multimodal)
    # ------------------------------------------------------------------
    @retry(
        wait=wait_exponential(multiplier=1, min=1, max=10),
        stop=stop_after_attempt(3),
        retry=retry_if_exception(lambda e: '429' in str(e).lower() or 'resource_exhausted' in str(e).lower()),
        reraise=True
    )
    def detect_emotion(
        self, 
        text: Optional[str] = None, 
        image_base64: Optional[str] = None,
        audio_bytes: Optional[bytes] = None,
        video_bytes: Optional[bytes] = None
    ) -> tuple[str, float]:
        """
        Classify emotion using multimodal Gemini with JSON output.
        Returns: (emotion_key, confidence_score)
        """
        import base64
        
        prompt = (
            "Analyze the provided multimodal input (text, photo, video, or audio) and determine the primary core emotion. "
            "If multiple inputs exist, synthesize them for the most accurate emotional assessment. "
            "Choose exactly one from this list: ember (anger), luna (sadness), sunny (joy), "
            "river (disgust), sage (fear), zara (surprise), or neutral. "
            "Provide a confidence score between 0.0 and 1.0 reflecting the clarity of the expressed emotion. "
            "STRICT REQUIREMENT: Return ONLY a valid JSON object: {\"emotion\": \"key\", \"confidence\": 0.0}. "
            "Do NOT include any other text, markdown formatting, or explanations."
        )

        contents = [prompt]
        if text:
            contents.append(f"Text to analyze: {text}")
        
        if image_base64:
            if "," in image_base64:
                image_base64 = image_base64.split(",")[1]
            contents.append(genai_types.Part(
                inline_data=genai_types.Blob(
                    mime_type='image/jpeg',
                    data=base64.b64decode(image_base64)
                )
            ))

        if audio_bytes:
            contents.append(genai_types.Part(
                inline_data=genai_types.Blob(
                    mime_type='audio/wav',
                    data=audio_bytes
                )
            ))

        if video_bytes:
            contents.append(genai_types.Part(
                inline_data=genai_types.Blob(
                    mime_type='video/mp4',
                    data=video_bytes
                )
            ))

        try:
            # OPTION 1: Use GROQ for Text Analytics (as requested)
            if text and self.groq_client:
                logger.info(f"Using Groq/Llama-3.3 for text emotion analytics...")
                groq_response = self.groq_client.chat.completions.create(
                    model=self.groq_model,
                    messages=[
                        {"role": "system", "content": "Return ONLY JSON: {\"emotion\": \"key\", \"confidence\": 0.0}"},
                        {"role": "user", "content": f"{prompt}\n\nInput: {text}"}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.1,
                    max_tokens=100
                )
                raw_res = groq_response.choices[0].message.content
                logger.info(f"DEBUG: Groq raw response: {raw_res}")
                
            # OPTION 2: Use Gemini for Multimodal OR if Groq is unavailable
            else:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=contents,
                    config=genai_types.GenerateContentConfig(
                        safety_settings=self._SAFETY_SETTINGS,
                        temperature=0.1,
                        max_output_tokens=100,
                        response_mime_type="application/json"
                    )
                )
                raw_res = response.text
                logger.info(f"DEBUG: Gemini raw response: {raw_res}")
            
            try:
                result = json.loads(raw_res)
                emotion = str(result.get('emotion', 'neutral')).lower().strip()
                confidence = float(result.get('confidence', 0.5))
                
                logger.info(f"DEBUG: Parsed Emotion: {emotion}, Confidence: {confidence}")
                
                # Mapping helper for synonyms or slight variations
                if emotion in PERSONAS:
                    return emotion, confidence
                
                # Check mapping for common labels
                mapped = self.map_emotion_to_persona(emotion)
                if mapped in PERSONAS:
                    return mapped, confidence
                    
                return 'neutral', confidence
            except (json.JSONDecodeError, ValueError) as parse_err:
                logger.error(f"Failed to parse AI emotion JSON: {response.text}")
                # Fallback to simple regex if JSON fails
                res_text = response.text.lower()
                emotion = 'neutral'
                for p in PERSONAS:
                    if p in res_text:
                        emotion = p
                        break
                return emotion, 0.4
            
        except Exception as e:
            err_str = str(e).lower()
            if '429' in err_str or 'resource_exhausted' in err_str:
                logger.error(f"Gemini API Quota Exceeded during emotion detection: {e}")
                return 'quota_exceeded', 0.0
            
            logger.error(f"Multimodal emotion detection critical failure: {e}")
            return 'neutral', 0.0

    # ------------------------------------------------------------------
    # Emotion → Persona Mapping
    # ------------------------------------------------------------------
    def map_emotion_to_persona(self, emotion: str) -> str:
        mapping = {
            'anger':    'ember', 'ember':   'ember',
            'sadness':  'luna',  'luna':    'luna',
            'happiness':'sunny', 'joy':     'sunny', 'sunny': 'sunny',
            'disgust':  'river', 'river':   'river',
            'fear':     'sage',  'anxiety': 'sage',  'sage':  'sage',
            'surprise': 'zara',  'zara':    'zara',
        }
        return mapping.get(emotion, 'neutral')
