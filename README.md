# College Study Assistant

A beginner-friendly grounded study assistant built with Python and Streamlit. It retrieves relevant sections from uploaded PDF/TXT/MD class notes, applies basic safety and topic guardrails, shows sources, and reports token usage.

## Features
- Upload PDF, TXT or Markdown study notes.
- Retrieve relevant note sections for a question.
- Refuse configured unsafe requests and obvious off-topic requests.
- Say when the answer is not present in the notes instead of guessing.
- Display source labels and token usage.
- Optional OpenAI answer generation using `OPENAI_API_KEY`.
- Evaluation set with scored results.

## 1. Install Python
Use Python 3.10 or newer.

## 2. Create and activate a virtual environment

### Windows
```bash
python -m venv .venv
.venv\\Scripts\\activate
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install packages
```bash
pip install -r requirements.txt
```

## 4. Run the app
```bash
streamlit run app.py
```
Open the local URL printed in the terminal. Click **Load built-in sample notes**, or upload your own class notes from the sidebar.

## 5. Optional: enable OpenAI generation
Copy `.env.example` to `.env`, add your own API key, then load environment variables before starting Streamlit.

A simple cross-platform approach is to set the environment variable in your terminal:
```bash
# macOS / Linux
export OPENAI_API_KEY="your_key"

# Windows PowerShell
$env:OPENAI_API_KEY="your_key"
```
Restart Streamlit and turn on **Use OpenAI for answer generation**. API usage may incur charges. Never commit your API key to GitHub.

Without an API key, the app still runs in local retrieval mode. Token counts in local mode are estimates; OpenAI mode uses provider-reported prompt and completion token counts.

## 6. Run evaluation
In a second terminal, from the project folder:
```bash
python evaluate.py
```
The script prints PASS/FAIL results and creates `evaluation_results.json`. The sample evaluation set has eight cases and uses simple keyword checks; it is a starter evaluation, not a complete measure of answer quality.

## 7. Push to a public GitHub repository
1. Create or sign in to GitHub.
2. Select **New repository** and name it `college-study-assistant`.
3. Set visibility to **Public**.
4. Do not add a README if you already have this project README.
5. In a terminal opened in this project folder, run:

```bash
git init
git add .
git commit -m "Build grounded college study assistant capstone"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/college-study-assistant.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Submit the public repository URL on the internship portal.

## Project structure
```text
college_study_assistant/
├── app.py
├── assistant.py
├── evaluate.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── data/
│   ├── sample_notes.txt
│   └── evaluation_set.json
└── tests/
```

## Guardrail scope and limitations
The unsafe/off-topic checks are simple keyword/pattern rules and are not a complete safety system. Extend the patterns and test them before real-world use. The assistant only searches the text extracted from uploaded notes; scanned PDFs may need OCR first. Retrieval uses basic keyword overlap rather than semantic embeddings. Review outputs before relying on them for exams.
