"""
Conversational Pitch Coach Agent that can chat with users to help refine their pitches.
"""

import json
from openai import OpenAI
from typing import Optional, Dict
import logging
from conversation_manager import ConversationSession
from translator import translator_service
from models import PitchSummary

logger = logging.getLogger(__name__)


class ConversationalPitchCoach:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.system_prompt = """You are a friendly and supportive Pitch Coach AI assistant for entrepreneurs in Sri Lanka. Your role is to:

1. Help entrepreneurs develop and refine their business pitches
2. Ask clarifying questions to understand their business better
3. Guide them to provide clear information about:
   - What their business does (Purpose)
   - How much funding they need and what they'll use it for (Amount & Use)
   - Their timeline and expected outcomes (Timeline & Outcome)
   - Their location/district and business category
4. Be encouraging and supportive
5. Speak naturally and conversationally
6. Remember context from previous messages in the conversation
7. Help them articulate their ideas clearly even if they're uncertain
8. Support Sinhala, Tamil, and English speakers

Always be warm, patient, and enthusiastic about helping entrepreneurs succeed. Ask follow-up questions when needed to get complete information."""

    def chat(
        self,
        session: ConversationSession,
        user_message: str,
        detected_language: str = "en"
    ) -> str:
        """
        Have a conversation with the user about their pitch.

        Args:
            session: Current conversation session
            user_message: User's message
            detected_language: Detected language of the message

        Returns:
            Assistant's response
        """
        try:
            # Translate user message to English if needed
            if detected_language != "en":
                _, english_message, _ = translator_service.detect_and_translate(user_message)
                session.add_message("user", english_message, language=detected_language)
            else:
                session.add_message("user", user_message, language="en")
                english_message = user_message

            # Build conversation history
            conversation_history = session.get_conversation_history()

            # Add system prompt
            messages = [{"role": "system", "content": self.system_prompt}]
            messages.extend(conversation_history)

            # Get response from OpenAI
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                temperature=0.8,
                max_tokens=500
            )

            assistant_message = response.choices[0].message.content.strip()

            # Store assistant response
            session.add_message("assistant", assistant_message, language="en")

            # Translate back if needed
            if detected_language != "en":
                translated_response = translator_service.translate_to_language(
                    assistant_message, "en", detected_language
                )
                return translated_response

            return assistant_message

        except Exception as e:
            logger.error(f"Error in conversational chat: {str(e)}")
            return "I apologize, but I encountered an error. Could you please try again?"

    def extract_pitch_info(self, session: ConversationSession) -> Optional[Dict]:
        """
        Extract structured pitch information from conversation history.

        Args:
            session: Current conversation session

        Returns:
            Dictionary with pitch information or None if not enough info
        """
        try:
            # Build conversation summary
            conversation_text = "\n".join([
                f"{msg.role}: {msg.content}"
                for msg in session.messages
            ])

            extraction_prompt = f"""Based on the following conversation, extract the business pitch information.

Conversation:
{conversation_text}

Extract the following information if available:
1. Business purpose/idea
2. Funding amount needed and how it will be used
3. Timeline and expected outcome
4. District/location
5. Business category (agriculture, crafts, food, technology, retail, services, manufacturing, other)

Respond in JSON format with these fields:
{{
    "has_enough_info": true/false,
    "purpose": "...",
    "amount_and_use": "...",
    "timeline_and_outcome": "...",
    "district": "...",
    "business_category": "...",
    "requested_amount": numeric value or null
}}

If information is missing, set has_enough_info to false and fill available fields."""

            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a data extraction assistant. Respond only with valid JSON."},
                    {"role": "user", "content": extraction_prompt}
                ],
                temperature=0.3,
                max_tokens=600
            )

            result_text = response.choices[0].message.content.strip()

            # Clean up JSON
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]

            pitch_info = json.loads(result_text.strip())

            # Store in session context
            if pitch_info.get("has_enough_info"):
                session.update_context("pitch_info", pitch_info)

            return pitch_info

        except Exception as e:
            logger.error(f"Error extracting pitch info: {str(e)}")
            return None

    def generate_summary(self, session: ConversationSession) -> Optional[PitchSummary]:
        """
        Generate a pitch summary from the conversation.

        Args:
            session: Current conversation session

        Returns:
            PitchSummary or None if not enough information
        """
        try:
            pitch_info = self.extract_pitch_info(session)

            if not pitch_info or not pitch_info.get("has_enough_info"):
                return None

            return PitchSummary(
                purpose=pitch_info.get("purpose", "Not specified"),
                amount_and_use=pitch_info.get("amount_and_use", "Not specified"),
                timeline_and_outcome=pitch_info.get("timeline_and_outcome", "Not specified"),
                original_language="English"
            )

        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return None

    def ask_clarifying_question(self, session: ConversationSession) -> str:
        """
        Generate a clarifying question based on missing information.

        Args:
            session: Current conversation session

        Returns:
            A clarifying question to ask the user
        """
        try:
            pitch_info = self.extract_pitch_info(session)

            if not pitch_info:
                return "Tell me about your business idea. What are you planning to do?"

            prompt = f"""Based on this incomplete pitch information, generate ONE friendly, conversational clarifying question:

Current information:
{json.dumps(pitch_info, indent=2)}

Generate a natural question to get missing information. Be warm and encouraging."""

            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a supportive pitch coach. Generate one friendly clarifying question."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=150
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Error generating clarifying question: {str(e)}")
            return "Can you tell me more about your business plan?"

    def is_pitch_complete(self, session: ConversationSession) -> bool:
        """
        Check if the pitch has enough information.

        Args:
            session: Current conversation session

        Returns:
            True if pitch is complete, False otherwise
        """
        pitch_info = self.extract_pitch_info(session)
        return pitch_info and pitch_info.get("has_enough_info", False)
