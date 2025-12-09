"""
Test suite for pipeline integration
"""

import pytest
import json
from pathlib import Path
from src.pipeline import JDResumeComparisonPipeline
from src.models import ComparisonResult


@pytest.fixture
def pipeline():
    # Use smaller model for faster testing
    return JDResumeComparisonPipeline(model_name='sentence-transformers/all-MiniLM-L6-v2')


@pytest.fixture
def sample_jd_text():
    return """
    Senior Backend Engineer - Fintech
    
    We need a backend engineer with 5+ years of experience in Python.
    
    Skills Required:
    Python, Django, FastAPI, PostgreSQL, Redis, Docker, AWS
    
    Responsibilities:
    - Build microservices and REST APIs
    - Work with databases and caching
    - Deploy on cloud infrastructure
    """


@pytest.fixture
def sample_resume_text():
    return """
    John Smith
    Backend Software Engineer
    
    Summary:
    Experienced backend developer with 6 years in Python development.
    
    Skills:
    Python, Django, Flask, PostgreSQL, Redis, Docker, AWS, Git
    
    Experience:
    - Built scalable microservices using Python and Django
    - Developed REST APIs for web and mobile applications
    - Worked with PostgreSQL and Redis databases
    - Deployed applications on AWS using Docker
    """


def test_pipeline_initialization(pipeline):
    """Test pipeline initializes correctly"""
    assert pipeline.feature_extractor is not None
    assert pipeline.embedding_service is not None
    assert pipeline.similarity_engine is not None
    assert pipeline.scoring_engine is not None


def test_compute_resume_jd_score(pipeline, sample_jd_text, sample_resume_text):
    """Test end-to-end comparison"""
    result = pipeline.compute_resume_jd_score(sample_jd_text, sample_resume_text)

    assert isinstance(result, ComparisonResult)
    assert 0 <= result.weighted_final_score <= 100
    assert result.reasoning != ""
    assert result.feature_comparison_table is not None


def test_feature_scores_range(pipeline, sample_jd_text, sample_resume_text):
    """Test that all feature scores are in valid range"""
    result = pipeline.compute_resume_jd_score(sample_jd_text, sample_resume_text)

    scores = result.feature_scores.model_dump()
    for score_name, score_value in scores.items():
        assert 0.0 <= score_value <= 1.0, f"{score_name} out of range: {score_value}"


def test_comparison_table_structure(pipeline, sample_jd_text, sample_resume_text):
    """Test comparison table has correct structure"""
    result = pipeline.compute_resume_jd_score(sample_jd_text, sample_resume_text)

    expected_features = [
        'summary', 'skills', 'tools', 'experience',
        'certifications', 'responsibilities', 'domain', 'role_type'
    ]

    for feature in expected_features:
        assert feature in result.feature_comparison_table
        assert 'score' in result.feature_comparison_table[feature]
        assert 'match_quality' in result.feature_comparison_table[feature]


def test_export_result_to_json(pipeline, sample_jd_text, sample_resume_text, tmp_path):
    """Test exporting results to JSON"""
    result = pipeline.compute_resume_jd_score(sample_jd_text, sample_resume_text)

    output_file = tmp_path / "result.json"
    pipeline.export_result_to_json(result, str(output_file))

    assert output_file.exists()

    # Verify JSON is valid
    with open(output_file, 'r') as f:
        data = json.load(f)
        assert 'weighted_final_score' in data
        assert 'feature_scores' in data


def test_get_summary_dict(pipeline, sample_jd_text, sample_resume_text):
    """Test summary dictionary generation"""
    result = pipeline.compute_resume_jd_score(sample_jd_text, sample_resume_text)
    summary = pipeline.get_summary_dict(result)

    assert 'final_score' in summary
    assert 'feature_scores' in summary
    assert 'recommendation' in summary
    assert 'top_strengths' in summary
    assert 'areas_for_improvement' in summary


def test_good_match_score(pipeline):
    """Test that good match produces high score"""
    jd = """
    Python Backend Developer
    Required: Python, Django, PostgreSQL, 3+ years experience
    """

    resume = """
    Backend Developer with 4 years of experience
    Skills: Python, Django, PostgreSQL, Redis, Docker
    Built REST APIs and microservices using Django
    """

    result = pipeline.compute_resume_jd_score(jd, resume)

    # Should get a decent score for good match
    assert result.weighted_final_score > 50


def test_poor_match_score(pipeline):
    """Test that poor match produces low score"""
    jd = """
    Senior Python Backend Developer
    Required: Python, Django, PostgreSQL, 5+ years experience
    """

    resume = """
    Frontend Developer
    Skills: React, JavaScript, HTML, CSS
    2 years of experience in frontend development
    """

    result = pipeline.compute_resume_jd_score(jd, resume)

    # Should get a lower score for poor match
    assert result.weighted_final_score < 70


def test_verbose_mode(pipeline, sample_jd_text, sample_resume_text, capsys):
    """Test verbose mode prints progress"""
    result = pipeline.compute_resume_jd_score(
        sample_jd_text,
        sample_resume_text,
        verbose=True
    )

    captured = capsys.readouterr()
    assert "Step 1/4" in captured.out or "complete" in captured.out.lower()


def test_reasoning_generation(pipeline, sample_jd_text, sample_resume_text):
    """Test that reasoning is generated"""
    result = pipeline.compute_resume_jd_score(sample_jd_text, sample_resume_text)

    assert len(result.reasoning) > 100
    assert "Match" in result.reasoning or "Score" in result.reasoning


def test_empty_inputs(pipeline):
    """Test handling of empty inputs"""
    result = pipeline.compute_resume_jd_score("", "")

    # Should handle gracefully
    assert isinstance(result, ComparisonResult)
    assert result.weighted_final_score >= 0


def test_minimal_inputs(pipeline):
    """Test with minimal valid inputs"""
    jd = "Python developer needed"
    resume = "I am a Python developer"

    result = pipeline.compute_resume_jd_score(jd, resume)

    assert isinstance(result, ComparisonResult)
    assert 0 <= result.weighted_final_score <= 100

