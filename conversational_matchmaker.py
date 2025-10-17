"""
Conversational Matchmaker Agent that helps entrepreneurs find investors through chat.
"""

import json
from openai import OpenAI
from typing import Optional, List, Dict
import logging
from conversation_manager import ConversationSession
from translator import translator_service
from models import InvestorProfile, BusinessCategory
from matchmaker_agent import MatchmakerAgent

logger = logging.getLogger(__name__)


class ConversationalMatchmaker:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.matchmaker = MatchmakerAgent(api_key=api_key)
        self.system_prompt = """You are a friendly Investor Matchmaking AI assistant for entrepreneurs in Sri Lanka. Your role is to:

1. Help entrepreneurs find the right investors for their business
2. Understand their business needs through natural conversation
3. Ask questions about:
   - Their business type/category
   - Location/district
   - Funding amount needed
   - Current stage of their business
   - What makes their business unique
4. Explain match results in a clear, encouraging way
5. Help them understand why certain investors are good matches
6. Provide guidance on how to improve their chances with investors
7. Be supportive and enthusiastic
8. Support Sinhala, Tamil, and English speakers

Be warm, professional, and encouraging. Help entrepreneurs feel confident about connecting with investors."""

    def chat(
        self,
        session: ConversationSession,
        user_message: str,
        detected_language: str = "en"
    ) -> str:
        """
        Have a conversation with the user about finding investors.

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

            # Check if we have enough info to find matches
            entrepreneur_info = self.extract_entrepreneur_info(session)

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
                max_tokens=600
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
            logger.error(f"Error in matchmaker chat: {str(e)}")
            return "I apologize, but I encountered an error. Could you please try again?"

    def extract_entrepreneur_info(self, session: ConversationSession) -> Optional[Dict]:
        """
        Extract entrepreneur information from conversation.

        Args:
            session: Current conversation session

        Returns:
            Dictionary with entrepreneur info or None
        """
        try:
            # Check if already extracted
            cached_info = session.get_context("entrepreneur_info")
            if cached_info and cached_info.get("has_enough_info"):
                return cached_info

            # Build conversation summary
            conversation_text = "\n".join([
                f"{msg.role}: {msg.content}"
                for msg in session.messages[-10:]  # Last 10 messages
            ])

            extraction_prompt = f"""Based on this conversation, extract entrepreneur information for investor matching.

Conversation:
{conversation_text}

Extract:
1. Business category (agriculture, crafts, food, technology, retail, services, manufacturing, other)
2. District/location in Sri Lanka
3. Funding amount needed (in LKR)
4. Brief description of the business
5. Business stage (idea, startup, established)

Respond in JSON:
{{
    "has_enough_info": true/false,
    "business_category": "...",
    "district": "...",
    "requested_amount": numeric or null,
    "pitch_text": "brief description",
    "has_image": false,
    "has_audio": false,
    "business_stage": "..."
}}"""

            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "Extract information and respond with JSON only."},
                    {"role": "user", "content": extraction_prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )

            result_text = response.choices[0].message.content.strip()

            # Clean JSON
            if result_text.startswith("```json"):
                result_text = result_text[7:]
            if result_text.startswith("```"):
                result_text = result_text[3:]
            if result_text.endswith("```"):
                result_text = result_text[:-3]

            entrepreneur_info = json.loads(result_text.strip())

            # Store in session context
            if entrepreneur_info.get("has_enough_info"):
                session.update_context("entrepreneur_info", entrepreneur_info)

            return entrepreneur_info

        except Exception as e:
            logger.error(f"Error extracting entrepreneur info: {str(e)}")
            return None

    def find_matches_from_conversation(self, session: ConversationSession) -> Optional[Dict]:
        """
        Find investor matches based on conversation.

        Args:
            session: Current conversation session

        Returns:
            Match results or None
        """
        try:
            entrepreneur_info = self.extract_entrepreneur_info(session)

            if not entrepreneur_info or not entrepreneur_info.get("has_enough_info"):
                return None

            # Calculate completeness score
            completeness = 60.0  # Base score
            if entrepreneur_info.get("has_image"):
                completeness += 20.0
            if entrepreneur_info.get("has_audio"):
                completeness += 20.0

            # Create entrepreneur profile
            from models import EntrepreneurProfile

            profile = EntrepreneurProfile(
                user_id=session.user_id,
                pitch_text=entrepreneur_info.get("pitch_text", "Business pitch"),
                business_category=BusinessCategory(entrepreneur_info.get("business_category", "other")),
                district=entrepreneur_info.get("district", "Unknown"),
                requested_amount=float(entrepreneur_info.get("requested_amount", 0)),
                has_image=entrepreneur_info.get("has_image", False),
                has_audio=entrepreneur_info.get("has_audio", False),
                completeness_score=completeness
            )

            # Find matches
            match_response = self.matchmaker.find_matches(profile, [])

            return {
                "success": match_response.success,
                "matches": [
                    {
                        "investor_name": match.investor_name,
                        "match_score": match.match_score,
                        "reason": match.reason,
                        "factors": match.matching_factors
                    }
                    for match in match_response.matches
                ]
            }

        except Exception as e:
            logger.error(f"Error finding matches: {str(e)}")
            return None

    def explain_matches(self, session: ConversationSession, matches: List[Dict]) -> str:
        """
        Generate a conversational explanation of match results.

        Args:
            session: Current conversation session
            matches: List of match results

        Returns:
            Conversational explanation
        """
        try:
            if not matches:
                return "I couldn't find any matches yet. Let me ask you a few more questions to help find the best investors for you."

            matches_summary = "\n".join([
                f"- {m['investor_name']}: {m['match_score']}% match - {m['reason']}"
                for m in matches[:3]  # Top 3
            ])

            prompt = f"""You found these investor matches for the entrepreneur:

{matches_summary}

Write a warm, encouraging message (2-3 sentences) explaining these matches. Be conversational and supportive."""

            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a supportive matchmaking assistant. Be warm and encouraging."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=200
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Error explaining matches: {str(e)}")
            return "I found some great potential investors for you! Let me know if you'd like more details about any of them."

    def has_enough_info(self, session: ConversationSession) -> bool:
        """
        Check if we have enough information to find matches.

        Args:
            session: Current conversation session

        Returns:
            True if ready to match, False otherwise
        """
        entrepreneur_info = self.extract_entrepreneur_info(session)
        return entrepreneur_info and entrepreneur_info.get("has_enough_info", False)

    def ask_clarifying_question(self, session: ConversationSession) -> str:
        """
        Generate a clarifying question to get missing information.

        Args:
            session: Current conversation session

        Returns:
            A clarifying question
        """
        try:
            entrepreneur_info = self.extract_entrepreneur_info(session)

            if not entrepreneur_info:
                return "What type of business are you running or planning to start?"

            prompt = f"""Based on this incomplete information, ask ONE friendly question to get missing details:

{json.dumps(entrepreneur_info, indent=2)}

Generate a natural, conversational question."""

            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "Generate one friendly clarifying question."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=100
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            logger.error(f"Error generating question: {str(e)}")
            return "Can you tell me more about your business?"
