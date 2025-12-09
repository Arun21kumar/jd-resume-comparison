"""
FastAPI REST API for JD-Resume Comparison
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
import tempfile
from pathlib import Path

from src.pipeline import JDResumeComparisonPipeline
from src.models import ComparisonResult


app = FastAPI(
    title="JD-Resume Semantic Comparison API",
    description="Production-grade API for comparing Job Descriptions with Resumes using semantic embeddings",
    version="1.0.0"
)

# Initialize pipeline (singleton)
pipeline = JDResumeComparisonPipeline()


class ComparisonRequest(BaseModel):
    """Request model for text-based comparison"""
    jd_text: str
    resume_text: str
    model_name: Optional[str] = "sentence-transformers/all-mpnet-base-v2"


class ComparisonResponse(BaseModel):
    """Simplified response model"""
    final_score: float
    recommendation: str
    feature_scores: dict
    top_strengths: list
    areas_for_improvement: list


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "JD-Resume Comparison API",
        "version": "1.0.0"
    }


@app.post("/compare", response_model=ComparisonResult)
async def compare_jd_resume(request: ComparisonRequest):
    """
    Compare Job Description with Resume

    Args:
        request: ComparisonRequest with JD and Resume texts

    Returns:
        Complete ComparisonResult with detailed analysis
    """
    try:
        # Create new pipeline if different model requested
        if request.model_name != pipeline.embedding_service.model_name:
            custom_pipeline = JDResumeComparisonPipeline(model_name=request.model_name)
            result = custom_pipeline.compute_resume_jd_score(
                request.jd_text,
                request.resume_text
            )
        else:
            result = pipeline.compute_resume_jd_score(
                request.jd_text,
                request.resume_text
            )

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/compare/summary", response_model=ComparisonResponse)
async def compare_jd_resume_summary(request: ComparisonRequest):
    """
    Compare JD with Resume and return simplified summary

    Args:
        request: ComparisonRequest with JD and Resume texts

    Returns:
        Simplified ComparisonResponse
    """
    try:
        result = pipeline.compute_resume_jd_score(
            request.jd_text,
            request.resume_text
        )

        summary = pipeline.get_summary_dict(result)

        return ComparisonResponse(**summary)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/compare/files")
async def compare_files(
    jd_file: UploadFile = File(...),
    resume_file: UploadFile = File(...)
):
    """
    Compare JD and Resume from uploaded files

    Args:
        jd_file: Job Description text file
        resume_file: Resume text file

    Returns:
        Complete comparison result
    """
    try:
        # Read JD file
        jd_content = await jd_file.read()
        jd_text = jd_content.decode('utf-8')

        # Read Resume file
        resume_content = await resume_file.read()
        resume_text = resume_content.decode('utf-8')

        # Run comparison
        result = pipeline.compute_resume_jd_score(jd_text, resume_text)

        return JSONResponse(content=result.model_dump())

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/models")
async def list_models():
    """
    List available embedding models

    Returns:
        List of supported models
    """
    return {
        "models": [
            {
                "name": "sentence-transformers/all-mpnet-base-v2",
                "description": "High quality general-purpose model (recommended)",
                "size": "420MB"
            },
            {
                "name": "sentence-transformers/all-MiniLM-L6-v2",
                "description": "Faster, smaller model with good quality",
                "size": "80MB"
            },
            {
                "name": "BAAI/bge-large-en",
                "description": "State-of-the-art English model",
                "size": "1.2GB"
            },
            {
                "name": "BAAI/bge-base-en-v1.5",
                "description": "Balanced performance and speed",
                "size": "420MB"
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

