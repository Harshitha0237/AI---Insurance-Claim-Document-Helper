import logging
from groq import Groq
from flask import current_app

logger = logging.getLogger(__name__)

class GroqService:
    @staticmethod
    def get_client():
        """Retrieve Groq client using app configuration."""
        api_key = current_app.config.get("GROQ_API_KEY")
        if not api_key:
            return None
        try:
            return Groq(api_key=api_key)
        except Exception as e:
            logger.error(f"Error initializing Groq client: {e}")
            return None

    @classmethod
    def query(cls, messages, model="llama-3.3-70b-versatile", temperature=0.3, max_tokens=1524):
        """Sends messages to Groq API and returns the textual response."""
        client = cls.get_client()
        if not client:
            logger.warning("Groq API key not set or invalid. Returning fallback response.")
            return cls._get_mock_response(messages)

        try:
            response = client.chat.completions.create(
                messages=messages,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            if response.choices and len(response.choices) > 0:
                return response.choices[0].message.content
            return "No response received from Groq AI."
        except Exception as e:
            logger.error(f"Groq API Error: {e}")
            return f"Error contacting AI Service: {str(e)}. Please check your GROQ_API_KEY in the environment."

    @staticmethod
    def _get_mock_response(messages):
        """Generates a fallback mock response if Groq API key is not configured."""
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "").lower()
                break

        if "cashless" in last_user_msg:
            return (
                "**[MOCK RESPONSE - GROQ KEY NOT CONFIGURED]**\n\n"
                "### Cashless Claim Processing\n"
                "To process a cashless claim at a network hospital, please follow these steps:\n"
                "1. **Admission Notification**: Notify the insurance desk at least 48 hours prior to planned admission, or within 24 hours of emergency admission.\n"
                "2. **Pre-Authorization Form**: Submit the pre-authorization request form filled by the treating doctor.\n"
                "3. **TPA Verification**: The Third Party Administrator (TPA) will review the documents and issue an approval or request clarification.\n"
                "4. **Settlement**: Upon discharge, the hospital sends the final bills to the TPA. You pay only the non-medical expenses (e.g. food/consumables) and deductibles."
            )
        elif "reimbursement" in last_user_msg:
            return (
                "**[MOCK RESPONSE - GROQ KEY NOT CONFIGURED]**\n\n"
                "### Reimbursement Claim Procedure\n"
                "If you received treatment at a non-network hospital, you must pay upfront and file a reimbursement claim:\n"
                "1. **Discharge**: Collect all original discharge summary documents, medical bills, and test reports.\n"
                "2. **Claim Form**: Download and fill out Claim Form A and Form B (signed by the hospital/doctor).\n"
                "3. **Submission**: Submit these documents to your TPA/insurer within 15-30 days of discharge.\n"
                "4. **Verification**: The insurer will verify files and reimburse the approved claim amount directly to your bank account."
            )
        else:
            return (
                "**[MOCK RESPONSE - GROQ KEY NOT CONFIGURED]**\n\n"
                "Hello! I am your AI Insurance Claim Assistant. I can help answer questions regarding your healthcare policy coverage, claims procedures (cashless/reimbursement), and explain technical terms like deductibles, waiting periods, and network hospitals.\n\n"
                "*(To see live Llama 3.3 responses, please insert a valid `GROQ_API_KEY` into your `.env` file.)*"
            )
