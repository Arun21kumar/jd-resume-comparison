"""
Quick test script to verify the system works
"""

from src.pipeline import JDResumeComparisonPipeline

# Simple test
jd = """
Python Backend Developer
Required: Python, Django, 3+ years experience
"""

resume = """
Backend Engineer with 4 years Python experience.
Skills: Python, Django, PostgreSQL, Docker
"""

print("🚀 Testing JD-Resume Comparison System...")
print("=" * 60)

try:
    pipeline = JDResumeComparisonPipeline(
        model_name='sentence-transformers/all-MiniLM-L6-v2'
    )
    print("✓ Pipeline initialized")

    result = pipeline.compute_resume_jd_score(jd, resume, verbose=True)
    print("✓ Comparison completed")

    print("\n" + "=" * 60)
    print(f"Final Score: {result.weighted_final_score:.1f}/100")
    print("=" * 60)

    print("\n✅ System is working correctly!")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

