"""
CLI Tool for JD-Resume Comparison
"""

import argparse
import json
from pathlib import Path
from src.pipeline import JDResumeComparisonPipeline


def main():
    parser = argparse.ArgumentParser(
        description='Semantic JD-Resume Comparison System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Compare JD and Resume from files
  python main.py --jd examples/sample_jd.txt --resume examples/sample_resume.txt
  
  # Save results to JSON
  python main.py --jd jd.txt --resume resume.txt --output result.json
  
  # Use different embedding model
  python main.py --jd jd.txt --resume resume.txt --model BAAI/bge-large-en
        """
    )

    parser.add_argument(
        '--jd',
        type=str,
        required=True,
        help='Path to Job Description text file'
    )

    parser.add_argument(
        '--resume',
        type=str,
        required=True,
        help='Path to Resume text file'
    )

    parser.add_argument(
        '--output',
        type=str,
        default=None,
        help='Path to save JSON output (optional)'
    )

    parser.add_argument(
        '--model',
        type=str,
        default='sentence-transformers/all-mpnet-base-v2',
        help='Embedding model name (default: all-mpnet-base-v2)'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Print detailed progress information'
    )

    parser.add_argument(
        '--json-only',
        action='store_true',
        help='Output only JSON without formatted display'
    )

    args = parser.parse_args()

    # Validate file paths
    if not Path(args.jd).exists():
        print(f"Error: JD file not found: {args.jd}")
        return 1

    if not Path(args.resume).exists():
        print(f"Error: Resume file not found: {args.resume}")
        return 1

    # Initialize pipeline
    if args.verbose:
        print(f"Initializing pipeline with model: {args.model}")

    pipeline = JDResumeComparisonPipeline(model_name=args.model)

    # Run comparison
    result = pipeline.compare_from_files(
        args.jd,
        args.resume,
        verbose=args.verbose
    )

    # Output results
    if args.json_only:
        print(json.dumps(result.model_dump(), indent=2, ensure_ascii=False))
    else:
        pipeline.print_summary(result)

    # Save to file if requested
    if args.output:
        pipeline.export_result_to_json(result, args.output)
        print(f"\n✅ Results saved to: {args.output}")

    return 0


if __name__ == "__main__":
    exit(main())

