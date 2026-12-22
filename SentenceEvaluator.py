from flask import Flask, render_template_string, request
import language_tool_python
import re
import threading

app = Flask(__name__)

# Initialize grammar and spelling correction
tool = None
tool_lock = threading.Lock()

# HTML, CSS, Bootstrap and JavaScript
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">

    <title>Sentence Evaluator</title>

    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
          rel="stylesheet">

    <!-- Bootstrap Icons -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css"
          rel="stylesheet">

    <style>
        body {
            background: linear-gradient(135deg, #eef2ff, #f0fdfa);
            min-height: 100vh;
            font-family: Arial, sans-serif;
            color: #253047;
        }

        .main-container {
            max-width: 1100px;
            margin: 35px auto;
        }

        .header {
            background: linear-gradient(120deg, #4338ca, #0d9488);
            color: white;
            padding: 30px;
            border-radius: 20px;
            margin-bottom: 25px;
            box-shadow: 0 8px 20px #4338ca25;
        }

        .header h1 {
            font-weight: bold;
        }

        .panel {
            background: white;
            border-radius: 18px;
            padding: 25px;
            margin-bottom: 22px;
            box-shadow: 0 4px 16px #0000000d;
        }

        textarea {
            resize: vertical;
            border: 2px solid #d5d9e5 !important;
            border-radius: 12px !important;
            font-size: 16px !important;
        }

        textarea:focus {
            border-color: #6366f1 !important;
            box-shadow: 0 0 0 3px #6366f120 !important;
        }

        .stat-card {
            background: white;
            border-radius: 15px;
            padding: 20px 10px;
            text-align: center;
            height: 100%;
            border-bottom: 4px solid #6366f1;
            box-shadow: 0 3px 12px #0000000d;
        }

        .stat-card i {
            font-size: 26px;
            color: #6366f1;
        }

        .stat-value {
            font-size: 30px;
            font-weight: bold;
            color: #4338ca;
        }

        .stat-label {
            font-size: 14px;
            color: #64748b;
        }

        .corrected {
            background: #ecfdf5;
            border: 1px solid #a7f3d0;
            padding: 20px;
            border-radius: 12px;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
            min-height: 100px;
            line-height: 1.7;
        }

        .btn-evaluate {
            background: linear-gradient(120deg, #4338ca, #0d9488);
            color: white;
            border: none;
            padding: 11px 22px;
            border-radius: 10px;
        }

        .btn-evaluate:hover {
            color: white;
            opacity: 0.9;
        }

        .footer {
            text-align: center;
            color: #64748b;
            padding: 15px;
            font-size: 13px;
        }
    </style>
</head>

<body>
<div class="container main-container">

    <!-- Header -->
    <div class="header">
        <h1><i class="bi bi-pencil-square"></i>
            Sentence Evaluator
        </h1>
        <p class="mb-0">
            Analyze text, count words and characters,
            and improve sentence grammar.
        </p>
    </div>

    <!-- Input Section -->
    <div class="panel">
        <h4 class="mb-3">
            <i class="bi bi-text-paragraph"></i>
            Enter Your Paragraph
        </h4>

        <form method="POST" id="evaluateForm">
            <textarea
                class="form-control"
                name="paragraph"
                id="paragraph"
                rows="7"
                placeholder="Enter your paragraph here..."
                required>{{ paragraph }}</textarea>

            <div class="d-flex flex-wrap gap-2 mt-3">
                <button type="submit"
                        class="btn btn-evaluate"
                        id="evaluateBtn">
                    <i class="bi bi-search"></i>
                    Evaluate Sentence
                </button>

                <button type="button"
                        class="btn btn-outline-secondary"
                        onclick="window.location.href='/'">
                    <i class="bi bi-arrow-clockwise"></i>
                    Reset
                </button>
            </div>
        </form>
    </div>

    <!-- Results Section -->
    {% if evaluated %}

    <h4 class="mb-3">Text Statistics</h4>

    <div class="row g-3 mb-4">
        {% for label, value, icon in stats %}
        <div class="col-6 col-md-4 col-lg-2">
            <div class="stat-card">
                <i class="bi {{ icon }}"></i>
                <div class="stat-value">{{ value }}</div>
                <div class="stat-label">{{ label }}</div>
            </div>
        </div>
        {% endfor %}
    </div>

    <!-- Corrected Paragraph -->
    <div class="panel">
        <div class="d-flex justify-content-between
                    align-items-center flex-wrap gap-2 mb-3">
            <h4 class="mb-0">
                <i class="bi bi-check-circle-fill text-success"></i>
                Corrected Paragraph
            </h4>

            {% if corrected is not none %}
            <button class="btn btn-outline-success btn-sm"
                    type="button"
                    onclick="copyText()"
                    id="copyBtn">
                <i class="bi bi-clipboard"></i>
                Copy
            </button>
            {% endif %}
        </div>

        {% if error %}
            <div class="alert alert-warning">
                {{ error }}
            </div>
        {% else %}
            <div class="corrected" id="correctedText">{{ corrected }}</div>

            <p class="text-muted mt-3 mb-0">
                Suggested corrections: {{ corrections }}
            </p>
        {% endif %}
    </div>

    {% endif %}

    <div class="footer">
        Sentence Evaluator | Python Flask + Bootstrap
    </div>
</div>

<script>
    function copyText() {
        const text = document.getElementById(
            "correctedText"
        ).innerText;

        navigator.clipboard.writeText(text)
            .then(function() {
                document.getElementById("copyBtn").innerText =
                    "Copied!";
            })
            .catch(function() {
                alert("Unable to copy. Select the text manually.");
            });
    }

    document.getElementById("evaluateForm")
        .addEventListener("submit", function() {
            const button = document.getElementById("evaluateBtn");
            button.disabled = true;
            button.innerText = "Evaluating...";
        });
</script>

</body>
</html>
"""


# Function to count paragraph statistics
def calculate_statistics(paragraph):
    words = len(paragraph.split())

    # Alphabetic letters only
    letters = sum(char.isalpha() for char in paragraph)

    # All characters, including spaces and punctuation
    characters = len(paragraph)

    spaces = paragraph.count(" ")

    # Approximate sentence count
    sentences = len([
        part for part in re.split(r"[.!?]+", paragraph)
        if part.strip()
    ])

    punctuation = sum(
        not char.isalnum() and not char.isspace()
        for char in paragraph
    )

    return [
        ("Words", words, "bi-file-word"),
        ("Letters", letters, "bi-alphabet"),
        ("Characters", characters, "bi-input-cursor-text"),
        ("Spaces", spaces, "bi-distribute-horizontal"),
        ("Sentences", sentences, "bi-chat-text"),
        ("Punctuation", punctuation, "bi-exclamation-circle")
    ]


# Function for grammar and spelling correction
def correct_sentence(paragraph):
    global tool

    with tool_lock:
        if tool is None:
            tool = language_tool_python.LanguageTool("en-US")

        matches = tool.check(paragraph)

        # Apply suggested corrections
        corrected = language_tool_python.utils.correct(
            paragraph, matches
        )

        return corrected, len(matches)


@app.route("/", methods=["GET", "POST"])
def home():
    paragraph = ""
    corrected = None
    stats = []
    corrections = 0
    evaluated = False
    error = None

    if request.method == "POST":
        paragraph = request.form.get("paragraph", "")

        if paragraph.strip():
            evaluated = True
            stats = calculate_statistics(paragraph)

            try:
                corrected, corrections = correct_sentence(
                    paragraph
                )
            except Exception:
                app.logger.exception("Grammar correction failed")
                error = (
                    "Grammar correction could not start. "
                    "Check your Java installation and internet "
                    "connection for the first-time setup."
                )

    return render_template_string(
        HTML,
        paragraph=paragraph,
        corrected=corrected,
        stats=stats,
        corrections=corrections,
        evaluated=evaluated,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)

# She go to school every day. He are a good student.