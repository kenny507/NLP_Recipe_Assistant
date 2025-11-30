# How Evaluation Metrics & Configurations Are Applied

## Overview

This document explains how the evaluation metrics (MRR, Recall@k, Manual evaluation) and configurations (top-k=5, chunk_size=500, temperature=0.3) are actually implemented and used in your project.

---

## 1. Evaluation Metrics

### Mean Reciprocal Rank (MRR)

**What it measures:** How well the system ranks the first relevant result

**How it's calculated:**
```python
# From src/evaluation/metrics.py
def mean_reciprocal_rank(relevant_indices, retrieved_indices):
    for rank, idx in enumerate(retrieved_indices, 1):
        if idx in relevant_set:
            return 1.0 / rank  # First relevant result at rank 1 = 1.0, rank 2 = 0.5, etc.
    return 0.0  # No relevant results found
```

**How it's applied:**
1. **Test queries** are created with known relevant recipe chunks
2. **System retrieves** top-k chunks for each query
3. **MRR calculates** the rank of the first relevant chunk
4. **Average MRR** across all queries gives overall ranking quality

**Example:**
```
Query: "What can I cook with eggs and tomatoes?"
Relevant chunks: [chunk_123, chunk_456, chunk_789]

Retrieved results (top 5):
1. chunk_999 (not relevant)
2. chunk_123 (relevant!) ← First relevant at rank 2
3. chunk_456 (relevant)
4. chunk_789 (relevant)
5. chunk_111 (not relevant)

MRR = 1/2 = 0.5
```

**Where it's used:**
- `src/evaluation/evaluate.py` line 75: `print(f"MRR: {retrieval_results['mrr']:.4f}")`
- Evaluates all three methods: BM25, Embedding, Hybrid
- Compares which method ranks relevant results higher

---

### Recall@k

**What it measures:** Percentage of relevant recipes found in the top-k results

**How it's calculated:**
```python
# From src/evaluation/metrics.py
def recall_at_k(relevant_indices, retrieved_indices, k):
    relevant_set = set(relevant_indices)
    retrieved_set = set(retrieved_indices[:k])  # Top k results
    
    intersection = relevant_set & retrieved_set
    return len(intersection) / len(relevant_set)  # How many relevant found / total relevant
```

**How it's applied:**
1. **Test queries** have known relevant chunks (ground truth)
2. **System retrieves** top-k chunks (k=1, 3, 5, 10)
3. **Recall@k** = (relevant chunks in top-k) / (total relevant chunks)
4. **Average Recall@k** across queries

**Example:**
```
Query: "How to make pasta?"
Relevant chunks: [chunk_A, chunk_B, chunk_C, chunk_D, chunk_E]  (5 total)

Retrieved top-5:
1. chunk_A (relevant) ✓
2. chunk_X (not relevant)
3. chunk_B (relevant) ✓
4. chunk_C (relevant) ✓
5. chunk_Y (not relevant)

Recall@5 = 3/5 = 0.6 (60% of relevant chunks found in top-5)
```

**Where it's used:**
- `src/evaluation/evaluate.py` line 77: `print(f"Recall@{k}: {retrieval_results['recall'][k]:.4f}")`
- Calculated for k = [1, 3, 5, 10] to see how recall improves with more results
- Shows if system finds most relevant recipes

---

### Manual Evaluation

**What it measures:** Human judgment of response accuracy and source support

**How it's implemented:**
```python
# From src/evaluation/metrics.py
def check_response_correctness(response, sources, query):
    return {
        'is_supported': None,  # Human evaluates: Is response supported by sources?
        'is_relevant': None,   # Human evaluates: Is response relevant to query?
        'is_accurate': None,   # Human evaluates: Is information accurate?
        'has_citations': len(sources) > 0,  # Automatic: Does it have sources?
        'num_sources': len(sources)  # Automatic: How many sources?
    }
```

**How it's applied:**
1. **System generates** responses for test queries
2. **Human evaluators** check:
   - ✅ **Is supported:** Does the response use information from the retrieved sources?
   - ✅ **Is relevant:** Does the response answer the query?
   - ✅ **Is accurate:** Are the ingredients/steps correct?
   - ✅ **Has citations:** Are sources properly cited?
3. **Results recorded** for each query

**Where it's used:**
- `src/evaluation/evaluate.py` lines 85-89: Manual evaluation for sample queries
- Evaluates the full RAG pipeline (retrieval + generation)
- Checks if final responses are trustworthy

**Example Manual Evaluation:**
```
Query: "What can I cook with eggs and tomatoes?"

Response: "You can make Scrambled Eggs with Tomatoes (Recipe 1)..."

Human Evaluation:
- is_supported: ✅ Yes (mentions Recipe 1 from sources)
- is_relevant: ✅ Yes (answers the question)
- is_accurate: ✅ Yes (ingredients match sources)
- has_citations: ✅ Yes (cites Recipe 1)
```

---

## 2. Configurations

### Top-k Retrieval: 5 chunks per query

**What it means:** System retrieves the top 5 most relevant recipe chunks for each query

**How it's applied:**

1. **In Retrieval:**
```python
# From src/rag/pipeline.py line 113-116
if top_k is None:
    top_k = self.config['retrieval']['top_k']  # Gets 5 from config.yaml

retrieved_chunks = self.retriever.retrieve(query, top_k=top_k)  # Gets top 5
```

2. **In Evaluation:**
```python
# From src/evaluation/metrics.py line 101
results = retriever.retrieve(query, top_k=max(k_values))  # Gets top 10 for evaluation
```

3. **In Generation:**
```python
# From src/rag/generator.py line 31-37
# Formats all retrieved chunks (top 5) into context:
for i, result in enumerate(retrieved_chunks, 1):
    chunk = result['chunk']
    context_parts.append(
        f"Recipe {i}: {chunk['title']}\n"
        f"Ingredients: {chunk['ingredients']}\n"
        f"Instructions: {chunk['instructions']}\n"
    )
```

**Why 5?**
- Balance between context size and relevance
- Too few (1-2): May miss relevant recipes
- Too many (10+): May include irrelevant recipes, larger context = more tokens = higher cost
- 5 provides good coverage while keeping context manageable

**Where it's configured:**
- `config.yaml` line 12: `top_k: 5`
- Used throughout the pipeline for retrieval

---

### Chunk Size: 500 tokens

**What it means:** Each recipe chunk is limited to approximately 500 tokens (words/characters)

**How it's applied:**

1. **In Preprocessing:**
```python
# From src/data_processing/preprocess.py line 19-21
def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
    self.chunk_size = chunk_size  # 500 tokens
    self.chunk_overlap = chunk_overlap  # 50 tokens overlap
```

2. **In Chunking Logic:**
```python
# From src/data_processing/preprocess.py line 93-102
if len(recipe_info['full_text']) > self.chunk_size:
    # Split recipe if too long
    # Each chunk tries to stay under 500 tokens
    if current_length + inst_length > self.chunk_size and current_chunk:
        # Start new chunk when approaching 500 token limit
```

3. **How it's loaded:**
```python
# From src/data_processing/preprocess.py line 367
chunk_size=config['retrieval']['chunk_size'],  # Gets 500 from config.yaml
```

**Why 500 tokens?**
- **Too small (< 200):** May split recipes awkwardly, lose context
- **Too large (> 1000):** May include irrelevant info, harder to match precisely
- **500 tokens:** Good balance - enough context for a recipe, small enough for precise retrieval
- **50 token overlap:** Ensures continuity when recipes are split

**Example:**
```
Recipe: "Chocolate Chip Cookies"
Full text: 1200 tokens

Split into chunks:
- Chunk 1: tokens 0-500 (title + ingredients + first steps)
- Chunk 2: tokens 450-950 (overlap + middle steps)
- Chunk 3: tokens 900-1200 (overlap + final steps)
```

**Where it's configured:**
- `config.yaml` line 15: `chunk_size: 500`
- Used during preprocessing to create chunks

---

### Temperature: 0.3

**What it means:** Controls randomness/creativity of GPT-4o-mini responses
- 0.0 = Deterministic (same input → same output)
- 0.3 = Low randomness, mostly consistent
- 1.0 = High randomness, creative but inconsistent

**How it's applied:**

1. **In Generator Initialization:**
```python
# From src/rag/generator.py line 19-24
def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.3, ...):
    self.temperature = temperature  # 0.3
```

2. **In API Call:**
```python
# From src/rag/generator.py line 83-90
response = self.client.chat.completions.create(
    model=self.model,
    messages=[...],
    temperature=self.temperature,  # 0.3 - low randomness
    max_tokens=self.max_tokens
)
```

3. **How it's loaded:**
```python
# From src/rag/pipeline.py line 46-49
self.generator = RecipeGenerator(
    model=self.config['openai']['model'],
    temperature=self.config['openai']['temperature'],  # Gets 0.3 from config.yaml
    max_tokens=self.config['openai']['max_tokens']
)
```

**Why 0.3?**
- **Low temperature (0.0-0.3):** More consistent, factual responses
- **Medium (0.5-0.7):** Balanced creativity/consistency
- **High (0.8-1.0):** Creative but may hallucinate

**For recipe assistant:**
- Need **accuracy** over creativity
- Want **consistent** responses for same query
- Don't want model to "make up" recipes
- 0.3 provides slight variation while maintaining accuracy

**Example:**
```
Temperature 0.0: Always same response (boring, but accurate)
Temperature 0.3: Slight variation, mostly consistent (good balance)
Temperature 1.0: Very creative, may hallucinate recipes (bad for accuracy)
```

**Where it's configured:**
- `config.yaml` line 7: `temperature: 0.3`
- Used in generation step

---

## 3. How They Work Together

### Complete Evaluation Flow

```
1. PREPARE TEST QUERIES
   - Create queries with known relevant chunks
   - Example: {"query": "eggs and tomatoes", "relevant_chunk_ids": [123, 456]}

2. RUN RETRIEVAL EVALUATION
   - For each method (BM25, Embedding, Hybrid):
     a. Retrieve top-5 chunks (top_k=5)
     b. Calculate MRR (rank of first relevant)
     c. Calculate Recall@5 (how many relevant in top-5)
     d. Calculate Recall@1, Recall@3, Recall@10

3. RUN GENERATION EVALUATION
   - Generate responses using retrieved chunks
   - Use temperature=0.3 for consistent responses
   - Manual evaluation: Check accuracy, relevance, citations

4. COMPARE RESULTS
   - Which method has best MRR? (ranking quality)
   - Which method has best Recall@5? (coverage)
   - Which method generates most accurate responses?
```

### Configuration Impact

| Configuration | Impact on Evaluation |
|--------------|---------------------|
| **top_k=5** | Determines how many chunks are retrieved and evaluated |
| **chunk_size=500** | Affects retrieval precision (smaller = more precise) |
| **temperature=0.3** | Affects response consistency in manual evaluation |

---

## 4. Running Evaluation

### Command:
```bash
python src/evaluation/evaluate.py
```

### What it does:
1. Loads test queries from `data/test_queries.json`
2. Evaluates BM25, Embedding, and Hybrid methods
3. Calculates MRR and Recall@k for each
4. Generates sample responses for manual evaluation
5. Saves results to `evaluation_results.json`

### Output Example:
```
==================================================
Evaluating BM25 retrieval
==================================================
MRR: 0.6234
Recall@1: 0.4500
Recall@3: 0.6800
Recall@5: 0.8200
Recall@10: 0.9100

Generating responses for sample queries...
[Manual evaluation results]

==================================================
Evaluating EMBEDDING retrieval
==================================================
...

==================================================
Evaluating HYBRID retrieval
==================================================
...
```

---

## 5. Summary

### Evaluation Metrics:
- **MRR:** Measures ranking quality (how high relevant results appear)
- **Recall@k:** Measures coverage (how many relevant results found)
- **Manual:** Measures response quality (accuracy, relevance, citations)

### Configurations:
- **top_k=5:** Retrieves 5 chunks per query (balance of context and relevance)
- **chunk_size=500:** Splits recipes into 500-token chunks (good context size)
- **temperature=0.3:** Low randomness for consistent, accurate responses

### How They're Applied:
1. **Preprocessing:** Uses chunk_size=500 to create chunks
2. **Retrieval:** Uses top_k=5 to get top 5 chunks
3. **Generation:** Uses temperature=0.3 for consistent responses
4. **Evaluation:** Uses MRR and Recall@k to measure retrieval, manual evaluation for generation

All configurations are centralized in `config.yaml` and used throughout the pipeline!

