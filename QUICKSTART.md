# 🚀 Quick Start Guide

Get started with the JD-Resume Semantic Comparison System in 5 minutes!

## Installation

```bash
# 1. Navigate to the project directory
cd jd-resume-comparison

# 2. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

## Quick Test

Run a quick test to verify everything works:

```bash
python test_quick.py
```

## Basic Usage Examples

### 1️⃣ Command Line (Simplest)

```bash
# Compare JD and Resume from files
python main.py --jd examples/sample_jd.txt --resume examples/sample_resume.txt

# Save results to JSON
python main.py --jd examples/sample_jd.txt --resume examples/sample_resume.txt --output result.json
```

### 2️⃣ Python Code (Most Flexible)

Create a file `my_comparison.py`:

```python
from src.pipeline import JDResumeComparisonPipeline

# Your JD text
jd_text = """
Senior Python Developer
Required: 5+ years Python, Django, PostgreSQL, AWS
"""

# Candidate's resume
resume_text = """
Backend Engineer with 6 years experience
Skills: Python, Django, Flask, PostgreSQL, Redis, Docker, AWS
"""

# Initialize and run
pipeline = JDResumeComparisonPipeline()
result = pipeline.compute_resume_jd_score(jd_text, resume_text)

# Print results
print(f"Match Score: {result.weighted_final_score:.1f}/100")
pipeline.print_summary(result)
```

Run it:
```bash
python my_comparison.py
```

### 3️⃣ REST API (For Integration)

Start the API server:

```bash
python api.py
```

Then in another terminal:

```bash
# Test the API
curl -X POST http://localhost:8000/compare/summary \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "Python developer with 3+ years",
    "resume_text": "Backend engineer with 4 years Python experience"
  }'
```

Or open `http://localhost:8000/docs` in your browser for interactive API documentation.

## Understanding the Output

### Console Output

```
================================================================================
JD-RESUME COMPARISON SUMMARY
================================================================================

🎯 Final Score: 85.4/100

Feature Scores:
--------------------------------------------------------------------------------
Summary Score             ████████████████████████████████░░░░░░░░  83.0%
Skill Score               ████████████████████████████████████░░░░  91.0%
Tools Score               ███████████████████████████░░░░░░░░░░░░░  78.0%
...

Recommendation:
✅ Strong candidate - Highly recommended for interview
```

### JSON Output

```json
{
  "weighted_final_score": 85.4,
  "feature_scores": {
    "skill_score": 0.91,
    "experience_score": 0.88,
    ...
  },
  "recommendation": "Strong candidate - Highly recommended for interview"
}
```

## Common Use Cases

### Screen Multiple Candidates

```python
from src.pipeline import JDResumeComparisonPipeline

jd = "Senior Backend Engineer, Python, 5+ years..."
resumes = [
    "Resume 1 text...",
    "Resume 2 text...",
    "Resume 3 text..."
]

pipeline = JDResumeComparisonPipeline()

for i, resume in enumerate(resumes, 1):
    result = pipeline.compute_resume_jd_score(jd, resume)
    print(f"Candidate {i}: {result.weighted_final_score:.1f}/100")
```

### Custom Weights (Emphasize Skills)

```python
from src.models import ScoringWeights
from src.pipeline import JDResumeComparisonPipeline

# Make skills 50% of total score
custom_weights = ScoringWeights(
    skill_score=0.5,
    experience_score=0.2,
    tools_score=0.15,
    summary_score=0.05,
    responsibility_score=0.05,
    certification_score=0.03,
    domain_score=0.01,
    role_match_score=0.01
)

pipeline = JDResumeComparisonPipeline(weights=custom_weights)
result = pipeline.compute_resume_jd_score(jd, resume)
```

### Use Different Embedding Models

```python
# Faster, smaller model
pipeline = JDResumeComparisonPipeline(
    model_name='sentence-transformers/all-MiniLM-L6-v2'
)

# Higher quality model (slower)
pipeline = JDResumeComparisonPipeline(
    model_name='BAAI/bge-large-en'
)
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test
pytest tests/test_pipeline.py -v
```

## Running the Demo

See all features in action:

```bash
python demo.py
```

## Troubleshooting

### Issue: Model download is slow
**Solution**: The first run downloads the embedding model (~420MB). This is one-time only.

### Issue: Out of memory
**Solution**: Use a smaller model:
```python
pipeline = JDResumeComparisonPipeline(
    model_name='sentence-transformers/all-MiniLM-L6-v2'
)
```

### Issue: Import errors
**Solution**: Make sure you're in the project root and venv is activated:
```bash
source .venv/bin/activate
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

## Next Steps

- 📖 Read the full [README.md](README.md) for detailed documentation
- 🧪 Explore [demo.py](demo.py) for advanced examples
- 🌐 Check [API documentation](http://localhost:8000/docs) after starting the server
- 🔧 Customize [src/models.py](src/models.py) for your weights
- 📊 Review [examples/sample_output.json](examples/sample_output.json) for output format

## Quick Reference

| Task | Command |
|------|---------|
| CLI comparison | `python main.py --jd jd.txt --resume resume.txt` |
| Start API server | `python api.py` |
| Run tests | `pytest` |
| Run demo | `python demo.py` |
| Quick test | `python test_quick.py` |

## Support

For issues or questions:
1. Check the [README.md](README.md)
2. Review example code in [demo.py](demo.py)
3. Examine test cases in [tests/](tests/)

---

**Ready to compare!** 🎯

