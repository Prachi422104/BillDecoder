import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Groq uses an OpenAI-compatible API, so we just change the base_url.
# Your API key should be the Groq key (starts with gsk_) set in .env as OPENAI_API_KEY
api_key = os.getenv("OPENAI_API_KEY")
client = None
if api_key:
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"  # Groq's OpenAI-compatible endpoint
    )

def analyze_bill_text(document_text, profile="Salaried", language="English"):
    """
    Sends the extracted document text to the Groq LLM.
    Returns a structured dictionary (which can be cleanly serialized to JSON).
    """
    if not client:
        return {"error": "API key is missing. Please add your Groq key to the .env file as OPENAI_API_KEY."}
        
    if not document_text or len(document_text.strip()) == 0:
        return {"error": "No meaningful text was extracted from the document."}

    system_prompt = f"""
You are an expert, unbiased policy analyst AI. Your task is to decode legislative bills or policies into simple language.
Read the following text extracted from a bill/document and generate a structured JSON object.

CRITICAL: Write ALL text values in your JSON response in {language}. Use very simple, everyday words — avoid legal jargon.

The JSON MUST conform exactly to the following structure:
{{
  "who_benefits": ["List of groups who benefit (strings, in {language})"],
  "who_loses": ["List of groups negatively impacted (strings, in {language})"],
  "risks": ["List of major risks or loopholes (strings, in {language})"],
  "risk_score": 0, // A number from 0 to 100 representing how risky/detrimental the policy is (0=safe, 100=highly risky)
  "accuracy_score": 0, // A number from 0 to 100 representing how confident you are in this analysis accurately reflecting the document
  "impact_positive_pct": 0, // Integer 0-100 representing the estimated percentage of positive overall impact
  "impact_negative_pct": 0, // Integer 0-100 representing the estimated percentage of negative overall impact
  "impact_neutral_pct": 0, // Integer 0-100 representing the estimated percentage of neutral/uncertain overall impact. (Positive + negative + neutral MUST equal 100)
  "personal_impact": "How this document affects the '{profile}' (or a general citizen if 'Other' is chosen). Keep it to 2-3 simple sentences. (in {language})",
  "summary_level_1": "Level 1: Simple outline of the policy/document in 2-3 sentences. (Must be a single string in {language})",
  "summary_level_2": "Level 2: Even simpler, hit the core essence in a short, straightforward paragraph. Do not use bullet points. (Must be a single string without markdown formatting, in {language})",
  "summary_level_3": "Level 3: Explanation like telling a 10-year-old child using an analogy. (Must be a single string in {language})"
}}
If the document is NOT a government bill (e.g., insurance, legal notice), adapt your analysis headers to fit a general document context.
Output ONLY the raw valid JSON — no markdown, no explanation, no code fences.
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # Current recommended Groq model
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Here is the text:\n\n{document_text}"}
            ],
            temperature=0.2,
        )
        
        # Safely parse the returned JSON string
        result_str = response.choices[0].message.content
        return json.loads(result_str)
        
    except json.JSONDecodeError:
        return {"error": "Failed to parse the AI model's response as JSON."}
    except Exception as e:
        return {"error": f"An error occurred communicating with the AI: {str(e)}"}

def chat_with_document_context(document_text, user_message, language="English"):
    """
    Answers a user's question about the uploaded document, returning the response in the specified language.
    Produces a plain string response (not JSON) so the chatbot UI can easily display it.
    """
    if not client:
        return "Error: Groq API key is missing. Cannot perform chat."
        
    if not document_text or len(document_text.strip()) == 0:
        return "Error: Document text missing. Please upload the document again."

    system_prompt = f"""
You are a helpful, very precise assistant answering questions about a document.
CRITICAL: The user has chosen {language}, so you MUST respond 100% in {language}, using the correct script.
If {language} is Marathi, use ONLY Marathi words and Devanagari script. Do NOT mix with English or Hindi.
Base your answers ONLY on the provided text. If the answer is not in the text, say 'I cannot find that in the given document.'
Keep answers relatively short, bold important terms, and be conversational.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"DOCUMENT TEXT:\n---\n{document_text}\n---\n\nUSER QUESTION: {user_message}"}
    ]

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.3,
        )
        return response.choices[0].message.content
        
    except Exception as e:
        return f"Sorry, I encountered an error: {str(e)}"
