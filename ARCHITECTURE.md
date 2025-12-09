# System Architecture Diagram

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                     JD-RESUME COMPARISON SYSTEM                      │
│                    Production-Grade Semantic Matching                │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────┐                                      ┌──────────────┐
│  Job Desc    │                                      │   Resume     │
│   (Text)     │                                      │   (Text)     │
└──────┬───────┘                                      └──────┬───────┘
       │                                                     │
       │        ┌────────────────────────────────────┐      │
       └────────►  FEATURE EXTRACTION ENGINE         ◄──────┘
                └────────────────┬───────────────────┘
                                 │
                    ┌────────────┴────────────┐
                    ▼                         ▼
        ┌─────────────────────┐   ┌─────────────────────┐
        │  JD Features JSON   │   │ Resume Features JSON│
        ├─────────────────────┤   ├─────────────────────┤
        │• Summary            │   │• Summary            │
        │• Experience: 5+ yrs │   │• Experience: 6+ yrs │
        │• Skills: [...]      │   │• Skills: [...]      │
        │• Tools: [...]       │   │• Tools: [...]       │
        │• Responsibilities   │   │• Responsibilities   │
        │• Certifications     │   │• Certifications     │
        │• Domain: fintech    │   │• Domain: fintech    │
        │• Role: Backend      │   │• Role: Backend      │
        └──────────┬──────────┘   └──────────┬──────────┘
                   │                         │
                   └──────────┬──────────────┘
                              ▼
                ┌──────────────────────────────┐
                │   EMBEDDING SERVICE          │
                │   (Transformer Models)       │
                ├──────────────────────────────┤
                │ • all-mpnet-base-v2         │
                │ • Convert text → vectors     │
                │ • L2 Normalization          │
                │ • Batch processing          │
                └──────────────┬───────────────┘
                               │
                               ▼
                ┌──────────────────────────────┐
                │   SIMILARITY ENGINE          │
                │   (Semantic Comparison)      │
                ├──────────────────────────────┤
                │ Feature-by-Feature Matching: │
                │ ✓ Summary      → 0.85       │
                │ ✓ Skills       → 0.92       │
                │ ✓ Tools        → 0.88       │
                │ ✓ Experience   → 0.95       │
                │ ✓ Certs        → 0.85       │
                │ ✓ Responsib.   → 0.89       │
                │ ✓ Domain       → 1.00       │
                │ ✓ Role Match   → 0.98       │
                └──────────────┬───────────────┘
                               │
                               ▼
                ┌──────────────────────────────┐
                │      SCORING ENGINE          │
                │   (Weighted Combination)     │
                ├──────────────────────────────┤
                │  Weights:                    │
                │  • Skills:        35%        │
                │  • Experience:    15%        │
                │  • Tools:         15%        │
                │  • Summary:       10%        │
                │  • Responsib:     10%        │
                │  • Certs:         5%         │
                │  • Domain:        5%         │
                │  • Role:          5%         │
                │                              │
                │  Final = Σ(score × weight)   │
                └──────────────┬───────────────┘
                               │
                               ▼
                ┌──────────────────────────────┐
                │    COMPARISON RESULT         │
                ├──────────────────────────────┤
                │ Final Score: 91.4 / 100      │
                │                              │
                │ Feature Comparison Table     │
                │ Detailed Reasoning           │
                │ Recommendation: ✅ Interview │
                └──────────────────────────────┘
```

## Component Interaction Flow

```
┌─────────┐
│  INPUT  │  JD Text + Resume Text
└────┬────┘
     │
     ▼
┌──────────────────┐
│FeatureExtractor  │  Uses: Regex, NLP, Keywords
├──────────────────┤
│ extract()        │  ──→  ExtractedFeatures(summary, skills, ...)
└────┬─────────────┘
     │ 
     ▼
┌──────────────────┐
│EmbeddingService  │  Uses: Transformer Model
├──────────────────┤
│ get_embedding()  │  ──→  np.ndarray [768-dim vector]
│ compare_emb()    │  ──→  Cosine Similarity [0-1]
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│SimilarityEngine  │  Uses: Embeddings + Logic
├──────────────────┤
│ compute_scores() │  ──→  FeatureScores(skill: 0.92, ...)
│ comparison_tbl() │  ──→  Dict with details
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ ScoringEngine    │  Uses: Weights + Math
├──────────────────┤
│ weighted_score() │  ──→  Float [0-100]
│ reasoning()      │  ──→  String explanation
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ComparisonResult  │  Pydantic Model
├──────────────────┤
│ • feature_scores │
│ • final_score    │
│ • reasoning      │
│ • comp_table     │
└──────────────────┘
```

## Feature Extraction Deep Dive

```
                    Input Text
                        │
        ┌───────────────┼───────────────┐
        ▼               ▼               ▼
    Regex          Sections        Keywords
    Patterns       Detection       Matching
        │               │               │
        ▼               ▼               ▼
   Experience      Summary/        Skills/Tools
   "5+ years"   Responsibilities   Extraction
        │               │               │
        └───────────────┼───────────────┘
                        ▼
                ExtractedFeatures
                {
                  summary: "...",
                  experience_years: "5+",
                  skills: ["Python", "Django", ...],
                  tools: ["Docker", "AWS", ...],
                  responsibilities: [...],
                  certifications: [...],
                  domain: "fintech",
                  role_type: "Backend"
                }
```

## Semantic Similarity Computation

```
Text A: "Python developer"     Text B: "Python engineer"
    │                               │
    ▼                               ▼
Embedding                       Embedding
[0.23, -0.41,                  [0.25, -0.39,
 0.67, ...]                     0.65, ...]
 768 dims                       768 dims
    │                               │
    └──────────┬────────────────────┘
               ▼
      Cosine Similarity
      = dot(A, B) / (||A|| × ||B||)
      = 0.94  (High similarity!)
      
      
For Lists (Skills):
JD Skills: ["Python", "Django", "PostgreSQL"]
Resume:    ["Python", "Flask", "MySQL", "Docker"]

    Compute all pairs:
    ┌──────────┬──────┬───────┬─────────┬────────┐
    │          │Python│ Flask │  MySQL  │ Docker │
    ├──────────┼──────┼───────┼─────────┼────────┤
    │Python    │ 1.00 │ 0.78  │  0.45   │  0.32  │
    │Django    │ 0.65 │ 0.92  │  0.51   │  0.38  │
    │PostgreSQL│ 0.43 │ 0.48  │  0.87   │  0.29  │
    └──────────┴──────┴───────┴─────────┴────────┘
    
    Bipartite Matching:
    Python    → Python     (1.00)
    Django    → Flask      (0.92)
    PostgreSQL→ MySQL      (0.87)
    
    Average: (1.00 + 0.92 + 0.87) / 3 = 0.93
```

## Scoring Calculation Example

```
Feature Scores:                    Weights:
─────────────────────────────────────────────────
summary_score      = 0.85     ×    0.10  =  0.085
skill_score        = 0.92     ×    0.35  =  0.322
tools_score        = 0.88     ×    0.15  =  0.132
experience_score   = 0.95     ×    0.15  =  0.143
certification      = 0.85     ×    0.05  =  0.043
responsibility     = 0.89     ×    0.10  =  0.089
domain_score       = 1.00     ×    0.05  =  0.050
role_match_score   = 0.98     ×    0.05  =  0.049
                                    ────────────
                                    SUM = 0.913

Final Score = 0.913 × 100 = 91.3 / 100
```

## System Interfaces

```
┌────────────────────────────────────────────────┐
│           JD-Resume Comparison System          │
└────────────────────────────────────────────────┘
                      │
      ┌───────────────┼───────────────┐
      │               │               │
      ▼               ▼               ▼
┌──────────┐   ┌───────────┐   ┌──────────┐
│   CLI    │   │  Python   │   │   REST   │
│  main.py │   │    API    │   │   API    │
└──────────┘   │pipeline.py│   │  api.py  │
      │        └───────────┘   └──────────┘
      │               │               │
      ▼               ▼               ▼
    Args          Function      HTTP Request
     │            Calls           POST /compare
     │               │               │
     └───────────────┼───────────────┘
                     ▼
          JDResumeComparisonPipeline
                     │
                     ▼
              ComparisonResult
                     │
      ┌──────────────┼──────────────┐
      │              │              │
      ▼              ▼              ▼
   Console        JSON File      HTTP Response
   Output         Export         JSON
```

## Technology Stack

```
┌─────────────────────────────────────────┐
│         APPLICATION LAYER               │
│  • CLI (argparse)                       │
│  • REST API (FastAPI)                   │
│  • Python SDK                           │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         BUSINESS LOGIC LAYER            │
│  • Feature Extraction                   │
│  • Similarity Computation               │
│  • Scoring & Reasoning                  │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         AI/ML LAYER                     │
│  • Sentence Transformers                │
│  • PyTorch                              │
│  • HuggingFace Transformers             │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│         DATA LAYER                      │
│  • Pydantic Models                      │
│  • NumPy Arrays                         │
│  • JSON I/O                             │
└─────────────────────────────────────────┘
```

## Deployment Options

```
┌─────────────────────────────────────────┐
│           LOCAL EXECUTION               │
│  python main.py --jd ... --resume ...   │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│           API SERVER                    │
│  uvicorn api:app --host 0.0.0.0         │
│  └─→ Serves REST endpoints              │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│           BATCH PROCESSING              │
│  for resume in resumes:                 │
│    score = pipeline.compute(jd, resume) │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│       CONTAINERIZED (Future)            │
│  Docker + Kubernetes deployment         │
└─────────────────────────────────────────┘
```

---

## Performance Optimization Points

```
1. Model Loading (One-time)
   ┌──────────────┐
   │ Load Model   │  ~3 seconds
   └──────────────┘
          │
          ▼ (cached in memory)
   ┌──────────────┐
   │ Ready to Use │  Instant after first load
   └──────────────┘

2. Embedding Generation
   Single text:  50-200ms
   Batch (10):   300-500ms  (efficient!)
   
3. Similarity Computation
   Cosine sim:   <1ms
   List match:   <50ms
   
4. Total Pipeline
   Full comparison: 1-3 seconds
```

---

**Visual guide complete!** See code for implementation details.

