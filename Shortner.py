import string
import random
from flask import Flask, request, redirect, render_template_string, abort

app = Flask(__name__)
URL_MAP = {}
CHARS = string.ascii_letters + string.digits

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>LinkPulse URL Shortener</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: sans-serif; }
        body { padding: 2rem; background: #f7fafc; }
        .card { background: white; max-width: 500px; margin: 0 auto; padding: 1.5rem; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { margin-bottom: 1rem; color: #234e52; font-size: 1.5rem; }
        input, button { width: 100%; padding: 0.5rem; margin-bottom: 0.75rem; border: 1px solid #cbd5e0; border-radius: 4px; }
        button { background: #319795; color: white; border: none; cursor: pointer; font-weight: bold; }
        button:hover { background: #285e61; }
        .result { margin-top: 1rem; padding: 0.75rem; background: #e6fffa; border: 1px solid #b2f5ea; border-radius: 4px; word-break: break-all; }
    </style>
</head>
<body>
<div class="card">
    <h1>LinkPulse URL Shortener</h1>
    <form method="POST">
        <input type="url" name="url" placeholder="https://example.com" required>
        <button type="submit">Shorten URL</button>
    </form>
    {% if short_url %}
    <div class="result">
        Shortened: <a href="{{ short_url }}" target="_blank">{{ short_url }}</a>
    </div>
    {% endif %}
</div>
</body>
</html>
"""

def generate_code(length=6):
    return "".join(random.choice(CHARS) for _ in range(length))

@app.route("/", methods=["GET", "POST"])
def index():
    short_url = None
    if request.method == "POST":
        original_url = request.form.get("url", "").strip()
        if original_url:
            code = generate_code()
            while code in URL_MAP:
                code = generate_code()
            URL_MAP[code] = original_url
            short_url = request.host_url + code
    return render_template_string(TEMPLATE, short_url=short_url)

@app.route("/<code>")
def direct_redirect(code):
    target = URL_MAP.get(code)
    if target:
        return redirect(target)
    abort(404)

if __name__ == "__main__":
    app.run(port=5001, debug=True)
