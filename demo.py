"""
Demo script showing various usage examples
"""

from src.pipeline import JDResumeComparisonPipeline
from src.models import ScoringWeights


def demo_basic_usage():
    """Demonstrate basic usage"""
    print("=" * 80)
    print("DEMO 1: Basic Usage")
    print("=" * 80)

    # Sample texts
    jd_text = """
    Senior Python Developer - E-commerce
    
    We need a Python developer with 4+ years of experience.
    
    Skills: Python, Django, PostgreSQL, Redis, Docker, AWS
    
    Responsibilities:
    - Build REST APIs for e-commerce platform
    - Work with PostgreSQL and Redis
    - Deploy services using Docker and AWS
    """

    resume_text = """
    Jane Doe - Backend Developer
    
    5 years of experience in Python development.
    
    Skills: Python, Django, Flask, PostgreSQL, MongoDB, Redis, Docker, AWS
    
    Experience:
    - Built scalable REST APIs using Django and Flask
    - Worked with PostgreSQL and Redis databases
    - Deployed applications on AWS using Docker containers
    """

    # Initialize pipeline
    pipeline = JDResumeComparisonPipeline()

    # Compute similarity
    result = pipeline.compute_resume_jd_score(jd_text, resume_text, verbose=True)

    # Print summary
    pipeline.print_summary(result)

    print("\n")


def demo_file_comparison():
    """Demonstrate file-based comparison"""
    print("=" * 80)
    print("DEMO 2: File-based Comparison")
    print("=" * 80)

    pipeline = JDResumeComparisonPipeline()

    # Compare from files
    result = pipeline.compare_from_files(
        "examples/sample_jd.txt",
        "examples/sample_resume.txt",
        verbose=True
    )

    # Get simplified summary
    summary = pipeline.get_summary_dict(result)

    print(f"\n📊 Summary:")
    print(f"Final Score: {summary['final_score']}")
    print(f"Recommendation: {summary['recommendation']}")
    print(f"\nTop Strengths:")
    for strength in summary['top_strengths']:
        print(f"  ✓ {strength}")

    if summary['areas_for_improvement']:
        print(f"\nAreas for Improvement:")
        for area in summary['areas_for_improvement']:
            print(f"  ! {area}")

    print("\n")


def demo_custom_weights():
    """Demonstrate custom scoring weights"""
    print("=" * 80)
    print("DEMO 3: Custom Scoring Weights")
    print("=" * 80)

    # Define custom weights emphasizing skills
    custom_weights = ScoringWeights(
        skill_score=0.5,      # 50% - Very high emphasis on skills
        experience_score=0.2,  # 20%
        tools_score=0.15,     # 15%
        summary_score=0.05,   # 5%
        responsibility_score=0.05,  # 5%
        certification_score=0.03,   # 3%
        domain_score=0.01,    # 1%
        role_match_score=0.01 # 1%
    )

    print("Custom weights (emphasizing skills):")
    for key, value in custom_weights.model_dump().items():
        print(f"  {key}: {value*100:.0f}%")

    pipeline = JDResumeComparisonPipeline(weights=custom_weights)

    jd = "Python developer needed. Skills: Python, Django, PostgreSQL"
    resume = "Backend developer. Skills: Python, Django, Flask, PostgreSQL, Redis, Docker"

    result = pipeline.compute_resume_jd_score(jd, resume)

    print(f"\nWith custom weights: {result.weighted_final_score:.1f}/100")

    # Compare with default weights
    pipeline_default = JDResumeComparisonPipeline()
    result_default = pipeline_default.compute_resume_jd_score(jd, resume)

    print(f"With default weights: {result_default.weighted_final_score:.1f}/100")
    print("\n")


def demo_batch_screening():
    """Demonstrate batch candidate screening"""
    print("=" * 80)
    print("DEMO 4: Batch Candidate Screening")
    print("=" * 80)

    jd = """
    Senior Backend Engineer
    Required: Python, Django, 5+ years, AWS, PostgreSQL
    """

    candidates = [
        {
            "name": "Candidate A",
            "resume": "Senior Python Developer with 6 years. Skills: Python, Django, AWS, PostgreSQL, Docker"
        },
        {
            "name": "Candidate B",
            "resume": "Frontend Developer with 3 years. Skills: React, JavaScript, HTML, CSS"
        },
        {
            "name": "Candidate C",
            "resume": "Full-stack Developer with 4 years. Skills: Python, Flask, React, MongoDB"
        },
        {
            "name": "Candidate D",
            "resume": "Backend Engineer with 7 years. Skills: Python, Django, FastAPI, PostgreSQL, Redis, Kubernetes"
        }
    ]

    pipeline = JDResumeComparisonPipeline()

    results = []
    for candidate in candidates:
        result = pipeline.compute_resume_jd_score(jd, candidate["resume"])
        results.append({
            "name": candidate["name"],
            "score": result.weighted_final_score,
            "recommendation": "✅ Interview" if result.weighted_final_score >= 70 else "❌ Reject"
        })

    # Sort by score
    results.sort(key=lambda x: x["score"], reverse=True)

    print("\nCandidate Ranking:")
    print("-" * 60)
    for i, result in enumerate(results, 1):
        print(f"{i}. {result['name']:15} Score: {result['score']:5.1f}  {result['recommendation']}")

    print("\n")


def demo_different_models():
    """Demonstrate using different embedding models"""
    print("=" * 80)
    print("DEMO 5: Different Embedding Models")
    print("=" * 80)

    jd = "Python backend developer with Django experience"
    resume = "Backend engineer with Python and Django expertise"

    models = [
        'sentence-transformers/all-mpnet-base-v2',
        'sentence-transformers/all-MiniLM-L6-v2',
    ]

    print("Comparing same JD and Resume with different models:\n")

    for model_name in models:
        print(f"Model: {model_name}")
        pipeline = JDResumeComparisonPipeline(model_name=model_name)
        result = pipeline.compute_resume_jd_score(jd, resume)
        print(f"Score: {result.weighted_final_score:.1f}/100\n")

    print("\n")


def demo_export_json():
    """Demonstrate exporting results to JSON"""
    print("=" * 80)
    print("DEMO 6: Export Results to JSON")
    print("=" * 80)

    pipeline = JDResumeComparisonPipeline()

    jd = "Python developer with 3+ years experience"
    resume = "Backend engineer with 4 years Python experience"

    result = pipeline.compute_resume_jd_score(jd, resume)

    # Export to JSON
    output_path = "demo_result.json"
    pipeline.export_result_to_json(result, output_path)

    print(f"✅ Results exported to: {output_path}")
    print(f"Final Score: {result.weighted_final_score:.1f}/100")
    print("\n")


def main():
    """Run all demos"""
    print("\n")
    print("🚀 JD-Resume Semantic Comparison System - Demo")
    print("=" * 80)
    print("\n")

    try:
        demo_basic_usage()
        demo_file_comparison()
        demo_custom_weights()
        demo_batch_screening()
        demo_different_models()
        demo_export_json()

        print("=" * 80)
        print("✅ All demos completed successfully!")
        print("=" * 80)
        print("\n")

    except Exception as e:
        print(f"\n❌ Error running demos: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

