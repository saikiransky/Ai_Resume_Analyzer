# AI Resume Analyzer & ATS Score Predictor

An AI-powered web application that analyzes resumes against job descriptions, predicts ATS scores, identifies skill gaps, and generates personalized improvement suggestions using Google Gemini AI.

## Features

- **Resume Upload** — supports PDF and DOCX formats
- **ATS Score Prediction** — TF-IDF + cosine similarity scoring (0–100)
- **Skill Extraction** — automatically detects 100+ technical skills from resume and JD
- **Missing Skills Detection** — identifies gaps between your resume and job requirements
- **Role Classification** — predicts best-fit job role from resume content
- **AI Resume Feedback** — Gemini-powered analysis with specific improvement suggestions
- **Improved Bullet Points** — AI rewrites your resume bullets with stronger action verbs and metrics
- **Interview Question Generator** — tailored technical, behavioral, and situational questions
- **Cover Letter Generator** — personalized, keyword-optimized cover letters with download option
- **Interactive Dashboard** — ATS gauge, skill charts, role match visualizations

## Screenshots

_Upload your resume → get instant ATS score → explore 6 analysis tabs_

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit |
| AI | Google Gemini (`gemini-2.0-flash`) |
| NLP/ML | scikit-learn TF-IDF, cosine similarity |
| PDF Parsing | pdfplumber |
| DOCX Parsing | python-docx |
| Charts | Plotly |
| Data | pandas, numpy |

## Project Structure

```
resume-analyzer/
├── app.py                  # Main Streamlit application
├── requirements.txt        # Python dependencies
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml         # Streamlit server config
└── utils/
    ├── extractor.py        # PDF/DOCX text extraction
    ├── preprocessor.py     # Text cleaning & stopword removal
    ├── skills_extractor.py # Skills detection & gap analysis
    ├── ats_scorer.py       # TF-IDF cosine similarity ATS score
    ├── classifier.py       # Job role classifier
    └── gemini_client.py    # Gemini AI integration
```

## Installation

```bash
# Clone the repo
git clone https://github.com/yourusername/ai-resume-analyzer.git
cd ai-resume-analyzer/resume-analyzer

# Install dependencies
pip install -r requirements.txt

# Set your Gemini API key
export GEMINI_API_KEY="your_api_key_here"
# Get a free key at: https://aistudio.google.com/app/apikey

# Run the app
streamlit run app.py
```

## Usage

1. Open the app in your browser (default: `http://localhost:5000`)
2. Upload your resume (PDF or DOCX)
3. Paste the job description you're applying to
4. Click **Analyze Resume**
5. Explore the 6 analysis tabs:
   - **Dashboard** — ATS score gauge + visual charts
   - **Skills Analysis** — found skills, JD skills, missing skills, role match
   - **AI Feedback** — Gemini-powered detailed resume assessment
   - **Better Bullets** — AI-rewritten bullet points with before/after
   - **Interview Prep** — customized interview questions
   - **Cover Letter** — auto-generated cover letter (downloadable)

## Deployment on Streamlit Cloud

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select your repo → set main file to `resume-analyzer/app.py`
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GEMINI_API_KEY = "your_api_key_here"
   ```
5. Click **Deploy**

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | Yes | Google Gemini API key for AI features |

## ATS Score Interpretation

| Score | Label | Meaning |
|-------|-------|---------|
| 80–100 | Excellent | Strong keyword match, likely to pass ATS |
| 60–79 | Good | Good match, minor improvements needed |
| 40–59 | Fair | Moderate match, add missing keywords |
| 0–39 | Poor | Low match, significant revision needed |

## Future Enhancements

- Resume ranking system (compare multiple resumes)
- LinkedIn profile import
- Resume template generator
- Multi-language support
- Salary prediction based on skills
- Semantic similarity using sentence-transformers

## License

MIT
