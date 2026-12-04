import os
import json
import time
from enum import Enum
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types, errors

# Load environment variables from .env
load_dotenv()

# Initialize the Gemini client
client = genai.Client()


# 1. Define the Enum for primary_domain
class PrimaryDomain(str, Enum):
    BACKEND = "Backend"
    FRONTEND = "Frontend"
    AI_ML = "AI/ML"
    CLOUD_DEVOPS = "Cloud/DevOps"
    OTHER = "Other"


# 2. Define the Pydantic BaseModel schema
class CandidateProfile(BaseModel):
    name: str = Field(description="Full name of the candidate")
    email: str = Field(description="Email address of the candidate")
    skills: list[str] = Field(description="List of technical or professional skills")
    experience_years: float = Field(description="Total years of professional work experience")
    primary_domain: PrimaryDomain = Field(description="Main area of technical expertise")


# 3. Sample resume texts (Clean + Messy formats)
sample_resumes = [
    # Sample 1: Clean structured resume
    """
    Name: Ananya Sharma
    Email: ananya.sharma@example.com
    Summary: Senior Backend Developer with 5.5 years of experience building scalable microservices.
    Technical Skills: Python, Django, FastAPI, PostgreSQL, Redis, Docker.
    """,

    # Sample 2: Messy paragraph / email blurb
    """
    Hey team, forwarding Rohan Verma's profile (rohan.v99@gmail.com). He's been doing 
    machine learning and NLP stuff for around 3 years now—mostly PyTorch, TensorFlow, 
    LangChain, and some AWS deployment. Definitely an AI/ML guy.
    """,

    # Sample 3: Noisy / unstructured bullet dump
    """
    -- CURRICULUM VITAE --
    Vikramaditya Nair | Contact: v.nair_ops@outlook.com | Exp: 7 yrs
    * Kubernetes / Terraform / CI-CD pipelines
    * AWS & GCP infrastructure management
    * Linux administration, Bash, Prometheus, Grafana
    """
]


def parse_resume(resume_text: str) -> str:
    prompt = f"Extract the candidate's profile information from the following resume text:\n\n{resume_text}"
    models_to_try = ["gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-pro"]

    for model_name in models_to_try:
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=CandidateProfile,
                    ),
                )
                return response.text
            except errors.ServerError:
                time.sleep(2)
            except errors.ClientError:
                break

    raise RuntimeError("All models are currently busy. Please try again in a minute.")


if __name__ == "__main__":
    for i, resume in enumerate(sample_resumes, start=1):
        print(f"--- Sample Resume {i} ---")
        raw_json = parse_resume(resume)

        # Parse and pretty-print the validated JSON output
        parsed_data = json.loads(raw_json)
        print(json.dumps(parsed_data, indent=2))
        print()
