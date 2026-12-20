
import os

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from google import genai

# Load local .env file during development
load_dotenv()

app = Flask(__name__)

# Read environment variables
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is missing!")

FRONTEND_ORIGIN = os.getenv(
    "FRONTEND_ORIGIN",
    "http://127.0.0.1:5500"
)

# Allow only your frontend origin
CORS(
    app,
    resources={
        r"/chat": {
            "origins": [FRONTEND_ORIGIN]
        }
    },
    methods=["POST", "OPTIONS"],
    allow_headers=["Content-Type"]
)

# Create Gemini client on the backend
client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "running",
        "message": "Gemini chatbot backend is ready!"
    })


@app.route("/chat", methods=["POST"])
def chat():

    try:
        data = request.get_json(silent=True) or {}

        user_message = data.get("message", "").strip()

        if not user_message:
            return jsonify({
                "error": "Please enter a message."
            }), 400

        if len(user_message) > 4000:
            return jsonify({
                "error": "Message is too long. Maximum 4000 characters."
            }), 400

        # Send message to Gemini
        response = client.models.generate_content(
            model=MODEL,
            contents=user_message
        )

        reply = response.text

        if not reply:
            return jsonify({
                "error": "Gemini returned an empty response."
            }), 502

        return jsonify({
            "reply": reply
        })

    except Exception:
        app.logger.exception("Gemini request failed")

        return jsonify({
            "error": "Unable to generate a response. Please try again."
        }), 502


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
