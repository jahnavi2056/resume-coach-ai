"""
Pure Python AI Resume Analyzer — zero API keys, zero external calls.
Uses: TextBlob (sentiment), regex patterns, keyword matching, rule-based scoring.
"""
import re
import math
from textblob import TextBlob

# ─── Keyword Libraries ────────────────────────────────────────────────────────

TECH_SKILLS = {
    'languages': ['python','javascript','typescript','java','c++','c#','go','rust','swift','kotlin','php','ruby','scala','r','matlab'],
    'web': ['react','angular','vue','django','flask','fastapi','node','express','nextjs','html','css','tailwind','bootstrap'],
    'data': ['sql','mysql','postgresql','mongodb','redis','elasticsearch','pandas','numpy','tensorflow','pytorch','sklearn','spark','hadoop','tableau','powerbi'],
    'cloud': ['aws','azure','gcp','docker','kubernetes','terraform','jenkins','ci/cd','devops','linux','git','github','gitlab'],
    'other': ['rest','api','graphql','microservices','agile','scrum','jira','figma','machine learning','deep learning','nlp','blockchain'],
}

SOFT_SKILLS = ['leadership','communication','collaboration','problem solving','critical thinking',
                'project management','mentoring','team player','adaptable','creative','analytical',
                'detail oriented','organized','self motivated','initiative']

ACTION_VERBS = ['led','built','developed','designed','implemented','architected','optimized','improved',
                'reduced','increased','delivered','launched','created','managed','coordinated','automated',
                'streamlined','drove','achieved','established','scaled','migrated','deployed','engineered',
                'spearheaded','transformed','accelerated','negotiated','mentored','trained']

WEAK_WORDS = ['responsible for','helped with','assisted','worked on','was involved','duties included',
              'participated in','contributed to','familiar with','exposure to','knowledge of']

RESUME_SECTIONS = ['experience','education','skills','projects','summary','objective',
                   'certifications','awards','publications','languages','interests']

# ─── Scoring Weights ──────────────────────────────────────────────────────────

WEIGHTS = {
    'action_verbs':   20,
    'quantification': 20,
    'tech_skills':    20,
    'sections':       15,
    'length':         10,
    'weak_words':     -15,
    'readability':    15,
}

# ─── Helpers ──────────────────────────────────────────────────────────────────

def clean(text):
    return re.sub(r'\s+', ' ', text.lower().strip())

def sentences(text):
    # Simple sentence splitter — no NLTK needed
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p.strip() for p in parts if len(p.strip()) > 10]

def word_count(text):
    return len(text.split())

def count_numbers(text):
    return len(re.findall(r'\b\d[\d%+,x]*\b', text))

# ─── Analysis Functions ───────────────────────────────────────────────────────

def find_tech_skills(text):
    found = {}
    t = clean(text)
    for category, skills in TECH_SKILLS.items():
        hits = [s for s in skills if re.search(r'\b' + re.escape(s) + r'\b', t)]
        if hits:
            found[category] = hits
    return found

def find_soft_skills(text):
    t = clean(text)
    return [s for s in SOFT_SKILLS if s in t]

def find_action_verbs(text):
    t = clean(text)
    return [v for v in ACTION_VERBS if re.search(r'\b' + v + r'\b', t)]

def find_weak_words(text):
    t = clean(text)
    return [w for w in WEAK_WORDS if w in t]

def find_sections(text):
    t = clean(text)
    return [s for s in RESUME_SECTIONS if re.search(r'\b' + s + r'\b', t)]

def readability_score(text):
    """Flesch Reading Ease approximation — no NLTK needed."""
    sents = sentences(text)
    words = text.split()
    if not sents or not words:
        return 50
    syllables = sum(count_syllables(w) for w in words)
    asl = len(words) / len(sents)
    asw = syllables / len(words)
    score = 206.835 - (1.015 * asl) - (84.6 * asw)
    return max(0, min(100, score))

def count_syllables(word):
    word = word.lower().strip(".,!?;:")
    if len(word) <= 3:
        return 1
    vowels = re.findall(r'[aeiou]+', word)
    return max(1, len(vowels))

def sentiment_analysis(text):
    blob = TextBlob(text)
    return {
        'polarity':     round(blob.sentiment.polarity, 3),
        'subjectivity': round(blob.sentiment.subjectivity, 3),
        'label': 'Confident' if blob.sentiment.polarity > 0.1
                 else 'Neutral' if blob.sentiment.polarity > -0.1
                 else 'Negative'
    }

# ─── Score Calculator ─────────────────────────────────────────────────────────

def compute_score(text):
    wc       = word_count(text)
    verbs    = find_action_verbs(text)
    numbers  = count_numbers(text)
    skills   = find_tech_skills(text)
    sections = find_sections(text)
    weak     = find_weak_words(text)
    read     = readability_score(text)

    scores = {}

    # Action verbs (0–20)
    scores['action_verbs'] = min(20, len(verbs) * 2)

    # Quantification — numbers prove impact (0–20)
    scores['quantification'] = min(20, numbers * 3)

    # Tech skills breadth (0–20)
    total_skills = sum(len(v) for v in skills.values())
    scores['tech_skills'] = min(20, total_skills * 2)

    # Section completeness (0–15)
    scores['sections'] = min(15, len(sections) * 2)

    # Length (ideal 400–800 words)
    if 400 <= wc <= 800:
        scores['length'] = 10
    elif 300 <= wc < 400 or 800 < wc <= 1000:
        scores['length'] = 7
    else:
        scores['length'] = 3

    # Weak language penalty (0 to -15)
    scores['weak_words'] = max(-15, -len(weak) * 5)

    # Readability (0–15): best 60–70 range for professional docs
    if 50 <= read <= 70:
        scores['readability'] = 15
    elif 40 <= read < 50 or 70 < read <= 80:
        scores['readability'] = 10
    else:
        scores['readability'] = 5

    total = sum(scores.values())
    total = max(0, min(100, total))
    return total, scores

# ─── Suggestions Engine ───────────────────────────────────────────────────────

def generate_suggestions(text, scores):
    suggestions = []
    verbs   = find_action_verbs(text)
    numbers = count_numbers(text)
    weak    = find_weak_words(text)
    skills  = find_tech_skills(text)
    wc      = word_count(text)

    if scores['action_verbs'] < 10:
        missing = [v for v in ['led','built','achieved','optimized','delivered'] if v not in verbs][:3]
        suggestions.append({
            'type': 'warning',
            'title': 'Weak Action Verbs',
            'body': f'Use stronger action verbs. Try: {", ".join(missing)}. Found only {len(verbs)} strong verbs.'
        })

    if scores['quantification'] < 10:
        suggestions.append({
            'type': 'warning',
            'title': 'Missing Metrics',
            'body': f'Add numbers to prove impact. e.g. "Reduced load time by 40%" or "Managed team of 8". Only {numbers} quantified claims found.'
        })

    if weak:
        suggestions.append({
            'type': 'error',
            'title': 'Passive Language Detected',
            'body': f'Remove weak phrases: "{weak[0]}". Replace with direct action verbs showing ownership.'
        })

    if scores['sections'] < 10:
        missing_sections = [s for s in ['summary','experience','skills','education','projects']
                            if s not in find_sections(text)]
        suggestions.append({
            'type': 'info',
            'title': 'Missing Sections',
            'body': f'Consider adding: {", ".join(missing_sections[:3])}. ATS scanners look for standard section headers.'
        })

    if wc < 300:
        suggestions.append({
            'type': 'warning',
            'title': 'Resume Too Short',
            'body': f'Only {wc} words found. Aim for 400–700 words with detailed bullet points per role.'
        })
    elif wc > 1000:
        suggestions.append({
            'type': 'info',
            'title': 'Resume May Be Too Long',
            'body': f'{wc} words detected. Keep to 1 page (≈500 words) for under 10 years experience.'
        })

    if not skills:
        suggestions.append({
            'type': 'error',
            'title': 'No Technical Skills Found',
            'body': 'Add a dedicated "Skills" section listing languages, frameworks, tools, and platforms.'
        })
    elif scores['tech_skills'] < 10:
        suggestions.append({
            'type': 'info',
            'title': 'Expand Technical Skills',
            'body': f'Only {sum(len(v) for v in skills.values())} skills detected. Add cloud, databases, and tools relevant to your target role.'
        })

    if not suggestions:
        suggestions.append({
            'type': 'success',
            'title': 'Great Structure!',
            'body': 'Your resume covers the key bases. Fine-tune with role-specific keywords from the job description.'
        })

    return suggestions

# ─── Main Entry Point ─────────────────────────────────────────────────────────

def analyze_resume(text):
    if len(text.strip()) < 50:
        raise ValueError("Resume text is too short. Please paste the full resume.")

    total_score, breakdown = compute_score(text)
    tech_skills   = find_tech_skills(text)
    soft_skills   = find_soft_skills(text)
    action_verbs  = find_action_verbs(text)
    weak_words    = find_weak_words(text)
    sections      = find_sections(text)
    sentiment     = sentiment_analysis(text)
    suggestions   = generate_suggestions(text, breakdown)
    wc            = word_count(text)
    read_score    = round(readability_score(text), 1)

    # Grade
    if total_score >= 80:   grade = 'A'
    elif total_score >= 65: grade = 'B'
    elif total_score >= 50: grade = 'C'
    elif total_score >= 35: grade = 'D'
    else:                   grade = 'F'

    return {
        'score':       total_score,
        'grade':       grade,
        'word_count':  wc,
        'readability': read_score,
        'sentiment':   sentiment,
        'breakdown':   breakdown,
        'tech_skills': tech_skills,
        'soft_skills': soft_skills,
        'action_verbs': action_verbs[:10],
        'weak_words':  weak_words,
        'sections':    sections,
        'suggestions': suggestions,
        'num_metrics': count_numbers(text),
    }
