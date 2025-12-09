# 📁 Project Structure

Complete overview of the JD-Resume Semantic Comparison System

## 📊 Directory Layout

```
jd-resume-comparison/
│
├── 📄 README.md                    # Complete documentation
├── 📄 QUICKSTART.md               # Quick start guide
├── 📄 requirements.txt            # Python dependencies
├── 📄 setup.cfg                   # Pytest configuration
├── 📄 .gitignore                  # Git ignore rules
│
├── 🐍 main.py                     # CLI interface
├── 🌐 api.py                      # FastAPI REST API
├── 🎮 demo.py                     # Demo script
├── ⚡ test_quick.py               # Quick test
│
├── 📦 src/                        # Main source code
│   ├── __init__.py
│   ├── models.py                  # Pydantic data models
│   ├── feature_extractor.py      # Feature extraction engine
│   ├── embedding_service.py      # Transformer embeddings
│   ├── similarity_engine.py      # Similarity computation
│   ├── scoring.py                 # Weighted scoring
│   ├── pipeline.py                # End-to-end orchestration
│   └── utils.py                   # Utility functions
│
├── 🧪 tests/                      # Test suite
│   ├── __init__.py
│   ├── test_feature_extractor.py
│   ├── test_embedding_service.py
│   └── test_pipeline.py
│
└── 📂 examples/                   # Sample files
    ├── sample_jd.txt
    ├── sample_resume.txt
    └── sample_output.json
```

## 🔍 Module Overview

### Core Modules

#### 1. **models.py** - Data Models
Defines Pydantic models for type-safe data handling:

- `ExtractedFeatures`: Structured features from JD/Resume
- `FeatureScores`: Individual similarity scores (0-1)
- `ScoringWeights`: Configurable weights for final score
- `ComparisonResult`: Complete comparison output

**Key Classes:**
```python
ExtractedFeatures(
    summary, experience_years, skills, tools,
    responsibilities, certifications, domain, role_type
)

FeatureScores(
    summary_score, skill_score, tools_score, ...
)

ComparisonResult(
    feature_scores, weighted_final_score, reasoning,
    feature_comparison_table, jd_features, resume_features
)
```

---

#### 2. **feature_extractor.py** - Feature Extraction
Extracts structured information from raw text.

**Main Class:** `FeatureExtractor`

**Methods:**
- `extract(text, doc_type)` → `ExtractedFeatures`
- `_extract_summary()` → Profile/Job summary
- `_extract_experience()` → Years of experience
- `_extract_skills()` → Technical skills
- `_extract_tools()` → Tools & technologies
- `_extract_responsibilities()` → Job duties
- `_extract_certifications()` → Certifications
- `_extract_domain()` → Industry domain
- `_extract_role_type()` → Job role category

**Techniques Used:**
- Regex pattern matching
- Section detection
- Keyword dictionaries (6 categories)
- Semantic grouping

**Keyword Categories:**
- Programming languages (22+)
- Frameworks (20+)
- Databases (14+)
- Cloud/DevOps (15+)
- Data/AI (15+)
- Methodologies (12+)

---

#### 3. **embedding_service.py** - Semantic Embeddings
Generates semantic embeddings using transformer models.

**Main Class:** `EmbeddingService`

**Methods:**
- `get_embedding(text)` → `np.ndarray`
- `get_embeddings(texts)` → Batched embeddings
- `compare_embeddings(vec1, vec2)` → Cosine similarity
- `compute_text_similarity(text1, text2)` → Direct comparison
- `compute_list_similarity(list1, list2)` → Bipartite matching
- `semantic_search(query, corpus)` → Find similar texts

**Supported Models:**
- `sentence-transformers/all-mpnet-base-v2` (default, 420MB)
- `sentence-transformers/all-MiniLM-L6-v2` (fast, 80MB)
- `BAAI/bge-large-en` (best quality, 1.2GB)
- `BAAI/bge-base-en-v1.5` (balanced, 420MB)

**Features:**
- Normalized embeddings (L2 norm = 1)
- Batch processing
- Cosine similarity computation
- Maximum bipartite matching for lists

---

#### 4. **similarity_engine.py** - Similarity Computation
Computes feature-by-feature semantic similarity.

**Main Class:** `SimilarityEngine`

**Methods:**
- `compute_feature_scores()` → `FeatureScores`
- `_compute_summary_score()` → Summary similarity
- `_compute_skill_score()` → Skills matching
- `_compute_tools_score()` → Tools alignment
- `_compute_experience_score()` → Experience gap analysis
- `_compute_certification_score()` → Cert matching
- `_compute_responsibility_score()` → Duties alignment
- `_compute_domain_score()` → Industry match
- `_compute_role_match_score()` → Role type match
- `generate_comparison_table()` → Detailed breakdown

**Scoring Strategy:**
- **Skills**: Bipartite matching + coverage bonus
- **Experience**: Gap analysis with penalties
- **Tools**: Semantic matching (neutral if not specified)
- **Summary**: Direct text similarity
- **Certifications**: List similarity (neutral if optional)
- **Responsibilities**: List similarity
- **Domain**: Exact match bonus + semantic
- **Role**: Exact match or semantic

---

#### 5. **scoring.py** - Weighted Scoring
Computes final weighted score and generates reasoning.

**Main Class:** `ScoringEngine`

**Methods:**
- `compute_weighted_score()` → 0-100 score
- `generate_reasoning()` → Detailed explanation
- `create_comparison_result()` → Complete result

**Default Weights:**
```
Skills:          35%  ████████████████
Experience:      15%  ███████
Tools:           15%  ███████
Responsibilities: 10% █████
Summary:         10%  █████
Certifications:   5%  ██
Domain:           5%  ██
Role Match:       5%  ██
```

**Recommendation Thresholds:**
- 80-100: Strong candidate ✅
- 65-79:  Good candidate ✓
- 50-64:  Moderate match ⚠
- 0-49:   Weak match ✗

---

#### 6. **pipeline.py** - Orchestration
End-to-end pipeline coordinating all components.

**Main Class:** `JDResumeComparisonPipeline`

**Methods:**
- `compute_resume_jd_score(jd, resume)` → Main function
- `compare_from_files(jd_path, resume_path)` → File-based
- `export_result_to_json(result, path)` → JSON export
- `print_summary(result)` → Console output
- `get_summary_dict(result)` → Simplified summary

**Pipeline Steps:**
1. Extract features from JD
2. Extract features from Resume
3. Compute semantic similarities
4. Generate comparison table
5. Calculate weighted score
6. Generate reasoning

---

#### 7. **utils.py** - Utilities
Helper functions for text processing and formatting.

**Functions:**
- `clean_text()` → Text normalization
- `extract_email()` → Email extraction
- `extract_phone()` → Phone extraction
- `calculate_match_percentage()` → Format scores
- `truncate_text()` → Text truncation
- `format_list_for_display()` → List formatting
- `create_progress_bar()` → ASCII progress bars
- `get_score_color()` → Terminal colors

---

### Interface Modules

#### 1. **main.py** - Command Line Interface
Full-featured CLI with argument parsing.

**Arguments:**
- `--jd`: Path to JD file (required)
- `--resume`: Path to resume file (required)
- `--output`: JSON output path (optional)
- `--model`: Embedding model name (optional)
- `--verbose`: Show progress (flag)
- `--json-only`: JSON output only (flag)

**Usage:**
```bash
python main.py --jd jd.txt --resume resume.txt --verbose
```

---

#### 2. **api.py** - REST API
FastAPI-based REST API with automatic documentation.

**Endpoints:**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check |
| POST | `/compare` | Full comparison |
| POST | `/compare/summary` | Simplified summary |
| POST | `/compare/files` | Upload files |
| GET | `/models` | List models |

**Features:**
- Automatic OpenAPI documentation (`/docs`)
- Request/response validation
- File upload support
- Model selection per request

**Start Server:**
```bash
python api.py
# or
uvicorn api:app --reload
```

---

#### 3. **demo.py** - Demonstration
Comprehensive demo showing all features.

**Demos:**
1. Basic usage
2. File-based comparison
3. Custom weights
4. Batch screening
5. Different models
6. JSON export

**Run:**
```bash
python demo.py
```

---

### Test Modules

#### 1. **test_feature_extractor.py**
Tests for feature extraction logic.

**Tests (15+):**
- Summary extraction
- Experience parsing
- Skill detection
- Tool identification
- Domain classification
- Role type detection
- Certification extraction
- Edge cases (empty text, etc.)

---

#### 2. **test_embedding_service.py**
Tests for embedding generation and similarity.

**Tests (15+):**
- Single embedding
- Batch embeddings
- Similarity computation
- List similarity
- Semantic search
- Normalization
- Synonym understanding
- Edge cases

---

#### 3. **test_pipeline.py**
Integration tests for the complete pipeline.

**Tests (15+):**
- End-to-end comparison
- Score validation
- JSON export
- Summary generation
- Verbose mode
- Good/poor match scenarios
- Empty inputs

**Run Tests:**
```bash
pytest                           # All tests
pytest -v                        # Verbose
pytest --cov=src                 # With coverage
pytest tests/test_pipeline.py    # Specific file
```

---

## 🎯 Data Flow

```
Input (JD + Resume Text)
         ↓
[FeatureExtractor]
         ↓
ExtractedFeatures (JD)    ExtractedFeatures (Resume)
         ↓                         ↓
         └─────────┬───────────────┘
                   ↓
         [EmbeddingService]
                   ↓
           Semantic Vectors
                   ↓
         [SimilarityEngine]
                   ↓
            FeatureScores
                   ↓
          [ScoringEngine]
                   ↓
         ComparisonResult
                   ↓
  Output (Score + Reasoning + Table)
```

## 🔧 Configuration Points

### 1. Embedding Model
```python
pipeline = JDResumeComparisonPipeline(
    model_name='sentence-transformers/all-mpnet-base-v2'
)
```

### 2. Scoring Weights
```python
custom_weights = ScoringWeights(
    skill_score=0.5,
    experience_score=0.2,
    # ... customize others
)
pipeline = JDResumeComparisonPipeline(weights=custom_weights)
```

### 3. Feature Keywords
Edit dictionaries in `FeatureExtractor`:
- `_load_skill_keywords()`
- `_load_tool_keywords()`
- `_load_domain_keywords()`
- `_load_role_keywords()`

## 📊 Performance Characteristics

| Operation | Time | Memory |
|-----------|------|--------|
| Model loading | 2-5s | 420MB-1.2GB |
| Feature extraction | <100ms | <10MB |
| Embedding (single) | 50-200ms | <50MB |
| Similarity computation | <50ms | <10MB |
| Full comparison | 1-3s | ~500MB |

## 🚀 Extension Points

Want to customize? Here are the key extension points:

1. **Add new features**: Extend `ExtractedFeatures` in `models.py`
2. **Custom extraction**: Add methods to `FeatureExtractor`
3. **Different similarity**: Modify `SimilarityEngine` methods
4. **Custom scoring**: Adjust weights or logic in `ScoringEngine`
5. **New interface**: Add endpoints to `api.py`

## 📚 Dependencies

**Core:**
- `sentence-transformers` - Embeddings
- `pydantic` - Data validation
- `numpy` - Numerical operations

**API:**
- `fastapi` - REST framework
- `uvicorn` - ASGI server

**Testing:**
- `pytest` - Test framework
- `pytest-cov` - Coverage

**ML Backend:**
- `torch` - PyTorch (via sentence-transformers)
- `transformers` - HuggingFace transformers
- `scikit-learn` - ML utilities

---

**Need more details?** Check individual module docstrings or run:
```bash
python -c "from src.pipeline import JDResumeComparisonPipeline; help(JDResumeComparisonPipeline)"
```

