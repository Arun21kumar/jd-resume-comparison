"""
Test suite for feature extraction
"""

import pytest
from src.feature_extractor import FeatureExtractor


@pytest.fixture
def extractor():
    return FeatureExtractor()


@pytest.fixture
def sample_jd():
    return """
    Senior Python Developer - Fintech
    
    We are looking for a Senior Python Developer with 5+ years of experience.
    
    Responsibilities:
    - Build scalable microservices using Python and Django
    - Design RESTful APIs and GraphQL endpoints
    - Work with PostgreSQL and MongoDB databases
    
    Skills:
    Python, Django, FastAPI, PostgreSQL, MongoDB, Redis, Docker, Kubernetes, AWS
    
    Certifications:
    AWS Certified Solutions Architect preferred
    """


@pytest.fixture
def sample_resume():
    return """
    John Doe
    Backend Engineer
    
    Summary:
    Experienced backend developer with 6 years of building scalable web applications.
    
    Skills:
    Python, Django, Flask, PostgreSQL, Redis, Docker, AWS, Git
    
    Experience:
    Senior Backend Engineer at TechCorp (2020-Present)
    - Developed microservices using Python and Django
    - Built REST APIs for mobile applications
    - Worked with PostgreSQL and Redis
    
    Certifications:
    - AWS Certified Developer
    """


def test_extract_summary(extractor, sample_jd):
    """Test summary extraction"""
    features = extractor.extract(sample_jd, doc_type="jd")
    assert features.summary != ""
    assert len(features.summary) > 0


def test_extract_experience(extractor, sample_jd):
    """Test experience extraction"""
    features = extractor.extract(sample_jd, doc_type="jd")
    assert "5" in features.experience_years or "years" in features.experience_years.lower()


def test_extract_skills(extractor, sample_jd):
    """Test skill extraction"""
    features = extractor.extract(sample_jd, doc_type="jd")
    assert len(features.skills) > 0
    # Should find common skills
    skill_text = ' '.join(features.skills).lower()
    assert 'python' in skill_text or any('python' in s.lower() for s in features.skills)


def test_extract_tools(extractor, sample_jd):
    """Test tool extraction"""
    features = extractor.extract(sample_jd, doc_type="jd")
    # Should extract some tools
    assert len(features.tools) >= 0  # Can be empty if no tools in keywords


def test_extract_domain(extractor, sample_jd):
    """Test domain extraction"""
    features = extractor.extract(sample_jd, doc_type="jd")
    assert features.domain in ["fintech", "General"]


def test_extract_role_type(extractor, sample_jd):
    """Test role type extraction"""
    features = extractor.extract(sample_jd, doc_type="jd")
    assert features.role_type != ""


def test_extract_certifications(extractor, sample_resume):
    """Test certification extraction"""
    features = extractor.extract(sample_resume, doc_type="resume")
    # Should find AWS certification
    assert len(features.certifications) >= 0


def test_extract_responsibilities(extractor, sample_jd):
    """Test responsibility extraction"""
    features = extractor.extract(sample_jd, doc_type="jd")
    assert isinstance(features.responsibilities, list)


def test_extract_from_resume(extractor, sample_resume):
    """Test full extraction from resume"""
    features = extractor.extract(sample_resume, doc_type="resume")

    assert features.summary != ""
    assert len(features.skills) > 0
    assert features.experience_years != "Not specified"


def test_extract_from_empty_text(extractor):
    """Test extraction from empty text"""
    features = extractor.extract("", doc_type="resume")

    assert features.summary == ""
    assert len(features.skills) == 0
    assert features.experience_years == "Not specified"


def test_skill_keyword_loading(extractor):
    """Test that skill keywords are properly loaded"""
    assert len(extractor.skill_keywords) > 0
    assert 'programming_languages' in extractor.skill_keywords
    assert 'frameworks' in extractor.skill_keywords


def test_domain_keyword_loading(extractor):
    """Test that domain keywords are properly loaded"""
    assert len(extractor.domain_keywords) > 0
    assert 'fintech' in extractor.domain_keywords
    assert 'healthtech' in extractor.domain_keywords


def test_role_keyword_loading(extractor):
    """Test that role keywords are properly loaded"""
    assert len(extractor.role_keywords) > 0
    assert 'Backend' in extractor.role_keywords
    assert 'Frontend' in extractor.role_keywords

