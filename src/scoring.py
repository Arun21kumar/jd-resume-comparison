"""
Scoring Module
Computes weighted final scores and generates reasoning
"""

from typing import Dict, Any
from src.models import FeatureScores, ScoringWeights, ComparisonResult, ExtractedFeatures


class ScoringEngine:
    """
    Computes weighted final scores and generates explanations
    """

    def __init__(self, weights: ScoringWeights = None):
        """
        Initialize scoring engine with custom or default weights

        Args:
            weights: Custom scoring weights, or None for defaults
        """
        self.weights = weights or ScoringWeights()

    def compute_weighted_score(self, feature_scores: FeatureScores) -> float:
        """
        Compute weighted final score from feature scores

        Args:
            feature_scores: Individual feature similarity scores

        Returns:
            Weighted score between 0 and 100
        """
        scores_dict = feature_scores.model_dump()
        weights_dict = self.weights.model_dump()

        weighted_sum = sum(
            scores_dict[key] * weights_dict[key]
            for key in scores_dict.keys()
        )

        # Convert to 0-100 scale
        return weighted_sum * 100

    def generate_reasoning(
        self,
        feature_scores: FeatureScores,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures,
        final_score: float
    ) -> str:
        """
        Generate detailed reasoning for the match score

        Args:
            feature_scores: Individual feature scores
            jd_features: JD features
            resume_features: Resume features
            final_score: Weighted final score

        Returns:
            Detailed reasoning text
        """
        reasoning_parts = []

        # Overall assessment
        overall_quality = self._get_overall_quality(final_score)
        reasoning_parts.append(f"Overall Match Quality: {overall_quality} ({final_score:.1f}/100)")
        reasoning_parts.append("")

        # Detailed breakdown
        reasoning_parts.append("Detailed Analysis:")
        reasoning_parts.append("")

        # Skills analysis (highest weight)
        skill_percentage = feature_scores.skill_score * 100
        reasoning_parts.append(f"1. Skills Match ({skill_percentage:.1f}%): {self._get_match_quality(feature_scores.skill_score)}")
        if resume_features.skills and jd_features.skills:
            reasoning_parts.append(f"   - JD requires {len(jd_features.skills)} skills")
            reasoning_parts.append(f"   - Resume demonstrates {len(resume_features.skills)} skills")
            if feature_scores.skill_score >= 0.8:
                reasoning_parts.append(f"   - Strong semantic alignment between required and demonstrated skills")
            elif feature_scores.skill_score >= 0.6:
                reasoning_parts.append(f"   - Moderate skill alignment with some gaps")
            else:
                reasoning_parts.append(f"   - Significant skill gaps identified")
        reasoning_parts.append("")

        # Experience analysis
        exp_percentage = feature_scores.experience_score * 100
        reasoning_parts.append(f"2. Experience Match ({exp_percentage:.1f}%): {self._get_match_quality(feature_scores.experience_score)}")
        reasoning_parts.append(f"   - Required: {jd_features.experience_years}")
        reasoning_parts.append(f"   - Candidate has: {resume_features.experience_years}")
        reasoning_parts.append("")

        # Tools analysis
        tools_percentage = feature_scores.tools_score * 100
        reasoning_parts.append(f"3. Tools & Technologies ({tools_percentage:.1f}%): {self._get_match_quality(feature_scores.tools_score)}")
        if resume_features.tools and jd_features.tools:
            reasoning_parts.append(f"   - JD mentions {len(jd_features.tools)} tools")
            reasoning_parts.append(f"   - Resume shows {len(resume_features.tools)} tools")
        reasoning_parts.append("")

        # Responsibilities analysis
        resp_percentage = feature_scores.responsibility_score * 100
        reasoning_parts.append(f"4. Responsibilities Alignment ({resp_percentage:.1f}%): {self._get_match_quality(feature_scores.responsibility_score)}")
        reasoning_parts.append("")

        # Summary alignment
        summary_percentage = feature_scores.summary_score * 100
        reasoning_parts.append(f"5. Profile Summary Match ({summary_percentage:.1f}%): {self._get_match_quality(feature_scores.summary_score)}")
        reasoning_parts.append("")

        # Domain and role
        domain_percentage = feature_scores.domain_score * 100
        role_percentage = feature_scores.role_match_score * 100
        reasoning_parts.append(f"6. Domain Match ({domain_percentage:.1f}%): {jd_features.domain} vs {resume_features.domain}")
        reasoning_parts.append(f"7. Role Type Match ({role_percentage:.1f}%): {jd_features.role_type} vs {resume_features.role_type}")
        reasoning_parts.append("")

        # Certifications
        cert_percentage = feature_scores.certification_score * 100
        reasoning_parts.append(f"8. Certifications ({cert_percentage:.1f}%): {self._get_match_quality(feature_scores.certification_score)}")
        if jd_features.certifications:
            reasoning_parts.append(f"   - JD requires {len(jd_features.certifications)} certifications")
            reasoning_parts.append(f"   - Resume has {len(resume_features.certifications)} certifications")
        reasoning_parts.append("")

        # Recommendation
        reasoning_parts.append("Recommendation:")
        if final_score >= 80:
            reasoning_parts.append("✅ Strong candidate - Highly recommended for interview")
        elif final_score >= 65:
            reasoning_parts.append("✓ Good candidate - Recommended for interview")
        elif final_score >= 50:
            reasoning_parts.append("⚠ Moderate match - Consider for interview with reservations")
        else:
            reasoning_parts.append("✗ Weak match - Not recommended at this time")

        return "\n".join(reasoning_parts)

    def create_comparison_result(
        self,
        feature_scores: FeatureScores,
        jd_features: ExtractedFeatures,
        resume_features: ExtractedFeatures,
        comparison_table: Dict[str, Dict[str, Any]]
    ) -> ComparisonResult:
        """
        Create a complete comparison result

        Args:
            feature_scores: Feature-level scores
            jd_features: JD features
            resume_features: Resume features
            comparison_table: Detailed comparison table

        Returns:
            ComparisonResult object
        """
        final_score = self.compute_weighted_score(feature_scores)
        reasoning = self.generate_reasoning(feature_scores, jd_features, resume_features, final_score)

        return ComparisonResult(
            feature_scores=feature_scores,
            weighted_final_score=final_score,
            reasoning=reasoning,
            feature_comparison_table=comparison_table,
            jd_features=jd_features,
            resume_features=resume_features
        )

    def _get_match_quality(self, score: float) -> str:
        """Convert numeric score to quality label"""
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

    def _get_overall_quality(self, score: float) -> str:
        """Get overall match quality from final score"""
        if score >= 85:
            return "Excellent Match"
        elif score >= 70:
            return "Good Match"
        elif score >= 55:
            return "Fair Match"
        elif score >= 40:
            return "Poor Match"
        else:
            return "Very Poor Match"

