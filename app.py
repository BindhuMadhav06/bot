from flask import Flask, render_template, request, jsonify
import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Load Rasa API settings (you can skip this step if you don't have environment-specific settings)
RASA_API_URL = os.getenv("RASA_API_URL", "http://localhost:5005/webhooks/rest/webhook")

# Flask app setup
app = Flask(__name__)

# Function to communicate with the Rasa API
def chat_with_rasa(prompt):
    headers = {
        "Content-Type": "application/json"
    }
    
    payload = {
        "sender": "user",  # Use any unique identifier for the user
        "message": prompt  # User's message
    }

    try:
        response = requests.post(RASA_API_URL, headers=headers, json=payload)
        print("API Response Status Code:", response.status_code)
        print("API Response Content:", response.text)

        response.raise_for_status()  # Raise an error for bad status codes
        result = response.json()

        if isinstance(result, list) and len(result) > 0:
            return result[0]["text"]
        else:
            return "Error: Unexpected response format from Rasa API."
    
    except requests.exceptions.RequestException as e:
        return f"An error occurred: {str(e)}"

# Route to render the homepage
@app.route("/")
def home():
    return render_template("index.html")

# Route to handle chatbot conversation
@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message")  # Get user input from the request
    print("User Message Received:", user_message)

    if not user_message:
        return jsonify({"response": "No message provided"}), 400

    try:
        bot_response = chat_with_rasa(user_message)  # Get response from Rasa
        print("Bot Response Generated:", bot_response)
        return jsonify({"response": bot_response})
    except Exception as e:
        print("General Error:", str(e))
        return jsonify({"response": f"Error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
