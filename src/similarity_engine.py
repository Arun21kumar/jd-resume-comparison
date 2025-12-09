"""
Similarity Engine Module
Computes feature-by-feature semantic similarity
"""

from typing import Dict, Any
import numpy as np
from src.models import ExtractedFeatures, FeatureScores
from src.embedding_service import EmbeddingService


class SimilarityEngine:
    """
    Computes semantic similarity between JD and Resume features
    All comparisons are based on semantic embeddings, not keyword matching
    """

    def __init__(self, embedding_service: EmbeddingService):
        """
        Initialize the similarity engine

        Args:
            embedding_service: Embedding service instance
        """
        self.embedding_service = embedding_service

    def compute_feature_scores(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> FeatureScores:
        """
        Compute similarity scores for all features

        Args:
            jd_features: Extracted features from JD
            resume_features: Extracted features from Resume

        Returns:
            FeatureScores object with all similarity scores
        """
        return FeatureScores(
            summary_score=self._compute_summary_score(jd_features, resume_features),
            skill_score=self._compute_skill_score(jd_features, resume_features),
            tools_score=self._compute_tools_score(jd_features, resume_features),
            experience_score=self._compute_experience_score(jd_features, resume_features),
            certification_score=self._compute_certification_score(jd_features, resume_features),
            responsibility_score=self._compute_responsibility_score(jd_features, resume_features),
            domain_score=self._compute_domain_score(jd_features, resume_features),
            role_match_score=self._compute_role_match_score(jd_features, resume_features)
        )

    def _compute_summary_score(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> float:
        """
        Compute semantic similarity between job and profile summaries
        """
        if not jd_features.summary or not resume_features.summary:
            return 0.0

        return self.embedding_service.compute_text_similarity(
            jd_features.summary,
            resume_features.summary
        )

    def _compute_skill_score(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> float:
        """
        Compute semantic similarity between skills
        Uses advanced matching to handle synonyms and related skills
        """
        if not jd_features.skills or not resume_features.skills:
            return 0.0

        # Use list similarity with bipartite matching
        score = self.embedding_service.compute_list_similarity(
            jd_features.skills,
            resume_features.skills
        )

        # Boost score if there are many skills in resume
        coverage_bonus = min(len(resume_features.skills) / max(len(jd_features.skills), 1), 1.0) * 0.1

        return min(score + coverage_bonus, 1.0)

    def _compute_tools_score(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> float:
        """
        Compute semantic similarity between tools and technologies
        """
        if not jd_features.tools or not resume_features.tools:
            # If JD doesn't specify tools, give neutral score
            if not jd_features.tools:
                return 0.7
            return 0.0

        return self.embedding_service.compute_list_similarity(
            jd_features.tools,
            resume_features.tools
        )

    def _compute_experience_score(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> float:
        """
        Compute experience match score
        Uses semantic understanding of experience descriptions
        """
        if not jd_features.experience_years or not resume_features.experience_years:
            return 0.5  # Neutral score if not specified

        # Extract numeric values
        jd_exp = self._extract_years(jd_features.experience_years)
        resume_exp = self._extract_years(resume_features.experience_years)

        if jd_exp is None or resume_exp is None:
            # Use semantic comparison
            return self.embedding_service.compute_text_similarity(
                jd_features.experience_years,
                resume_features.experience_years
            )

        # Compute score based on experience gap
        if resume_exp >= jd_exp:
            # Resume meets or exceeds requirement
            excess = resume_exp - jd_exp
            if excess <= 2:
                return 1.0
            elif excess <= 5:
                return 0.95
            else:
                # Too much experience might be overqualified
                return max(0.85, 1.0 - (excess - 5) * 0.02)
        else:
            # Resume has less experience
            gap = jd_exp - resume_exp
            if gap <= 1:
                return 0.9
            elif gap <= 2:
                return 0.75
            else:
                return max(0.3, 0.75 - (gap - 2) * 0.1)

    def _compute_certification_score(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> float:
        """
        Compute certification match score
        """
        if not jd_features.certifications or not resume_features.certifications:
            # If JD doesn't require certifications, give neutral score
            if not jd_features.certifications:
                return 0.8
            return 0.0

        return self.embedding_service.compute_list_similarity(
            jd_features.certifications,
            resume_features.certifications
        )

    def _compute_responsibility_score(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> float:
        """
        Compute responsibility/achievement match score
        """
        if not jd_features.responsibilities or not resume_features.responsibilities:
            if not jd_features.responsibilities:
                return 0.7
            return 0.0

        return self.embedding_service.compute_list_similarity(
            jd_features.responsibilities,
            resume_features.responsibilities
        )

    def _compute_domain_score(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> float:
        """
        Compute domain/industry match score
        """
        if not jd_features.domain or not resume_features.domain:
            return 0.5

        # If both are "General", give neutral score
        if jd_features.domain == "General" and resume_features.domain == "General":
            return 0.7

        return self.embedding_service.compute_text_similarity(
            jd_features.domain,
            resume_features.domain
        )

    def _compute_role_match_score(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures
    ) -> float:
        """
        Compute role type match score
        """
        if not jd_features.role_type or not resume_features.role_type:
            return 0.5

        # If both are "General", give neutral score
        if jd_features.role_type == "General" and resume_features.role_type == "General":
            return 0.7

        # Exact match
        if jd_features.role_type.lower() == resume_features.role_type.lower():
            return 1.0

        # Semantic similarity
        return self.embedding_service.compute_text_similarity(
            jd_features.role_type,
            resume_features.role_type
        )

    def _extract_years(self, exp_text: str) -> float:
        """
        Extract numeric years from experience text
        """
        import re

        # Try to extract number
        match = re.search(r'(\d+)', exp_text)
        if match:
            return float(match.group(1))

        return None

    def generate_comparison_table(
        self,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures,
        feature_scores: FeatureScores
    ) -> Dict[str, Dict[str, Any]]:
        """
        Generate detailed feature comparison table

        Returns:
            Dictionary with feature comparisons
        """
        return {
            "summary": {
                "jd": jd_features.summary[:100] + "..." if len(jd_features.summary) > 100 else jd_features.summary,
                "resume": resume_features.summary[:100] + "..." if len(resume_features.summary) > 100 else resume_features.summary,
                "score": round(feature_scores.summary_score * 100, 2),
                "match_quality": self._get_match_quality(feature_scores.summary_score)
            },
            "skills": {
                "jd": jd_features.skills[:10],
                "resume": resume_features.skills[:10],
                "jd_count": len(jd_features.skills),
                "resume_count": len(resume_features.skills),
                "score": round(feature_scores.skill_score * 100, 2),
                "match_quality": self._get_match_quality(feature_scores.skill_score)
            },
            "tools": {
                "jd": jd_features.tools[:10],
                "resume": resume_features.tools[:10],
                "jd_count": len(jd_features.tools),
                "resume_count": len(resume_features.tools),
                "score": round(feature_scores.tools_score * 100, 2),
                "match_quality": self._get_match_quality(feature_scores.tools_score)
            },
            "experience": {
                "jd": jd_features.experience_years,
                "resume": resume_features.experience_years,
                "score": round(feature_scores.experience_score * 100, 2),
                "match_quality": self._get_match_quality(feature_scores.experience_score)
            },
            "certifications": {
                "jd": jd_features.certifications[:5],
                "resume": resume_features.certifications[:5],
                "jd_count": len(jd_features.certifications),
                "resume_count": len(resume_features.certifications),
                "score": round(feature_scores.certification_score * 100, 2),
                "match_quality": self._get_match_quality(feature_scores.certification_score)
            },
            "responsibilities": {
                "jd_count": len(jd_features.responsibilities),
                "resume_count": len(resume_features.responsibilities),
                "score": round(feature_scores.responsibility_score * 100, 2),
                "match_quality": self._get_match_quality(feature_scores.responsibility_score)
            },
            "domain": {
                "jd": jd_features.domain,
                "resume": resume_features.domain,
                "score": round(feature_scores.domain_score * 100, 2),
                "match_quality": self._get_match_quality(feature_scores.domain_score)
            },
            "role_type": {
                "jd": jd_features.role_type,
                "resume": resume_features.role_type,
                "score": round(feature_scores.role_match_score * 100, 2),
                "match_quality": self._get_match_quality(feature_scores.role_match_score)
            }
        }

    def _get_match_quality(self, score: float) -> str:
        """
        Convert numeric score to qualitative assessment
        """
        if score >= 0.9:
            return "Excellent"
        elif score >= 0.75:
            return "Good"
        elif score >= 0.6:
            return "Fair"
        elif score >= 0.4:
            return "Poor"
        else:
            return "Very Poor"

