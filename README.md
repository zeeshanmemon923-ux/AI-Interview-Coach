# 🎯 AI Interview Coach — Pakistan

Practice for Pakistani tech company interviews using AI feedback and voice input.

**Supports:** 10Pearls · Arbisoft · Systems Ltd · Netsol · Contour Software

## Features

- 5 role tracks: ML Engineer, NLP/GenAI, Data Analyst, Python Developer, General HR
- Structured feedback: score out of 10, what worked, what to improve, ideal answer
- Voice input using OpenAI Whisper — speak your answer instead of typing
- Urdu language mode — questions and feedback in Urdu
- Session score tracking — see your average score across all questions
- Retry same question to practice improvement

## Tech Stack

- [LangChain](https://langchain.com) — conversation memory and chain management
- [OpenAI GPT-3.5-turbo](https://openai.com) — feedback generation
- [OpenAI Whisper](https://openai.com/research/whisper) — speech-to-text
- [Streamlit](https://streamlit.io) — web UI and deployment

## Local Setup

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/ai-interview-coach
cd ai-interview-coach

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your API key
cp .env.example .env
# Edit .env and add your OpenAI API key

# 5. Run the app
streamlit run app.py
```

## Deploy to Streamlit Cloud

1. Push this repo to GitHub (must be public)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Set main file path to `app.py`
5. In Advanced Settings → Secrets, add:
   ```
   OPENAI_API_KEY = "sk-your-key-here"
   ```
6. Click Deploy — live in ~2 minutes

## Project Structure

```
ai-interview-coach/
├── app.py           # Main Streamlit UI
├── coach.py         # LangChain chain + feedback parser
├── prompts.py       # System prompts (English + Urdu)
├── questions.py     # Question bank by role
├── transcriber.py   # Whisper audio transcription
├── requirements.txt
├── .gitignore
└── .env.example
```

## Built by

SZABIST BS AI Student — 6th Semester  
Built as a portfolio project showcasing LangChain, OpenAI, and Streamlit.
