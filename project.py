import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from pypdf import PdfReader


class MatchResult(BaseModel):
    match_score: int = Field(ge=0, le=100, description="Resume-to-job match from 0 to 100")
    matched_skills: list[str] = Field(
        description="Skills required by the job and evidenced in the resume"
    )
    missing_skills: list[str] = Field(
        description="Skills required by the job but not evidenced in the resume"
    )


def get_resume_text(resume_path):
    resume_file = Path(resume_path)

    if not resume_file.is_file():
        raise ValueError(f"Resume file does not exist: {resume_path}")

    file_type = resume_file.suffix.lower()

    if file_type == ".pdf":
        reader = PdfReader(resume_file)
        resume_text = ""

        for page in reader.pages:
            resume_text += (page.extract_text() or "") + "\n"

        return resume_text.strip()
    elif file_type == ".txt":
        with open(resume_file, "r", encoding="utf-8") as file:
            return file.read().strip()
    else:
        raise ValueError("Resume file must be a .pdf or .txt file")


def get_job_description_text(job_description_input):
    job_file = Path(job_description_input)

    if job_file.is_file():
        if job_file.suffix.lower() != ".txt":
            raise ValueError("Job-description file must be a .txt file")

        with open(job_file, "r", encoding="utf-8") as file:
            return file.read().strip()

    return job_description_input.strip()


def analyze_match(resume_text, job_description_text):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing. Add it to the .env file or environment.")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-helium",
        contents=(
            f"JOB DESCRIPTION:\n{job_description_text}\n\n"
            f"RESUME:\n{resume_text}"
        ),
        config=types.GenerateContentConfig(
            system_instruction=(
                "Compare the resume with the job description. Score the match from 0 to 100. "
                "List only skills explicitly required by the job, and count a skill as matched "
                "only when supported by evidence in the resume. Do not infer experience."
            ),
            response_mime_type="application/json",
            response_schema=MatchResult,
        ),
    )

    if response.parsed is not None:
        return MatchResult.model_validate(response.parsed)
    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return MatchResult.model_validate_json(response.text)


def main():
    load_dotenv()

    resume_path = input("Resume path (.pdf or .txt): ").strip()
    job_description_input = input(
        "Job-description path (.txt) or job-description text: "
    ).strip()
    output_input = input(
        "Output JSON path (press Enter for match_result.json): "
    ).strip()

    if output_input:
        output_path = Path(output_input)
    else:
        output_path = Path("match_result.json")

    try:
        resume_text = get_resume_text(resume_path)
        job_description_text = get_job_description_text(job_description_input)

        if not resume_text:
            raise ValueError("No text could be read from the resume")
        if not job_description_text:
            raise ValueError("Job description cannot be empty")

        result = analyze_match(resume_text, job_description_text)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(result.model_dump_json(indent=2) + "\n", encoding="utf-8")

        print(f"Validated match result saved to {output_path}")
        return 0
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
