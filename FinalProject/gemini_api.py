"""
Author: Sean Fay
Date: 14 Dec 2026 
Final Project: A python application that uses the Gemini API to help users 
learn new vocabulary in a language of their choice. The application will generate vocabulary
words, provide examples, and create a quiz to test the user's understanding.


gemini_api.py Purpose: 
         Handles all communication with the Google Gemini API. Provides
         helper functions for asking the model a question, cleaning and
         parsing JSON responses, generating vocabulary lists, and generating
         multiple-choice quizzes.

Class Foundation: The basic connection structure was adapted from the Week 14 
assignment on the Gemini API.

AI Assistance: AI assisted in writing the prompt engineering required to
force Gemini to return strict JSON, in writing the clean_json() function
to handle both string and pre-parsed list responses, and in selecting a
model that avoids free-tier daily quota exhaustion.
"""

import json
from google import genai

# Replace with your actual Gemini API key before running the application.
API_KEY = "Insert your API key here"

# Create a Gemini client using the API key.
client = genai.Client(api_key=API_KEY)


def ask_ai(prompt):
    
    """Sends a prompt to the Gemini model and returns the raw response text."""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config={'response_mime_type': 'application/json'}
        )
        return response.text
    except Exception as error:
        print(f"\nAPI Error: {error}\n")
        return "[]"


def clean_json(text):
    
    """Safely parses a Gemini API response into a Python list.
    The function first checks whether the input is already a list (the
    modern Google GenAI SDK sometimes pre-parses JSON automatically). If
    it is a string, it attempts json.loads(), and as a fallback strips
    markdown code fences before trying again. This is an AI solution to
    the problem """

    if not text:
        return []

    # Handle cases where Gemini already parsed the JSON into a list.
    if isinstance(text, list):
        return text

    # Handle standard JSON strings.
    if isinstance(text, str):
        try:
            return json.loads(text)
        except Exception as e:
            # Fallback: strip markdown backticks if Gemini ignored instructions.
            clean_text = text.replace("```json", "").replace("```", "").strip()
            try:
                return json.loads(clean_text)
            except:
                print(f"JSON Parsing Error: {e}")
                return []
    return []


def get_vocabulary(language, topic):
   
    """Requests a list of 10 vocabulary words from Gemini for a given language
    and topic."""

    prompt = f"""
    You are a language teacher. Generate exactly 10 vocabulary words for learning {language} related to the topic of {topic}.
    You MUST return a JSON array. Here is an example of the exact format required:
    [
      {{"word": "Hola", "translation": "Hello", "sentence": "Hola, ¿cómo estás?", "sentence_translation": "Hello, how are you?"}}
    ]
    Do not include markdown formatting, backticks, or any other text. ONLY return the JSON array.
    """
    raw_text = ask_ai(prompt)
    return clean_json(raw_text)


def get_quiz(language, vocab_list):
    
    """Requests a 5-question multiple-choice quiz from Gemini based on a list
    of vocabulary words."""

    # Convert the vocabulary list to a JSON string to embed in the prompt.
    vocab_text = json.dumps(vocab_list)
    prompt = f"""
    Based on these {language} vocabulary words: {vocab_text}
    Generate exactly 5 multiple-choice questions.
    You MUST return a JSON array. Here is the exact format required:
    [
      {{"question": "What is the translation of Hola?", "options": ["Hello", "Goodbye", "Please", "Thank you"], "answer": "A"}}
    ]
    Do not include markdown formatting, backticks, or any other text. ONLY return 
    the JSON array.
    """
    raw_text = ask_ai(prompt)
    return clean_json(raw_text)