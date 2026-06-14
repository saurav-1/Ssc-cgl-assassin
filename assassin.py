import os
import json
import re
from flask import Flask, request, render_template_string
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

app = Flask(__name__)

if not os.environ.get("GEMINI_API_KEY"):
    raise ValueError("CRITICAL ERROR: No GEMINI_API_KEY found.")

client = genai.Client()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SSC CGL Weakness Assassin</title>
    <style>
        :root {
            color-scheme: dark;
            --bg: #09090b;
            --surface: #18181b;
            --field: #27272a;
            --text: #fafafa;
            --muted: #a1a1aa;
            --secondary: #d4d4d8;
            --border: #3f3f46;
            --soft-border: #27272a;
            --heading: #fca5a5;
            --accent: #dc2626;
            --accent-hover: #b91c1c;
            --focus: #f87171;
            --info-bg: #0f172a;
            --info-border: #3b82f6;
            --info-text: #cbd5e1;
            --info-heading: #60a5fa;
            --warning: #fbbf24;
            --error-bg: #7f1d1d;
            --error-text: #fecaca;
            --shadow: rgba(220, 38, 38, 0.15);
        }

        [data-theme="light"] {
            color-scheme: light;
            --bg: #f8fafc;
            --surface: #ffffff;
            --field: #f1f5f9;
            --text: #111827;
            --muted: #4b5563;
            --secondary: #374151;
            --border: #cbd5e1;
            --soft-border: #e2e8f0;
            --heading: #991b1b;
            --accent: #dc2626;
            --accent-hover: #991b1b;
            --focus: #dc2626;
            --info-bg: #eff6ff;
            --info-border: #2563eb;
            --info-text: #1e3a8a;
            --info-heading: #1d4ed8;
            --warning: #92400e;
            --error-bg: #fee2e2;
            --error-text: #991b1b;
            --shadow: rgba(15, 23, 42, 0.08);
        }

        html { box-sizing: border-box; }
        *, *::before, *::after { box-sizing: inherit; }
        body { font-family: system-ui, -apple-system, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; line-height: 1.6; background-color: var(--bg); color: var(--text); overflow-x: hidden; transition: background-color 0.2s, color 0.2s; }
        .form-container { min-width: 0; background: var(--surface); padding: 25px; border-radius: 8px; margin-bottom: 30px; border: 1px solid var(--soft-border); box-shadow: 0 4px 20px var(--shadow); }
        input, select, textarea, button { padding: 12px; margin: 8px 0 16px 0; width: 100%; box-sizing: border-box; border-radius: 6px; border: 1px solid var(--border); background: var(--field); color: var(--text); font-size: 16px; font-family: inherit; }
        input, select, textarea { min-width: 0; }
        input:focus, select:focus, textarea:focus, button:focus-visible { outline: 3px solid color-mix(in srgb, var(--focus), transparent 70%); outline-offset: 2px; }
        textarea { resize: vertical; }
        button { background: var(--accent); color: #fff; border: none; cursor: pointer; font-weight: bold; transition: background 0.2s; text-transform: uppercase; letter-spacing: 1px; margin-top: 10px; }
        button:hover { background: var(--accent-hover); }
        h1, h2 { color: var(--heading); overflow-wrap: anywhere; }
        .quiz-container { min-width: 0; padding: 30px; border-radius: 8px; background: var(--surface); border: 1px solid var(--soft-border); }
        .question { margin-bottom: 35px; padding-bottom: 20px; border-bottom: 1px solid var(--border); }
        .options { list-style-type: upper-alpha; margin-top: 15px; color: var(--secondary); }
        .options li { margin-bottom: 10px; padding: 10px; background: var(--field); border-radius: 4px; }
        details { margin-top: 15px; background: var(--info-bg); padding: 15px; border-radius: 6px; border-left: 4px solid var(--info-border); }
        summary { font-weight: bold; cursor: pointer; color: var(--info-heading); outline: none; }
        .explanation { margin-top: 10px; font-size: 15px; color: var(--info-text); }
        .trick { margin-top: 10px; font-size: 15px; color: var(--warning); font-weight: 500; }
        .top-bar { display: flex; align-items: flex-start; justify-content: flex-end; gap: 10px; margin-bottom: 12px; flex-wrap: wrap; }
        .intro { color: var(--muted); }
        .utility-toggle { flex: 0 0 auto; display: inline-flex; width: auto; min-height: 42px; align-items: center; justify-content: center; gap: 8px; padding: 9px 12px; margin: 0; border: 1px solid var(--border); background: var(--field); color: var(--text); text-transform: none; letter-spacing: 0; font-size: 14px; }
        .utility-toggle:hover { background: var(--surface); }
        .meta-text { color: var(--muted); margin-bottom: 30px; }
        .instructions-box { margin-bottom: 28px; padding: 16px; border-radius: 6px; background: var(--info-bg); border: 1px solid var(--info-border); color: var(--info-text); }
        .instructions-title { display: block; margin-bottom: 6px; color: var(--info-heading); }
        .error-box { background: var(--error-bg); color: var(--error-text); padding: 12px; border-radius: 6px; margin-top: 10px; }
        .question, .options li, details, .explanation, .trick, .error-box, .instructions-box { overflow-wrap: anywhere; }
        @media (max-width: 560px) {
            body { margin: 16px auto; padding: 14px; }
            h1 { font-size: 24px; }
            h2 { font-size: 22px; }
            .top-bar { align-items: stretch; flex-direction: column; }
            .utility-toggle { width: 100%; }
            .form-container, .quiz-container { padding: 20px; }
        }
    </style>
    <script>
        function applyTheme(theme) {
            document.documentElement.setAttribute("data-theme", theme);
            localStorage.setItem("theme", theme);

            var toggle = document.getElementById("theme_toggle");
            if (toggle) {
                var nextTheme = theme === "dark" ? "light" : "dark";
                toggle.textContent = "Switch to " + nextTheme.charAt(0).toUpperCase() + nextTheme.slice(1);
                toggle.setAttribute("aria-label", "Switch to " + nextTheme + " theme");
            }
        }

        function toggleTheme() {
            var currentTheme = document.documentElement.getAttribute("data-theme") || "dark";
            applyTheme(currentTheme === "dark" ? "light" : "dark");
        }

        function applyLanguage(language) {
            document.documentElement.setAttribute("lang", language === "hi" ? "hi" : "en");
            localStorage.setItem("language", language);

            var languageInput = document.getElementById("language_input");
            if (languageInput) {
                languageInput.value = language;
            }

            document.querySelectorAll("[data-en][data-hi]").forEach(function (element) {
                element.textContent = element.getAttribute(language === "hi" ? "data-hi" : "data-en");
            });

            document.querySelectorAll("[data-placeholder-en][data-placeholder-hi]").forEach(function (element) {
                element.placeholder = element.getAttribute(language === "hi" ? "data-placeholder-hi" : "data-placeholder-en");
            });

            var toggle = document.getElementById("language_toggle");
            if (toggle) {
                toggle.textContent = language === "hi" ? "English" : "हिन्दी";
                toggle.setAttribute("aria-label", language === "hi" ? "Switch to English" : "हिन्दी में बदलें");
            }

            toggleInputMode();
        }

        function toggleLanguage() {
            var currentLanguage = localStorage.getItem("language") || "en";
            applyLanguage(currentLanguage === "hi" ? "en" : "hi");
        }

        function toggleInputMode() {
            var mode = document.getElementById("target_type").value;
            var label = document.getElementById("dynamic_label");
            var inputArea = document.getElementById("user_input");
            var language = localStorage.getItem("language") || "en";
            
            if (mode === "question") {
                label.innerHTML = language === "hi" ? "<strong>जो सवाल गलत हुआ था, उसे यहां पेस्ट करें:</strong>" : "<strong>Paste the Exact Question You Missed:</strong>";
                inputArea.placeholder = language === "hi" ? "जैसे, कोई धनराशि 3 वर्षों में 850 रुपये और 4 वर्षों में 925 रुपये हो जाती है। मूलधन क्या है?" : "e.g., A sum of money amounts to Rs. 850 in 3 years and to Rs. 925 in 4 years. What is the sum?";
            } else {
                label.innerHTML = language === "hi" ? "<strong>कमजोर टॉपिक लिखें:</strong>" : "<strong>Specify the Broad Topic:</strong>";
                inputArea.placeholder = language === "hi" ? "जैसे, चक्रवृद्धि ब्याज अर्धवार्षिक, सिलोजिज्म, Active/Passive Voice..." : "e.g., Compound Interest Half-Yearly, Syllogisms, Active/Passive Voice...";
            }
        }

        function initializePage() {
            var savedTheme = localStorage.getItem("theme") || "dark";
            var savedLanguage = localStorage.getItem("language") || "{{ language }}";
            applyTheme(savedTheme);
            applyLanguage(savedLanguage);
        }
    </script>
</head>
<body onload="initializePage()">
    <div class="form-container">
        <div class="top-bar">
            <button type="button" id="language_toggle" class="utility-toggle" onclick="toggleLanguage()">हिन्दी</button>
            <button type="button" id="theme_toggle" class="utility-toggle" onclick="toggleTheme()">Switch to Light</button>
        </div>
        <h2 style="margin-top: 0;">SSC CGL Weakness Assassin 🎯</h2>
        <p class="intro" data-en="Target your weaknesses. Generate Tier 1 level PYQ-style drills instantly." data-hi="अपनी कमजोरियों को टारगेट करें। तुरंत Tier 1 स्तर की PYQ-style प्रैक्टिस बनाएं।">Target your weaknesses. Generate Tier 1 level PYQ-style drills instantly.</p>
        <form method="POST">
            <input type="hidden" name="language" id="language_input" value="{{ language }}">
            <label><strong data-en="Subject:" data-hi="विषय:">Subject:</strong></label>
            <select name="subject" required>
                <option value="Quantitative Aptitude" data-en="Quantitative Aptitude" data-hi="गणित" {% if subject == 'Quantitative Aptitude' %}selected{% endif %}>Quantitative Aptitude</option>
                <option value="General Intelligence & Reasoning" data-en="General Intelligence & Reasoning" data-hi="रीजनिंग" {% if subject == 'General Intelligence & Reasoning' %}selected{% endif %}>General Intelligence & Reasoning</option>
                <option value="English Comprehension" data-en="English Comprehension" data-hi="अंग्रेजी" {% if subject == 'English Comprehension' %}selected{% endif %}>English Comprehension</option>
                <option value="General Awareness" data-en="General Awareness" data-hi="सामान्य जागरूकता" {% if subject == 'General Awareness' %}selected{% endif %}>General Awareness</option>
            </select>

            <label><strong data-en="Target Type:" data-hi="टारगेट प्रकार:">Target Type:</strong></label>
            <select name="target_type" id="target_type" onchange="toggleInputMode()" required>
                <option value="topic" data-en="Target a Broad Topic" data-hi="किसी टॉपिक पर अभ्यास करें" {% if target_type == 'topic' %}selected{% endif %}>Target a Broad Topic</option>
                <option value="question" data-en="Analyze a Specific Question I Missed" data-hi="गलत हुए सवाल का विश्लेषण करें" {% if target_type == 'question' %}selected{% endif %}>Analyze a Specific Question I Missed</option>
            </select>
            
            <label id="dynamic_label"><strong>Specify the Broad Topic:</strong></label>
            <textarea name="user_input" id="user_input" rows="3" required>{{ user_input }}</textarea>
            
            <label><strong data-en="Drill Intensity (Number of Questions):" data-hi="ड्रिल इंटेंसिटी (सवालों की संख्या):">Drill Intensity (Number of Questions):</strong></label>
            <select name="num_questions" required>
                <option value="5" data-en="5 Questions (Quick Fix)" data-hi="5 सवाल (Quick Fix)" {% if num_questions == '5' %}selected{% endif %}>5 Questions (Quick Fix)</option>
                <option value="10" data-en="10 Questions (Standard Drill)" data-hi="10 सवाल (Standard Drill)" {% if num_questions == '10' %}selected{% endif %}>10 Questions (Standard Drill)</option>
                <option value="15" data-en="15 Questions (Deep Burn)" data-hi="15 सवाल (Deep Burn)" {% if num_questions == '15' %}selected{% endif %}>15 Questions (Deep Burn)</option>
            </select>

            <button type="submit" data-en="Generate Attack Plan" data-hi="Attack Plan बनाएं">Generate Attack Plan</button>
        </form>
        {% if error %}
            <div class="error-box">
                <strong data-en="System Error:" data-hi="सिस्टम एरर:">System Error:</strong> {{ error }}
            </div>
        {% endif %}
    </div>

    {% if data %}
    <div class="quiz-container">
        <h1><span data-en="Target:" data-hi="टारगेट:">Target:</span> {{ data.title }}</h1>
        <p class="meta-text"><em><span data-en="Generating" data-hi="बनाए जा रहे हैं">Generating</span> {{ num_questions }} <span data-en="questions inspired by SSC CGL PYQs." data-hi="SSC CGL PYQ-style सवाल।">questions inspired by SSC CGL PYQs.</span></em></p>

        {% if data.instructions %}
        <div class="instructions-box">
            <strong class="instructions-title" data-en="Instructions" data-hi="निर्देश">Instructions</strong>
            {{ data.instructions }}
        </div>
        {% endif %}
        
        {% for q in data.questions %}
        <div class="question">
            <div style="font-size: 18px; font-weight: bold;">Q{{ loop.index }}. {{ q.question }}</div>
            <ol class="options">
                {% for opt in q.options %}
                <li>{{ opt }}</li>
                {% endfor %}
            </ol>
            
            <details>
                <summary data-en="Reveal Answer & Analysis" data-hi="उत्तर और विश्लेषण देखें">Reveal Answer & Analysis</summary>
                <div class="explanation">
                    <strong data-en="Correct Answer:" data-hi="सही उत्तर:">Correct Answer:</strong> {{ q.answer }}<br><br>
                    <strong data-en="Analysis:" data-hi="विश्लेषण:">Analysis:</strong> {{ q.explanation }}
                </div>
                <div class="trick">
                    ⚡ <strong data-en="Exam Trick:" data-hi="Exam Trick:">Exam Trick:</strong> {{ q.trick }}
                </div>
            </details>
        </div>
        {% endfor %}
    </div>
    {% endif %}
</body>
</html>
"""

def generate_assassin_data(subject, target_type, user_input, num_questions, language="en"):
    use_hindi = language == "hi"
    output_language_instruction = (
        "Return the JSON values in Hindi. Use clear, natural Hinglish/Hindi suitable for SSC CGL students. "
        "For English Comprehension questions, keep the English grammar question text/options in English where needed, "
        "but write explanations and tricks in Hindi."
        if use_hindi
        else "Return the JSON values in English."
    )
    
    # Dynamically change the instructions based on what the user inputted
    if target_type == "question":
        context_instruction = f"""
        The candidate completely failed the following question on a recent mock test:
        "{user_input}"
        
        Your Job:
        1. Analyze the exact underlying concept, trap, or trick present in that specific question.
        2. Generate exactly {num_questions} new questions that test that EXACT same concept. Do not just repeat the question with different numbers; change the context but keep the logical trap identical.
        """
        title_prefix = "गलत सवाल का कॉन्सेप्ट एनालिसिस" if use_hindi else "Concept Analysis of Missed Question"
    else:
        context_instruction = f"""
        The candidate has identified a critical weakness in the following broad topic: "{user_input}".
        Generate exactly {num_questions} high-difficulty questions to ruthlessly test this weakness.
        """
        title_prefix = f"ड्रिल: {user_input}" if use_hindi else f"Drill: {user_input}"

    prompt = f"""
    You are a ruthless, expert examiner for the Indian SSC CGL Tier 1 exam.
    Subject Domain: {subject}
    
    {context_instruction}
    
    CRITICAL INSTRUCTION: The generated questions MUST closely mimic the style, difficulty, and phrasing of actual SSC CGL Previous Year Questions (PYQs). 
    LANGUAGE INSTRUCTION: {output_language_instruction}
    SHARED DIRECTIONS INSTRUCTION: If the questions share any common directions/instructions, put that text once in the top-level "instructions" field. Do NOT repeat shared directions inside each question. If there are no shared directions, set "instructions" to an empty string.
    
    You MUST return the output ONLY as a valid JSON object with this exact structure. 
    Ensure the "questions" array contains exactly {num_questions} items.
    {{
        "title": "{title_prefix}",
        "instructions": "Shared directions/instructions for the whole drill, or an empty string if none",
        "questions": [
            {{
                "question": "Only the actual question text. Do not include directions that are common to all questions.",
                "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
                "answer": "The exact text of the correct option",
                "explanation": "A brutal, clear step-by-step mathematical or logical breakdown of how to solve it.",
                "trick": "One quick shortcut, formula, or elimination method to solve this faster in a timed exam."
            }}
        ]
    }}
    """
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
        )
    )
    
    data = json.loads(response.text.strip())
    return normalize_data(data)

def clean_option_text(option):
    return re.sub(r"^\s*[A-Da-d][\.\):\-]\s*", "", str(option)).strip()

def normalize_data(data):
    data["instructions"] = str(data.get("instructions", "") or "").strip()
    for question in data.get("questions", []):
        question["question"] = str(question.get("question", "")).strip()
        question["options"] = [clean_option_text(opt) for opt in question.get("options", [])]
        if "answer" in question:
            question["answer"] = clean_option_text(question["answer"])
    return data

@app.route("/", methods=["GET", "POST"])
def index():
    data = None
    error = None
    subject = "Quantitative Aptitude"
    target_type = "topic"
    user_input = ""
    num_questions = "5"
    language = "en"

    if request.method == "POST":
        subject = request.form.get("subject", "Quantitative Aptitude")
        target_type = request.form.get("target_type", "topic")
        user_input = request.form.get("user_input", "").strip()
        num_questions = request.form.get("num_questions", "5")
        language = request.form.get("language", "en")
        if language not in {"en", "hi"}:
            language = "en"
        
        try:
            data = generate_assassin_data(subject, target_type, user_input, num_questions, language)
        except Exception as e:
            error = f"API Error: {str(e)}"

    return render_template_string(
        HTML_TEMPLATE, 
        data=data, 
        error=error,
        subject=subject,
        target_type=target_type,
        user_input=user_input,
        num_questions=num_questions,
        language=language
    )

if __name__ == "__main__":
    print("\n" + "="*50)
    print("🎯 ASSASSIN PROTOCOL V2 INITIATED")
    print("👉 Open: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True)
