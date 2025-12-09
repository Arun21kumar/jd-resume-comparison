"""
Pipeline Module
End-to-end orchestration of the JD-Resume comparison system
"""

import json
from pathlib import Path
from typing import Optional, Dict, Any
from src.models import ComparisonResult, ScoringWeights
from src.feature_extractor import FeatureExtractor
from src.embedding_service import EmbeddingService
from src.similarity_engine import SimilarityEngine
from src.scoring import ScoringEngine
from src.document_parser import DocumentParser


class JDResumeComparisonPipeline:
    """
    Main pipeline for comparing Job Descriptions with Resumes
    """

    def __init__(
        self,
        model_name: str = 'sentence-transformers/all-mpnet-base-v2',
        weights: Optional[ScoringWeights] = None
    ):
        """
        Initialize the comparison pipeline

        Args:
            model_name: Name of the embedding model to use
            weights: Custom scoring weights, or None for defaults
        """
        self.feature_extractor = FeatureExtractor()
        self.embedding_service = EmbeddingService(model_name=model_name)
        self.similarity_engine = SimilarityEngine(self.embedding_service)
        self.scoring_engine = ScoringEngine(weights=weights)

    def compute_resume_jd_score(
        self,
        jd_text: str,
        resume_text: str,
        verbose: bool = False
    ) -> ComparisonResult:
        """
        Compute semantic similarity between JD and Resume

        Args:
            jd_text: Job description text
            resume_text: Resume/CV text
            verbose: Whether to print progress information

        Returns:
            ComparisonResult with detailed analysis
        """
        if verbose:
            print("Step 1/4: Extracting features from Job Description...")
        jd_features = self.feature_extractor.extract(jd_text, doc_type="jd")

        if verbose:
            print("Step 2/4: Extracting features from Resume...")
        resume_features = self.feature_extractor.extract(resume_text, doc_type="resume")

        if verbose:
            print("Step 3/4: Computing semantic similarities...")
        feature_scores = self.similarity_engine.compute_feature_scores(
            jd_features,
            resume_features
        )

        if verbose:
            print("Step 4/4: Generating comparison table and final score...")
        comparison_table = self.similarity_engine.generate_comparison_table(
            jd_features,
            resume_features,
            feature_scores
        )

        result = self.scoring_engine.create_comparison_result(
            feature_scores,
            jd_features,
            resume_features,
            comparison_table
        )

        if verbose:
            print(f"\n✅ Analysis complete! Final Score: {result.weighted_final_score:.1f}/100")

        return result

    def compare_from_files(
        self,
        jd_file_path: str,
        resume_file_path: str,
        verbose: bool = False
    ) -> ComparisonResult:
        """
        Compare JD and Resume from file paths
        Supports .txt, .docx, and .pdf files

        Args:
            jd_file_path: Path to JD file
            resume_file_path: Path to resume file
            verbose: Whether to print progress

        Returns:
            ComparisonResult
        """
        # Auto-detect and parse files based on extension
        from pathlib import Path

        jd_ext = Path(jd_file_path).suffix.lower()
        resume_ext = Path(resume_file_path).suffix.lower()

        if verbose:
            print(f"Reading JD from: {jd_file_path} (format: {jd_ext})")

        # Parse JD file
        if jd_ext in ['.docx', '.pdf']:
            jd_text = DocumentParser.parse_file(jd_file_path)
        else:
            with open(jd_file_path, 'r', encoding='utf-8') as f:
                jd_text = f.read()

        if verbose:
            print(f"Reading Resume from: {resume_file_path} (format: {resume_ext})")

        # Parse Resume file
        if resume_ext in ['.docx', '.pdf']:
            resume_text = DocumentParser.parse_file(resume_file_path)
        else:
            with open(resume_file_path, 'r', encoding='utf-8') as f:
                resume_text = f.read()

        return self.compute_resume_jd_score(jd_text, resume_text, verbose=verbose)

    def export_result_to_json(
        self,
        result: ComparisonResult,
        output_path: str
    ) -> None:
        """
        Export comparison result to JSON file

        Args:
            result: ComparisonResult to export
            output_path: Path to save JSON file
        """
        result_dict = result.model_dump()

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result_dict, f, indent=2, ensure_ascii=False)

    def print_summary(self, result: ComparisonResult) -> None:
        """
        Print a formatted summary of the comparison

        Args:
            result: ComparisonResult to summarize
        """
        print("\n" + "="*80)
        print("JD-RESUME COMPARISON SUMMARY")
        print("="*80)
        print(f"\n🎯 Final Score: {result.weighted_final_score:.1f}/100\n")

        print("Feature Scores:")
        print("-" * 80)
        scores = result.feature_scores.model_dump()
        for feature, score in scores.items():
            feature_name = feature.replace('_', ' ').title()
            bar_length = int(score * 40)
            bar = "█" * bar_length + "░" * (40 - bar_length)
            print(f"{feature_name:25} {bar} {score*100:5.1f}%")

        print("\n" + "="*80)
        print("REASONING:")
        print("="*80)
        print(result.reasoning)
        print("\n" + "="*80)

    def get_summary_dict(self, result: ComparisonResult) -> Dict[str, Any]:
        """
        Get a simplified summary dictionary

        Args:
            result: ComparisonResult

        Returns:
            Dictionary with key metrics
        """
        return {
            "final_score": round(result.weighted_final_score, 2),
            "feature_scores": {
                k: round(v * 100, 2)
                for k, v in result.feature_scores.model_dump().items()
            },
            "recommendation": self._get_recommendation(result.weighted_final_score),
            "top_strengths": self._get_top_strengths(result.feature_scores),
            "areas_for_improvement": self._get_areas_for_improvement(result.feature_scores)
        }

    def _get_recommendation(self, score: float) -> str:
        """Get hiring recommendation"""
        if score >= 80:
            return "Strong candidate - Highly recommended for interview"
        elif score >= 65:
            return "Good candidate - Recommended for interview"
        elif score >= 50:
            return "Moderate match - Consider with reservations"
        else:
            return "Weak match - Not recommended"

    def _get_top_strengths(self, feature_scores) -> list:
        """Identify top 3 strengths"""
        scores_dict = feature_scores.model_dump()
        sorted_scores = sorted(scores_dict.items(), key=lambda x: x[1], reverse=True)

        strengths = []
        for feature, score in sorted_scores[:3]:
            if score >= 0.7:
                feature_name = feature.replace('_score', '').replace('_', ' ').title()
                strengths.append(f"{feature_name} ({score*100:.0f}%)")

        return strengths

    def _get_areas_for_improvement(self, feature_scores) -> list:
        """Identify areas needing improvement"""
        scores_dict = feature_scores.model_dump()
        sorted_scores = sorted(scores_dict.items(), key=lambda x: x[1])

        improvements = []
        for feature, score in sorted_scores:
            if score < 0.6:
                feature_name = feature.replace('_score', '').replace('_', ' ').title()
                improvements.append(f"{feature_name} ({score*100:.0f}%)")
                if len(improvements) >= 3:
                    break

        return improvements

