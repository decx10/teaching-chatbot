import os
import google.generativeai as genai
from flask import Flask, request, jsonify, render_template
import time
import logging
import traceback

app = Flask(__name__)


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


try:
    GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY environment variable not set.")
    genai.configure(api_key=GOOGLE_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash')
    logging.info("Gemini API configured successfully.")
except Exception as e:
    logging.error(f"Error configuring Gemini API: {e}")
    exit()

def get_gemini_response(prompt):
    try:
        chat = model.start_chat()
        response = chat.send_message(prompt)
        return response.text
    except Exception as e:
        logging.error(f"Error in get_gemini_response: {e}\n{traceback.format_exc()}")
        return "Sorry, I encountered an error processing your request. Please try again."

def is_question_related_to_subject(question, subject):
    """
    Uses the LLM to determine if the question is related to the subject.
    """
    try:
        prompt = f"Determine if the following question is related to the subject '{subject}'. Answer with 'yes' or 'no' only.\nQuestion: {question}"
        response = get_gemini_response(prompt)
        return "yes" in response.lower()
    except Exception as e:
        logging.error(f"Error in is_question_related_to_subject: {e}\n{traceback.format_exc()}")
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        subject = data.get('subject', 'General Knowledge')

        if not message:
            return jsonify({'response': "Please enter a question."}), 400

        if not is_question_related_to_subject(message, subject):
            return jsonify({'response': f"I'm designed to help with {subject} questions. This question seems to be outside that subject. Please ask a question related to {subject}."})

        prompt = f"You are a helpful K-12 tutor specializing in {subject}. Answer the following question in a clear and concise manner, without using Markdown formatting:\n{message}"

        gemini_response = get_gemini_response(prompt)
        time.sleep(0.5)


        formatted_response = gemini_response.replace('\n', '<br>')

        return jsonify({'response': formatted_response})

    except Exception as e:
        logging.exception(f"An error occurred in the /chat route.\n{traceback.format_exc()}")
        return jsonify({'response': "An unexpected error occurred. Please try again later."}), 500

if __name__ == '__main__':
    app.run(debug=True)