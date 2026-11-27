
import os
from flask import Flask, render_template, request
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Connect to Gemini API
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing. Check your .env file.")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.8-flash"


@app.route("/", methods=["GET", "POST"])
def home():

    translated_text = ""
    error = ""
    original_text = ""
    target_language = "Hindi"

    if request.method == "POST":

        original_text = request.form.get("text", "").strip()
        target_language = request.form.get("language", "Hindi")

        if not original_text:
            error = "Please enter some text to translate."

        elif len(original_text) > 5000:
            error = "Please enter text under 5000 characters."

        else:
            try:
                prompt = f"""
                You are a professional language translator.

                Translate the following text into {target_language}.

                Rules:
                1. Preserve the original meaning.
                2. Use correct grammar.
                3. Do not add explanations.
                4. Return only the translated text.

                Text:
                {original_text}
                """

                response = client.interactions.create(
                    model=MODEL_NAME,
                    input=prompt
                )

                translated_text = response.output_text or ""

                if not translated_text.strip():
                    error = "The AI returned an empty response."

            except Exception as e:
                print("Translation error:", e)
                error = "Translation failed. Check your API key and internet connection."

    return render_template(
        "index.html",
        translated_text=translated_text,
        original_text=original_text,
        target_language=target_language,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
