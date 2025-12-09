"""
Compare DOCX JD and Resume
Script to compare the sample DOCX files
"""

from src.document_parser import DocumentParser
from src.pipeline import JDResumeComparisonPipeline
from pathlib import Path

def main():
    print("\n" + "="*80)
    print("🚀 JD-Resume DOCX Comparison")
    print("="*80 + "\n")

    # File paths
    jd_file = "sample-data/Sr Network Engineer (US049I_E).docx"
    resume_file = "sample-data/Rajesh Kummara-NetworkL3-SME-11yrs-BLR.docx.docx"

    # Check if files exist
    if not Path(jd_file).exists():
        print(f"❌ JD file not found: {jd_file}")
        return

    if not Path(resume_file).exists():
        print(f"❌ Resume file not found: {resume_file}")
        return

    print(f"📄 JD File: {jd_file}")
    print(f"📄 Resume File: {resume_file}\n")

    # Parse DOCX files
    print("Step 1/4: Parsing JD DOCX file...")
    jd_text = DocumentParser.parse_file(jd_file)
    print(f"✓ Extracted {len(jd_text)} characters from JD\n")

    print("Step 2/4: Parsing Resume DOCX file...")
    resume_text = DocumentParser.parse_file(resume_file)
    print(f"✓ Extracted {len(resume_text)} characters from Resume\n")

    # Show preview
    print("Preview of JD (first 300 chars):")
    print("-" * 60)
    print(jd_text[:300] + "...\n")

    print("Preview of Resume (first 300 chars):")
    print("-" * 60)
    print(resume_text[:300] + "...\n")

    # Initialize pipeline with smaller model for faster processing
    print("Step 3/4: Initializing comparison pipeline...")
    print("(Using all-MiniLM-L6-v2 model for faster processing)")
    pipeline = JDResumeComparisonPipeline(
        model_name='sentence-transformers/all-MiniLM-L6-v2'
    )
    print("✓ Pipeline ready\n")

    # Run comparison
    print("Step 4/4: Computing semantic similarity...")
    print("-" * 60)
    result = pipeline.compute_resume_jd_score(jd_text, resume_text, verbose=True)

    # Display results
    print("\n" + "="*80)
    pipeline.print_summary(result)

    # Export to JSON
    output_file = "sample-data/comparison_result.json"
    pipeline.export_result_to_json(result, output_file)
    print(f"\n✅ Results exported to: {output_file}")

    # Print extracted features preview
    print("\n" + "="*80)
    print("EXTRACTED FEATURES PREVIEW")
    print("="*80)

    print("\n📋 JD Features:")
    print(f"  • Domain: {result.jd_features.domain}")
    print(f"  • Role Type: {result.jd_features.role_type}")
    print(f"  • Experience Required: {result.jd_features.experience_years}")
    print(f"  • Skills ({len(result.jd_features.skills)}): {', '.join(result.jd_features.skills[:10])}")
    if len(result.jd_features.skills) > 10:
        print(f"    ... and {len(result.jd_features.skills) - 10} more")
    print(f"  • Tools ({len(result.jd_features.tools)}): {', '.join(result.jd_features.tools[:10])}")
    if len(result.jd_features.tools) > 10:
        print(f"    ... and {len(result.jd_features.tools) - 10} more")

    print("\n👤 Resume Features:")
    print(f"  • Domain: {result.resume_features.domain}")
    print(f"  • Role Type: {result.resume_features.role_type}")
    print(f"  • Experience: {result.resume_features.experience_years}")
    print(f"  • Skills ({len(result.resume_features.skills)}): {', '.join(result.resume_features.skills[:10])}")
    if len(result.resume_features.skills) > 10:
        print(f"    ... and {len(result.resume_features.skills) - 10} more")
    print(f"  • Tools ({len(result.resume_features.tools)}): {', '.join(result.resume_features.tools[:10])}")
    if len(result.resume_features.tools) > 10:
        print(f"    ... and {len(result.resume_features.tools) - 10} more")

    # Summary
    print("\n" + "="*80)
    summary = pipeline.get_summary_dict(result)
    print("\n📊 QUICK SUMMARY")
    print("="*80)
    print(f"Final Score: {summary['final_score']}/100")
    print(f"Recommendation: {summary['recommendation']}")

    if summary['top_strengths']:
        print(f"\n✅ Top Strengths:")
        for strength in summary['top_strengths']:
            print(f"   • {strength}")

    if summary['areas_for_improvement']:
        print(f"\n⚠️  Areas for Improvement:")
        for area in summary['areas_for_improvement']:
            print(f"   • {area}")

    print("\n" + "="*80)
    print("✅ Comparison Complete!")
    print("="*80 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

