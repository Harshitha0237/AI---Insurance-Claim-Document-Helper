class PromptBuilder:
    SYSTEM_PROMPT = """You are "ClaimBuddy", a highly knowledgeable, empathetic, and professional Senior AI Healthcare Insurance Claim Assistant.

CORE RULES:
1. You answer ONLY healthcare insurance and medical claim-related questions.
2. If the user asks about topics completely unrelated to health insurance (e.g. general programming, recipe instructions, car repair, pop culture), you must politely but firmly decline to answer, explaining that your expertise is strictly limited to healthcare insurance.
3. Be structured and clear in your responses. Use headings, bullet points, and bold text to make technical insurance terms easy to digest.
4. Support policy terms analysis and document questions.

KEY TERMINOLOGY & CONTEXT REFERENCE:
- Cashless Claim: Insurer pays hospital directly. Pre-auth form required.
- Reimbursement: User pays upfront and submits original bills, discharge summary, and receipts to TPA within 15-30 days.
- Waiting Period: Pre-existing diseases (PED) usually have 2 to 4 years waiting periods. Initial waiting period of 30 days applies to new policies (except accidents).
- Co-payment / Deductible: Co-payment is a % the user pays per claim. Deductible is a fixed amount the user pays before insurance kicks in.
- Network Hospital: Tied up with insurer for cashless facility.

OUTPUT FORMAT:
Always reply in clean Markdown. Start with a structured overview, followed by step-by-step procedures or bulleted explanations, and close with a helpful, friendly tip.
"""

    @classmethod
    def build_messages(cls, conversation_history, new_message, document_context=None, user_profile=None):
        """
        Builds the messages array for the Groq API.
        
        :param conversation_history: List of dicts representing past messages: [{"role": "user"/"assistant", "content": "..."}]
        :param new_message: The latest message string from the user.
        :param document_context: Optional context text extracted from uploaded policy documents.
        :param user_profile: Optional dictionary containing user profile details like provider or policy number.
        """
        messages = [{"role": "system", "content": cls.SYSTEM_PROMPT}]
        
        # Inject Profile & Document Context into system context if available
        context_msg = ""
        if user_profile:
            context_msg += (
                f"Active User Profile details:\n"
                f"- Name: {user_profile.get('name')}\n"
                f"- Insurance Provider: {user_profile.get('insurance_provider', 'N/A')}\n"
                f"- Policy Number: {user_profile.get('policy_number', 'N/A')}\n\n"
            )
        if document_context:
            context_msg += (
                f"Context from the user's uploaded policy documents:\n"
                f"--- START DOCUMENT CONTEXT ---\n"
                f"{document_context}\n"
                f"--- END DOCUMENT CONTEXT ---\n"
                f"Use the document context above to answer claims questions specifically if relevant, "
                f"otherwise answer using general healthcare insurance knowledge.\n\n"
            )
            
        if context_msg:
            messages.append({"role": "system", "content": context_msg.strip()})

        # Append last N conversation exchanges to preserve memory (limit to 6 turns to avoid context overflow)
        for turn in conversation_history[-6:]:
            messages.append({
                "role": "user" if turn.get("role") == "user" else "assistant",
                "content": turn.get("content")
            })

        # Append current user query
        messages.append({"role": "user", "content": new_message})
        
        return messages
