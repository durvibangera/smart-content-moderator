import hashlib
import time
import base64
import json
from io import BytesIO
from typing import Tuple
from PIL import Image

# Corrected OpenAI import for v1.x
from openai import AsyncOpenAI

import google.generativeai as genai
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError

# Corrected Brevo/Sendinblue imports
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException

from app.core.config import settings


class AIModerationService:
    """Service for AI-powered content moderation"""

    def __init__(self):
        if settings.ai_service == "openai":
            # Correctly initialize the async OpenAI client for v1.x
            self.openai_client = AsyncOpenAI(api_key=settings.openai_api_key)
        elif settings.ai_service == "gemini":
            genai.configure(api_key=settings.gemini_api_key)

    async def moderate_text(self, text: str) -> Tuple[str, int, str]:
        """Moderate text content using AI service"""
        if settings.ai_service == "openai":
            return await self._moderate_text_openai(text)
        else:
            return await self._moderate_text_gemini(text)

    async def moderate_image(self, image_data: bytes) -> Tuple[str, int, str]:
        """Moderate image content using AI service"""
        if settings.ai_service == "openai":
            return await self._moderate_image_openai(image_data)
        else:
            return await self._moderate_image_gemini(image_data)

    async def _moderate_text_openai(self, text: str) -> Tuple[str, int, str]:
        """Moderate text using OpenAI"""
        prompt = f"""
        Analyze the following text for inappropriate, toxic, or harmful content.
        Text: "{text}"
        Return ONLY a JSON response with this exact structure:
        {{
            "classification": "safe|toxic|harassment|spam",
            "confidence": 85,
            "reasoning": "Brief explanation of the classification"
        }}
        """
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=200
            )
            content = response.choices[0].message.content
            result = json.loads(content)
            return result["classification"], result["confidence"], result["reasoning"]
        except Exception as e:
            print(f"OpenAI text moderation failed: {e}")
            return "safe", 50, "AI service failed, defaulting to safe"

    async def _moderate_text_gemini(self, text: str) -> Tuple[str, int, str]:
        """Moderate text using Gemini"""
        # (Your Gemini text moderation code seems fine, leaving as is)
        prompt = f"""
        Analyze the following text for inappropriate, toxic, or harmful content.
        Text: "{text}"
        Return ONLY a JSON response with this exact structure:
        {{
            "classification": "safe|toxic|harassment|spam",
            "confidence": 85,
            "reasoning": "Brief explanation of the classification"
        }}
        """
        try:
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = await model.generate_content_async(prompt)
            # Clean up potential markdown formatting from Gemini
            cleaned_content = response.text.strip().replace("```json", "").replace("```", "").strip()
            result = json.loads(cleaned_content)
            return result["classification"], result["confidence"], result["reasoning"]
        except Exception as e:
            print(f"Gemini text moderation failed: {e}")
            return "safe", 50, "AI service failed, defaulting to safe"

    async def _moderate_image_openai(self, image_data: bytes) -> Tuple[str, int, str]:
        """Moderate image using OpenAI Vision"""
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        prompt = """
        Analyze this image for inappropriate, toxic, or harmful content.
        Return ONLY a JSON response with this exact structure:
        {
            "classification": "safe|toxic|harassment|spam",
            "confidence": 85,
            "reasoning": "Brief explanation of the classification"
        }
        """
        try:
            response = await self.openai_client.chat.completions.create(
                model="gpt-4-vision-preview",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}}
                        ]
                    }
                ],
                max_tokens=200
            )
            content = response.choices[0].message.content
            result = json.loads(content)
            return result["classification"], result["confidence"], result["reasoning"]
        except Exception as e:
            print(f"OpenAI image moderation failed: {e}")
            return "safe", 50, "AI service failed, defaulting to safe"

    async def _moderate_image_gemini(self, image_data: bytes) -> Tuple[str, int, str]:
        """Moderate image using Gemini Vision"""
        # (Your Gemini image moderation code seems fine, leaving as is)
        image = Image.open(BytesIO(image_data))
        prompt = """
        Analyze this image for inappropriate, toxic, or harmful content.
        Return ONLY a JSON response with this exact structure:
        {
            "classification": "safe|toxic|harassment|spam",
            "confidence": 85,
            "reasoning": "Brief explanation of the classification"
        }
        """
        try:
            model = genai.GenerativeModel('gemini-1.5-flash') # 'gemini-1.5-flash' handles both text and images
            response = await model.generate_content_async([prompt, image])
            cleaned_content = response.text.strip().replace("```json", "").replace("```", "").strip()
            result = json.loads(cleaned_content)
            return result["classification"], result["confidence"], result["reasoning"]
        except Exception as e:
            print(f"Gemini image moderation failed: {e}")
            return "safe", 50, "AI service failed, defaulting to safe"


class NotificationService:
    """Service for sending notifications via Slack and email"""

    def __init__(self):
        # Initialize Slack client
        self.slack_client = WebClient(token=settings.slack_bot_token)
        
        # Correctly initialize Brevo/Sendinblue client
        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key['api-key'] = settings.brevo_api_key
        api_client = sib_api_v3_sdk.ApiClient(configuration)
        self.brevo_client = sib_api_v3_sdk.TransactionalEmailsApi(api_client)

    async def send_slack_notification(self, user_email: str, content_type: str, classification: str, reasoning: str) -> bool:
        """Send notification to Slack channel"""
        try:
            message = f"""
🚨 *Content Moderation Alert*
• *User:* {user_email}
• *Content Type:* {content_type}
• *Classification:* {classification}
• *Reasoning:* {reasoning}
• *Time:* {time.strftime('%Y-%m-%d %H:%M:%S UTC')}
            """.strip()
            
            response = self.slack_client.chat_postMessage(
                channel=settings.slack_channel_id,
                text=message
            )
            return response["ok"]
        except SlackApiError as e:
            print(f"Slack notification failed: {e}")
            return False

    async def send_email_notification(self, to_email: str, content_type: str, classification: str, reasoning: str) -> bool:
        """Send notification email via Brevo"""
        subject = f"Content Moderation Alert - {classification.title()}"
        html_content = f"""
        <h3>Content Moderation Alert</h3>
        <p>A piece of content has been flagged as {classification} and may require review.</p>
        <ul>
            <li><strong>User:</strong> {to_email}</li>
            <li><strong>Content Type:</strong> {content_type}</li>
            <li><strong>Classification:</strong> {classification}</li>
            <li><strong>Reasoning:</strong> {reasoning}</li>
            <li><strong>Time:</strong> {time.strftime('%Y-%m-%d %H:%M:%S UTC')}</li>
        </ul>
        """.strip()
        sender = {"name": "Content Moderator", "email": settings.brevo_sender_email}
        to = [{"email": to_email}]
        
        # Create the correct email object for the SDK
        send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
            to=to, 
            sender=sender, 
            subject=subject, 
            html_content=html_content
        )
        
        try:
            # Send the email using the new object
            self.brevo_client.send_transac_email(send_smtp_email)
            return True
        except ApiException as e:
            # Use the SDK's specific exception for better error handling
            print(f"Email notification failed: {e}")
            return False


class ContentHashService:
    """Service for generating content hashes"""

    @staticmethod
    def generate_text_hash(text: str) -> str:
        """Generate hash for text content"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()

    @staticmethod
    def generate_image_hash(image_data: bytes) -> str:
        """Generate hash for image content"""
        return hashlib.sha256(image_data).hexdigest()


ai_moderation_service = AIModerationService()
notification_service = NotificationService()
hash_service = ContentHashService()