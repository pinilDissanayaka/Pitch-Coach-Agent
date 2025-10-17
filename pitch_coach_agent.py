import os
import json
from openai import OpenAI
from pathlib import Path
from typing import Optional
import logging
from models import PitchSummary, PitchResponse
from translator import translator_service

logger = logging.getLogger(__name__)


class PitchCoachAgent:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.audio_output_dir = Path("audio_output")
        self.audio_output_dir.mkdir(exist_ok=True)

    def process_pitch(self, text: str, user_id: Optional[str] = None) -> PitchResponse:
        """
        Process a pitch text: detect language, translate, summarize, and generate audio.

        Args:
            text: The pitch text in any language
            user_id: Optional user ID for tracking

        Returns:
            PitchResponse with summary and audio
        """
        try:
            # Step 1: Detect language and translate to English
            logger.info("Detecting language and translating...")
            detected_lang, english_text, original_text = translator_service.detect_and_translate(text)

            # Step 2: Generate structured summary using OpenAI
            logger.info("Generating pitch summary...")
            summary = self._generate_summary(english_text)

            # Step 3: Generate audio from the summary
            logger.info("Generating text-to-speech audio...")
            audio_path = self._generate_audio(summary, user_id)

            # Step 4: Create response
            response = PitchResponse(
                original_text=original_text,
                detected_language=translator_service.get_language_name(detected_lang),
                english_translation=english_text,
                summary=summary,
                audio_url=audio_path,
                success=True,
                message="Pitch processed successfully"
            )

            return response

        except Exception as e:
            logger.error(f"Error processing pitch: {str(e)}")
            return PitchResponse(
                original_text=text,
                detected_language="unknown",
                english_translation=text,
                summary=PitchSummary(
                    purpose="Error processing pitch",
                    amount_and_use="N/A",
                    timeline_and_outcome="N/A",
                    original_language="unknown"
                ),
                audio_url=None,
                success=False,
                message=f"Error: {str(e)}"
            )

    def _generate_summary(self, text: str) -> PitchSummary:
        """
        Use OpenAI to generate a structured summary of the pitch.

        Args:
            text: The pitch text in English

        Returns:
            PitchSummary object
        """
        try:
            prompt = f"""
You are an expert investment pitch analyzer. Analyze the following business pitch and extract key information.

Pitch: {text}

Please provide a structured summary in JSON format with these fields:
- purpose: What is the business idea or purpose? (1-2 sentences)
- amount_and_use: How much funding is needed and how will it be used? (1-2 sentences)
- timeline_and_outcome: What is the expected timeline and desired outcome? (1-2 sentences)

Respond ONLY with valid JSON.
"""

            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a business pitch analyzer. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )

            # Parse the response
            summary_text = response.choices[0].message.content.strip()

            # Remove markdown code blocks if present
            if summary_text.startswith("```json"):
                summary_text = summary_text[7:]
            if summary_text.startswith("```"):
                summary_text = summary_text[3:]
            if summary_text.endswith("```"):
                summary_text = summary_text[:-3]

            summary_data = json.loads(summary_text.strip())

            return PitchSummary(
                purpose=summary_data.get("purpose", "Not specified"),
                amount_and_use=summary_data.get("amount_and_use", "Not specified"),
                timeline_and_outcome=summary_data.get("timeline_and_outcome", "Not specified"),
                original_language="English"
            )

        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            # Fallback summary
            return PitchSummary(
                purpose="Unable to analyze pitch at this time",
                amount_and_use="Please provide more details",
                timeline_and_outcome="Not specified",
                original_language="English"
            )

    def _generate_audio(self, summary: PitchSummary, user_id: Optional[str] = None) -> str:
        """
        Generate audio from the pitch summary using OpenAI TTS.

        Args:
            summary: PitchSummary object
            user_id: Optional user ID for file naming

        Returns:
            Path to the generated audio file
        """
        try:
            # Create a readable summary text
            summary_text = f"""
Business Pitch Summary.

Purpose: {summary.purpose}

Amount and Use: {summary.amount_and_use}

Timeline and Outcome: {summary.timeline_and_outcome}
"""

            # Generate unique filename
            filename = f"pitch_{user_id or 'anonymous'}_{Path(str(hash(summary_text))).stem}.mp3"
            audio_path = self.audio_output_dir / filename

            # Generate speech using OpenAI TTS
            response = self.client.audio.speech.create(
                model="tts-1",
                voice="alloy",
                input=summary_text
            )

            # Save to file
            response.stream_to_file(str(audio_path))

            logger.info(f"Audio generated: {audio_path}")
            return str(audio_path)

        except Exception as e:
            logger.error(f"Error generating audio: {str(e)}")
            return None

    def translate_summary_to_language(self, summary: PitchSummary, target_language: str) -> PitchSummary:
        """
        Translate summary back to original language if needed.

        Args:
            summary: PitchSummary in English
            target_language: Target language code

        Returns:
            Translated PitchSummary
        """
        if target_language == "en":
            return summary

        try:
            purpose_translated = translator_service.translate_to_language(
                summary.purpose, "en", target_language
            )
            amount_translated = translator_service.translate_to_language(
                summary.amount_and_use, "en", target_language
            )
            timeline_translated = translator_service.translate_to_language(
                summary.timeline_and_outcome, "en", target_language
            )

            return PitchSummary(
                purpose=purpose_translated,
                amount_and_use=amount_translated,
                timeline_and_outcome=timeline_translated,
                original_language=target_language
            )

        except Exception as e:
            logger.error(f"Error translating summary: {str(e)}")
            return summary
