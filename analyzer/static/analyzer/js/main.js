// ─── DOM refs ───────────────────────────────────────────────────────────────
const textarea    = document.getElementById('resumeText');
const wcBadge     = document.getElementById('wcBadge');
const analyzeBtn  = document.getElementById('analyzeBtn');
const btnLabel    = document.getElementById('btnLabel');
const spinner     = document.getElementById('spinner');
const resultsEl   = document.getElementById('results');
const errorBox    = document.getElementById('errorBox');
const resetBtn    = document.getElementById('resetBtn');

// ─── Sample Resumes ─────────────────────────────────────────────────────────
const SAMPLE_GOOD = `Jane Doe | jane@email.com | linkedin.com/in/janedoe | github.com/janedoe

SUMMARY
Results-driven Senior Software Engineer with 6 years of experience building scalable distributed systems. Passionate about clean code, performance optimization, and mentoring junior engineers.

EXPERIENCE
Senior Software Engineer — TechCorp Inc. (2020–Present)
• Led architecture of microservices platform serving 2M daily active users
• Reduced API response time by 65% through Redis caching and query optimization
• Built and deployed CI/CD pipeline cutting release cycle from 3 days to 4 hours
• Mentored 4 junior engineers, improving team velocity by 30%
• Drove adoption of TypeScript across 12 frontend repositories

Software Engineer — StartupXYZ (2018–2020)
• Developed real-time analytics dashboard processing 500K events/day using Python and Kafka
• Designed PostgreSQL schema reducing query time by 40%
• Delivered 15+ features on schedule across 6 product sprints

SKILLS
Python, JavaScript, TypeScript, Go, React, Django, FastAPI, PostgreSQL, Redis, AWS, Docker, Kubernetes, Terraform, Git, CI/CD, REST, GraphQL, Machine Learning

EDUCATION
B.S. Computer Science — State University (2018)

PROJECTS
• OpenMetrics: Open-source monitoring tool with 1,200 GitHub stars
• Built ML model achieving 94% accuracy on sentiment classification

CERTIFICATIONS
AWS Certified Solutions Architect | Google Professional Cloud Developer`;

const SAMPLE_WEAK = `John Smith
Email: john@email.com

Objective
Looking for a software developer job where I can use my skills.

Work History
Developer at Some Company (2019-2023)
- Was responsible for writing code
- Helped with database stuff
- Participated in team meetings
- Assisted senior developers with various tasks
- Familiar with Python and JavaScript
- Had exposure to cloud technologies

Education
Computer Science degree

Skills
I have knowledge of programming. Familiar with web development. Exposure to databases.`;

document.getElementById('sampleGood').addEventListener('click', () => {
  textarea.value = SAMPLE_GOOD; updateWC();
});
document.getElementById('sampleWeak').addEventListener('click', () => {
  textarea.value = SAMPLE_WEAK; updateWC();
});

function updateWC() {
  const words = textarea.value.trim().split(/\s+/).filter(Boolean).length;
  wcBadge.textContent = words + (words === 1 ? ' word' : ' words');
}
textarea.addEventListener('input', updateWC);

// ─── Analyze ─────────────────────────────────────────────────────────────────
analyzeBtn.addEventListener('click', async () => {
  const text = textarea.value.trim();
  if (!text) { showError('Please paste your resume text first.'); return; }

  setLoading(true);
  errorBox.style.display = 'none';
  resultsEl.style.display = 'none';

  try {
    const res  = await fetch('/analyze/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });
    const json = await res.json();
    if (!res.ok || !json.success) throw new Error(json.error || 'Unknown error');
    render(json.data);
  } catch (e) {
    showError('Error: ' + e.message);
  } finally {
    setLoading(false);
  }
});

resetBtn.addEventListener('click', () => {
  resultsEl.style.display = 'none';
  textarea.value = ''; updateWC();
  window.scrollTo({ top: 0, behavior: 'smooth' });
});

function setLoading(on) {
  analyzeBtn.disabled = on;
  btnLabel.style.display = on ? 'none' : 'inline';
  spinner.style.display  = on ? 'block' : 'none';
}
function showError(msg) {
  errorBox.textContent = '⚠ ' + msg;
  errorBox.style.display = 'block';
}

// ─── Render Results ───────────────────────────────────────────────────────────
function render(d) {
  // Score ring
  const circumference = 314;
  const offset = circumference - (d.score / 100) * circumference;
  setTimeout(() => {
    document.getElementById('ringProg').style.strokeDashoffset = offset;
  }, 80);

  document.getElementById('scoreNum').textContent = d.score;

  const gradeBadge = document.getElementById('gradeBadge');
  gradeBadge.textContent = 'Grade ' + d.grade;
  gradeBadge.className   = 'grade-badge grade-' + d.grade;

  const verdicts = { A: 'Excellent resume', B: 'Strong resume', C: 'Needs work', D: 'Significant improvements needed', F: 'Major revision needed' };
  document.getElementById('scoreVerdict').textContent = verdicts[d.grade] || '';

  // Stats
  document.getElementById('statWords').textContent    = d.word_count;
  document.getElementById('statMetrics').textContent  = d.num_metrics;
  document.getElementById('statVerbs').textContent    = d.action_verbs.length;
  document.getElementById('statSections').textContent = d.sections.length;
  document.getElementById('statRead').textContent     = d.readability;
  document.getElementById('statSentiment').textContent = d.sentiment.label;

  // Breakdown bars
  const breakdownNames = {
    action_verbs:   'Action Verbs',
    quantification: 'Quantification',
    tech_skills:    'Tech Skills',
    sections:       'Sections',
    length:         'Length',
    weak_words:     'Weak Language',
    readability:    'Readability',
  };
  const maxes = { action_verbs:20, quantification:20, tech_skills:20, sections:15, length:10, weak_words:15, readability:15 };
  const bl = document.getElementById('breakdownList');
  bl.innerHTML = '';
  for (const [key, label] of Object.entries(breakdownNames)) {
    const raw = d.breakdown[key];
    const isNeg = raw < 0;
    const abs = Math.abs(raw);
    const max = maxes[key];
    const pct = Math.min(100, (abs / max) * 100);
    bl.innerHTML += `
      <div class="breakdown-item">
        <div class="breakdown-name">${label}</div>
        <div class="bar-track"><div class="bar-fill ${isNeg ? 'bar-neg' : 'bar-pos'}" style="width:${pct}%"></div></div>
        <div class="breakdown-val">${raw > 0 ? '+' : ''}${raw}</div>
      </div>`;
  }

  // Suggestions
  const icons = { error:'🔴', warning:'🟡', info:'🔵', success:'🟢' };
  const sl = document.getElementById('suggestionsList');
  sl.innerHTML = '';
  d.suggestions.forEach((s, i) => {
    const div = document.createElement('div');
    div.className = 'suggestion ' + s.type;
    div.style.animationDelay = (i * 0.07) + 's';
    div.innerHTML = `<div class="sug-icon">${icons[s.type]||'•'}</div>
      <div><div class="sug-title">${s.title}</div><div class="sug-body">${s.body}</div></div>`;
    sl.appendChild(div);
  });

  // Tech Skills
  const ts = document.getElementById('techSkillsOut');
  ts.innerHTML = '';
  if (Object.keys(d.tech_skills).length === 0) {
    ts.innerHTML = '<p style="color:var(--ink3);font-size:13px">No technical skills detected.</p>';
  } else {
    for (const [cat, skills] of Object.entries(d.tech_skills)) {
      ts.innerHTML += `<div class="skill-category">
        <div class="skill-cat-label">${cat.toUpperCase()}</div>
        <div class="tag-list">${skills.map(s => `<span class="tag skill">${s}</span>`).join('')}</div>
      </div>`;
    }
  }

  // Soft skills + verbs
  const so = document.getElementById('softOut');
  so.innerHTML = '';
  if (d.soft_skills.length) {
    so.innerHTML += `<div class="skill-category"><div class="skill-cat-label">SOFT SKILLS</div>
      <div class="tag-list">${d.soft_skills.map(s => `<span class="tag soft">${s}</span>`).join('')}</div></div>`;
  }
  if (d.action_verbs.length) {
    so.innerHTML += `<div class="skill-category"><div class="skill-cat-label">ACTION VERBS</div>
      <div class="tag-list">${d.action_verbs.map(v => `<span class="tag verb">${v}</span>`).join('')}</div></div>`;
  }
  if (!d.soft_skills.length && !d.action_verbs.length) {
    so.innerHTML = '<p style="color:var(--ink3);font-size:13px">None detected.</p>';
  }

  // Weak words
  const ws = document.getElementById('weakSection');
  if (d.weak_words.length) {
    ws.style.display = 'block';
    document.getElementById('weakList').innerHTML =
      d.weak_words.map(w => `<span class="tag weak">${w}</span>`).join('');
  } else {
    ws.style.display = 'none';
  }

  resultsEl.style.display = 'block';
  resultsEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
}
