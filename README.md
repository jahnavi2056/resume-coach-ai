# ResumeCoach AI — Django + Local AI (No API Key)

A full end-to-end AI project built with **Django** and **HTML/CSS/JS**.
Analyzes resumes using **pure Python NLP** — no API keys, no external AI services,
no data leaves your machine.

---

## ✅ What It Does

- **Scores** your resume out of 100 with a letter grade (A–F)
- **Detects** technical skills (50+ keywords across 4 categories)
- **Flags** weak passive language ("responsible for", "helped with", etc.)
- **Counts** quantified achievements (numbers prove impact)
- **Checks** action verb strength
- **Calculates** Flesch readability score
- **Runs sentiment analysis** via TextBlob
- **Gives actionable suggestions** with color-coded severity

---

## 📁 Project Structure

```
resume_coach/
├── manage.py
├── requirements.txt
├── resume_coach/            ← Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── analyzer/                ← Django app
    ├── ai_engine.py         ← ALL AI logic (pure Python, no API key) ⭐
    ├── views.py
    ├── urls.py
    ├── templates/analyzer/index.html
    └── static/analyzer/
        ├── css/style.css
        └── js/main.js
```

---

## ▶️ Setup & Run (5 steps)

```bash
# 1. Enter the project folder
cd resume_coach

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server  (NO API KEY NEEDED)
python manage.py runserver

# 5. Open in browser
# → http://127.0.0.1:8000
```

That's it. No `.env` file. No API key. No accounts.

---

## 🧠 How the AI Works (ai_engine.py)

The intelligence is entirely local rule-based + statistical NLP:

| Feature | Method |
|---|---|
| Sentiment | TextBlob polarity/subjectivity |
| Readability | Flesch Reading Ease formula |
| Skill detection | Regex keyword matching (50+ skills) |
| Action verb scoring | Curated list of 30 strong verbs |
| Weak language detection | Pattern matching on 15 passive phrases |
| Quantification | Regex counting numbers/percentages |
| Section detection | Keyword scan for standard resume headers |
| Scoring | Weighted multi-factor formula |

---

## 🔌 API Endpoint

**POST** `/analyze/`

```json
// Request
{ "text": "Your resume text here..." }

// Response
{
  "success": true,
  "data": {
    "score": 74,
    "grade": "B",
    "word_count": 512,
    "readability": 58.3,
    "sentiment": { "polarity": 0.3, "subjectivity": 0.6, "label": "Confident" },
    "tech_skills": { "languages": ["python", "javascript"], "cloud": ["aws"] },
    "action_verbs": ["led", "built", "optimized"],
    "weak_words": [],
    "suggestions": [...],
    "breakdown": { "action_verbs": 14, "quantification": 18, ... }
  }
}
```
