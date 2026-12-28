# Automated Resume and Job Description Matcher

A Python command-line tool that compares a resume with a job description using Google Gemini. It returns a match score, skills supported by the resume, and required skills not found in the resume, then saves the result as JSON.

## Features

- Reads resumes in PDF or TXT format.
- Accepts a job description as text or as a TXT file.
- Scores the resume against the job description from 0 to 100.
- Reports matched and missing required skills as JSON.

## Requirements

- Python
- A Google Gemini API key

Install the required packages:

```bash
pip install google-genai python-dotenv pydantic pypdf
```

## Setup

Set your Gemini API key in a `.env` file in the project directory:

```text
GEMINI_API_KEY=your_api_key_here
```

Keep your API key private. Do not commit the `.env` file.

## Usage

Run the program without command-line arguments:

```bash
python project.py
```

When prompted, enter the resume path and either a job-description `.txt` path or the job-description text:

```bash
Resume path (.pdf or .txt): path/to/resume.pdf
Job-description path (.txt) or job-description text: path/to/job_description.txt
Output JSON path (press Enter for match_result.json):
```

Press Enter at the output prompt to use `match_result.json`, or type a different output path. You can also paste the job-description text instead of entering a file path.

The JSON result contains `match_score`, `matched_skills`, and `missing_skills`.
