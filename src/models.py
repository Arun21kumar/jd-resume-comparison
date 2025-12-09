"""
Pydantic models for structured data validation
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ExtractedFeatures(BaseModel):
    """Structured features extracted from JD or Resume"""
    summary: str = Field(default="", description="Job/Profile summary")
    experience_years: str = Field(default="", description="Years of experience")
    skills: List[str] = Field(default_factory=list, description="Primary and secondary skills")
    tools: List[str] = Field(default_factory=list, description="Tools and technologies")
    responsibilities: List[str] = Field(default_factory=list, description="Job responsibilities")
    certifications: List[str] = Field(default_factory=list, description="Certifications")
    domain: str = Field(default="", description="Domain/Industry")
    role_type: str = Field(default="", description="Role type (Backend, Frontend, etc.)")


class FeatureScores(BaseModel):
    """Individual feature similarity scores"""
    summary_score: float = Field(ge=0.0, le=1.0)
    skill_score: float = Field(ge=0.0, le=1.0)
    tools_score: float = Field(ge=0.0, le=1.0)
    experience_score: float = Field(ge=0.0, le=1.0)
    certification_score: float = Field(ge=0.0, le=1.0)
    responsibility_score: float = Field(ge=0.0, le=1.0)
    domain_score: float = Field(ge=0.0, le=1.0)
    role_match_score: float = Field(ge=0.0, le=1.0)


class ScoringWeights(BaseModel):
    """Weights for different features"""
    summary_score: float = 0.10
    skill_score: float = 0.35
    tools_score: float = 0.15
    experience_score: float = 0.15
    certification_score: float = 0.05
    responsibility_score: float = 0.10
    domain_score: float = 0.05
    role_match_score: float = 0.05


class ComparisonResult(BaseModel):
    """Final comparison result"""
    feature_scores: FeatureScores
    weighted_final_score: float = Field(ge=0.0, le=100.0)
    reasoning: str
    feature_comparison_table: Dict[str, Dict[str, Any]]
    jd_features: ExtractedFeatures
    resume_features: ExtractedFeatures

