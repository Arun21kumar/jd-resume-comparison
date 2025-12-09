# JD-Resume Semantic Similarity System

A production-grade system for calculating semantic similarity between Job Descriptions (JD) and Resumes using transformer-based embeddings.

## 🎯 Overview

This system provides:

- **Feature Extraction**: Automatically extracts structured features (skills, experience, tools, etc.) from JD and Resume texts
- **Semantic Embeddings**: Uses state-of-the-art transformer models (SBERT, BGE, all-mpnet-base-v2) for semantic understanding
- **Feature-by-Feature Comparison**: Computes similarity scores for each feature independently
- **Weighted Scoring**: Calculates final match score (0-100) based on customizable weights
- **Detailed Reasoning**: Provides comprehensive explanation of the match quality

## 🚀 Key Features

- ✅ **Pure Semantic Matching** - No keyword matching, all comparisons use embeddings
- ✅ **Synonym Understanding** - Recognizes "developer" ≈ "engineer", "Python" ≈ "Python3"
- ✅ **Context Awareness** - Understands job roles, domains, and technical contexts
- ✅ **Production Ready** - Type hints, Pydantic models, comprehensive tests
- ✅ **Multiple Interfaces** - CLI, Python API, REST API
- ✅ **Customizable** - Configurable weights and embedding models

## 📦 Installation

### Prerequisites

- Python 3.8+
- pip

### Setup

```bash
# Clone the repository
cd jd-resume-comparison

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 🎮 Usage

### 1. Command Line Interface (CLI)

```bash
# Basic comparison
python main.py --jd examples/sample_jd.txt --resume examples/sample_resume.txt

# Save results to JSON
python main.py --jd examples/sample_jd.txt --resume examples/sample_resume.txt --output result.json

# Use different model
python main.py --jd jd.txt --resume resume.txt --model BAAI/bge-large-en

# Verbose mode
python main.py --jd jd.txt --resume resume.txt --verbose

# JSON output only
python main.py --jd jd.txt --resume resume.txt --json-only
```

### 2. Python API

```python
from src.pipeline import JDResumeComparisonPipeline

# Initialize pipeline
pipeline = JDResumeComparisonPipeline()

# Compare from text
jd_text = "Senior Python Developer with 5+ years..."
resume_text = "Experienced Backend Engineer..."

result = pipeline.compute_resume_jd_score(jd_text, resume_text)

# Access results
print(f"Final Score: {result.weighted_final_score:.1f}/100")
print(f"Recommendation: {result.reasoning}")

# Print formatted summary
pipeline.print_summary(result)

# Export to JSON
pipeline.export_result_to_json(result, "output.json")

# Compare from files
result = pipeline.compare_from_files("jd.txt", "resume.txt")
```

### 3. REST API

```bash
# Start the API server
python api.py

# Or with uvicorn
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

**API Endpoints:**

```bash
# Health check
curl http://localhost:8000/

# Compare JD and Resume
curl -X POST http://localhost:8000/compare \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "Python developer with 5 years...",
    "resume_text": "Backend engineer with Python..."
  }'

# Get simplified summary
curl -X POST http://localhost:8000/compare/summary \
  -H "Content-Type: application/json" \
  -d '{
    "jd_text": "...",
    "resume_text": "..."
  }'

# Compare from files
curl -X POST http://localhost:8000/compare/files \
  -F "jd_file=@jd.txt" \
  -F "resume_file=@resume.txt"

# List available models
curl http://localhost:8000/models
```

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    JD-Resume Comparison Pipeline             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. Feature Extractor                                        │
│     ├── Regex patterns                                       │
│     ├── NLP chunking                                         │
│     ├── Keyword grouping                                     │
│     └── Outputs: ExtractedFeatures                          │
│                                                              │
│  2. Embedding Service                                        │
│     ├── Model: all-mpnet-base-v2 / BGE / Instructor         │
│     ├── Normalized embeddings                               │
│     └── Cosine similarity                                   │
│                                                              │
│  3. Similarity Engine                                        │
│     ├── Feature-by-feature comparison                       │
│     ├── List similarity with bipartite matching             │
│     └── Outputs: FeatureScores                             │
│                                                              │
│  4. Scoring Engine                                          │
│     ├── Weighted score computation                          │
│     ├── Reasoning generation                                │
│     └── Outputs: ComparisonResult (0-100)                  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Extracted Features

From both JD and Resume:

1. **Summary** - Job/Profile summary
2. **Experience Years** - Years of experience required/possessed
3. **Skills** - Technical skills (Python, Java, etc.)
4. **Tools** - Tools & technologies (Docker, AWS, etc.)
5. **Responsibilities** - Job duties and achievements
6. **Certifications** - Professional certifications
7. **Domain** - Industry domain (fintech, healthtech, etc.)
8. **Role Type** - Job role (Backend, Frontend, Full-stack, etc.)

### Scoring Weights (Default)

```python
{
    "summary_score": 0.10,      # 10%
    "skill_score": 0.35,        # 35% - Highest weight
    "tools_score": 0.15,        # 15%
    "experience_score": 0.15,   # 15%
    "certification_score": 0.05, # 5%
    "responsibility_score": 0.10, # 10%
    "domain_score": 0.05,       # 5%
    "role_match_score": 0.05    # 5%
}
```

## 📊 Output Format

### Example JSON Output

```json
{
  "feature_scores": {
    "summary_score": 0.83,
    "skill_score": 0.91,
    "tools_score": 0.78,
    "experience_score": 0.88,
    "certification_score": 0.72,
    "responsibility_score": 0.85,
    "domain_score": 0.93,
    "role_match_score": 0.95
  },
  "weighted_final_score": 85.4,
  "reasoning": "Overall Match Quality: Excellent Match (85.4/100)...",
  "feature_comparison_table": {
    "skills": {
      "jd": ["Python", "Django", "PostgreSQL"],
      "resume": ["Python", "Django", "Flask", "PostgreSQL"],
      "score": 91.0,
      "match_quality": "Excellent"
    }
  }
}
```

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
Experience Score          ███████████████████████████████░░░░░░░░░  88.0%
...
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_pipeline.py

# Run with verbose output
pytest -v
```

## 🔧 Advanced Usage

### Custom Weights

```python
from src.models import ScoringWeights
from src.pipeline import JDResumeComparisonPipeline

# Define custom weights
custom_weights = ScoringWeights(
    skill_score=0.5,      # Increase skill importance
    experience_score=0.2,
    tools_score=0.1,
    summary_score=0.1,
    responsibility_score=0.05,
    certification_score=0.03,
    domain_score=0.01,
    role_match_score=0.01
)

# Initialize with custom weights
pipeline = JDResumeComparisonPipeline(weights=custom_weights)
```

### Different Embedding Models

```python
# Use BGE model (higher quality)
pipeline = JDResumeComparisonPipeline(
    model_name='BAAI/bge-large-en'
)

# Use MiniLM (faster, smaller)
pipeline = JDResumeComparisonPipeline(
    model_name='sentence-transformers/all-MiniLM-L6-v2'
)
```

## 📁 Project Structure

```
jd-resume-comparison/
├── src/
│   ├── __init__.py
│   ├── models.py              # Pydantic models
│   ├── feature_extractor.py   # Feature extraction logic
│   ├── embedding_service.py   # Transformer embeddings
│   ├── similarity_engine.py   # Similarity computation
│   ├── scoring.py             # Weighted scoring
│   └── pipeline.py            # End-to-end orchestration
├── tests/
│   ├── __init__.py
│   ├── test_feature_extractor.py
│   ├── test_embedding_service.py
│   └── test_pipeline.py
├── examples/
│   ├── sample_jd.txt
│   └── sample_resume.txt
├── main.py                    # CLI interface
├── api.py                     # FastAPI REST API
├── requirements.txt
└── README.md
```

## 🎯 How It Works

### 1. Feature Extraction

The system extracts structured features using:

- **Regex patterns** for experience, certifications
- **Keyword matching** from curated dictionaries
- **Section detection** for summaries, responsibilities
- **Semantic clustering** for domain and role identification

### 2. Semantic Embedding

Each feature is converted to a dense vector using transformer models:

- Text normalization
- Batched encoding for efficiency
- L2 normalization for cosine similarity

### 3. Similarity Computation

Different strategies for different feature types:

- **Text fields** (summary): Direct cosine similarity
- **Lists** (skills): Bipartite matching - each item finds best match
- **Experience**: Numeric comparison + semantic fallback
- **Domain/Role**: Exact match bonus + semantic similarity

### 4. Weighted Scoring

```
Final Score = Σ(feature_score × weight) × 100
```

Higher weights for more important features (skills, experience).

## 🔍 Example Use Cases

### Use Case 1: Recruiter Screening

```python
# Screen 100 resumes against a JD
pipeline = JDResumeComparisonPipeline()

results = []
for resume_file in resume_files:
    result = pipeline.compare_from_files(jd_file, resume_file)
    results.append({
        'candidate': resume_file,
        'score': result.weighted_final_score,
        'recommendation': 'Interview' if result.weighted_final_score > 70 else 'Reject'
    })

# Sort by score
results.sort(key=lambda x: x['score'], reverse=True)
```

### Use Case 2: Candidate Self-Assessment

```python
# Help candidates optimize their resumes
result = pipeline.compute_resume_jd_score(jd_text, resume_text)

print(f"Your match score: {result.weighted_final_score:.1f}%")
print("\nAreas to improve:")
summary = pipeline.get_summary_dict(result)
for area in summary['areas_for_improvement']:
    print(f"- {area}")
```

### Use Case 3: Job Recommendation

```python
# Find best jobs for a candidate
candidate_resume = load_resume()

job_matches = []
for job in available_jobs:
    result = pipeline.compute_resume_jd_score(job.description, candidate_resume)
    job_matches.append({
        'job_title': job.title,
        'company': job.company,
        'match_score': result.weighted_final_score
    })

# Recommend top matches
top_jobs = sorted(job_matches, key=lambda x: x['match_score'], reverse=True)[:5]
```

## 🚫 What NOT to Do

This system is designed for **semantic similarity**, not:

- ❌ Exact keyword matching
- ❌ Boolean AND/OR logic
- ❌ Regex-only matching
- ❌ Bag-of-words TF-IDF
- ❌ Simple string overlap

All comparisons are **embedding-based** for true semantic understanding.

## 🌟 Performance

- **Model loading**: ~2-5 seconds (one-time)
- **Single comparison**: ~1-3 seconds
- **Batch processing**: ~0.5 seconds per comparison (with batching)

## 📚 Dependencies

- `sentence-transformers` - Transformer embeddings
- `pydantic` - Data validation
- `fastapi` - REST API
- `pytest` - Testing
- `numpy` - Numerical operations

## 🤝 Contributing

Contributions welcome! Areas for enhancement:

- Additional embedding models
- PDF/DOCX parsing
- Multi-language support
- Resume anonymization
- Batch processing optimization

## 📄 License

MIT License

## 👥 Authors

AI University - JD-Resume Comparison System

## 🙏 Acknowledgments

- Sentence Transformers library
- HuggingFace transformers
- FastAPI framework

---

**Ready to use!** Start comparing JDs and Resumes semantically. 🚀

