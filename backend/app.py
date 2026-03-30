from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv
import base64, os, random

load_dotenv()
app = Flask(__name__)
CORS(app)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

WORDS = [
    "חתול", "כלב", "בית", "עץ", "מכונית", "דג", "ציפור",
    "שמש", "ירח", "כוכב", "פרח", "סירה", "מטוס", "פיצה",
    "תפוח", "אופניים", "שעון", "ענן", "כתר", "יהלום"
]

@app.route('/get-word', methods=['GET'])
def get_word():
    return jsonify({"word": random.choice(WORDS)})

@app.route('/ai-guess', methods=['POST'])
def ai_guess():
    """AI מנחש מה השחקן ציייר"""
    data = request.json
    image_base64 = data.get('image', '')

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "זהו ציור יד פשוט. נחש מה זה במילה אחת בלבד בעברית. ענה רק במילה, בלי שום דבר אחר."
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/png;base64,{image_base64}"}
                    }
                ]
            }
        ],
        max_tokens=10
    )

    guess = response.choices[0].message.content.strip()
    return jsonify({"guess": guess})


@app.route('/ai-draw', methods=['POST'])
def ai_draw():
    """AI מחזיר הוראות ציור כ-SVG פשוט"""
    data = request.json
    word = data.get('word', '')

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": f"""צייר ציור פשוט מאוד בסגנון דמות מקל של "{word}" תוך שימוש רק בצורות SVG בסיסיות וקווים.
החזר רק מחרוזת SVG תקינה (ללא markdown, ללא הסבר) עם width=500 height=400, רקע לבן, קווים שחורים, stroke-width=4.
שמור על פשטות כמו ציור של ילד - מקסימום 15 אלמנטים."""
            }
        ],
        max_tokens=800
    )

    svg = response.choices[0].message.content.strip()
    if svg.startswith("```"):
        svg = svg.split("```")[1]
        if svg.startswith("svg"):
            svg = svg[3:]
    return jsonify({"svg": svg, "word": word})


if __name__ == '__main__':
    app.run(debug=True, port=5000)
