"""
Compare DOCX files and output extracted features in strict JSON format
"""

import json
from src.document_parser import DocumentParser
from src.pipeline import JDResumeComparisonPipeline
from pathlib import Path


def main():
    # File paths
    jd_file = "sample-data/Sr Network Engineer (US049I_E).docx"
    resume_file = "sample-data/Rajesh Kummara-NetworkL3-SME-11yrs-BLR.docx.docx"

    # Check if files exist
    if not Path(jd_file).exists():
        print(json.dumps({"error": f"JD file not found: {jd_file}"}))
        return

    if not Path(resume_file).exists():
        print(json.dumps({"error": f"Resume file not found: {resume_file}"}))
        return

    # Parse DOCX files silently
    jd_text = DocumentParser.parse_file(jd_file)
    resume_text = DocumentParser.parse_file(resume_file)

    # Initialize pipeline
    pipeline = JDResumeComparisonPipeline(
        model_name='sentence-transformers/all-MiniLM-L6-v2'
    )

    # Run comparison
    result = pipeline.compute_resume_jd_score(jd_text, resume_text, verbose=False)

    # Create clean JSON output with extracted features
    output = {
        "jd_features": {
            "summary": result.jd_features.summary,
            "experience_years": result.jd_features.experience_years,
            "skills": result.jd_features.skills,
            "tools": result.jd_features.tools,
            "responsibilities": result.jd_features.responsibilities,
            "certifications": result.jd_features.certifications,
            "domain": result.jd_features.domain,
            "role_type": result.jd_features.role_type
        },
        "resume_features": {
            "summary": result.resume_features.summary,
            "experience_years": result.resume_features.experience_years,
            "skills": result.resume_features.skills,
            "tools": result.resume_features.tools,
            "responsibilities": result.resume_features.responsibilities,
            "certifications": result.resume_features.certifications,
            "domain": result.resume_features.domain,
            "role_type": result.resume_features.role_type
        },
        "similarity_scores": {
            "summary_score": result.feature_scores.summary_score,
            "skill_score": result.feature_scores.skill_score,
            "tools_score": result.feature_scores.tools_score,
            "experience_score": result.feature_scores.experience_score,
            "certification_score": result.feature_scores.certification_score,
            "responsibility_score": result.feature_scores.responsibility_score,
            "domain_score": result.feature_scores.domain_score,
            "role_match_score": result.feature_scores.role_match_score
        },
        "final_score": result.weighted_final_score
    }

    # Output as strict JSON
    print(json.dumps(output, indent=2, ensure_ascii=False))

    # Save to file
    output_file = "sample-data/extracted_features.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    import sys
    import logging

    # Suppress all logging
    logging.getLogger().setLevel(logging.ERROR)

    try:
        main()
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)

