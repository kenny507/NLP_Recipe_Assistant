# Project Architecture: Recipe Assistant RAG System

## Overview

Your Recipe Assistant uses **Retrieval-Augmented Generation (RAG)** to answer cooking questions by:
1. **Retrieving** relevant recipes from your dataset
2. **Augmenting** the LLM prompt with retrieved context
3. **Generating** accurate answers grounded in the retrieved recipes

---

## 🏗️ Complete RAG Pipeline Flow

```
User Query
    ↓
[RETRIEVAL] → Find relevant recipes
    ↓
[CONTEXT] → Format retrieved recipes
    ↓
[PROMPT] → Create prompt with query + context
    ↓
[GENERATION] → GPT-4o-mini generates answer
    ↓
[RESPONSE] → Answer + Source citations
```

---

## 📚 Part 1: Data Preprocessing & Chunking

**File**: `src/data_processing/preprocess.py`

### What Happens:
1. **Load raw datasets** (RecipeNLG, Food.com, Epicurious, AllRecipes)
2. **Clean text**: lowercase, remove special characters, normalize
3. **Extract recipe info**: title, ingredients, instructions, source
4. **Chunk recipes** into searchable pieces

### Chunking Strategy:

Your system uses a **two-tier chunking approach**:

#### Method 1: Full Recipe Chunks (Default)
- **One chunk per recipe** containing:
  - Title
  - All ingredients
  - Full instructions
- Used for recipes < 500 characters

#### Method 2: Segmented Chunks (Long Recipes)
- If recipe > 500 characters, split instructions into segments
- Each segment includes:
  - Title
  - Full ingredients list
  - Partial instructions (maintains context)

**Example Chunk Structure:**
```json
{
  "chunk_id": "recipe_123_0",
  "recipe_id": "123",
  "title": "Chocolate Chip Cookies",
  "text": "Chocolate Chip Cookies. Ingredients: flour, sugar, eggs... Instructions: Mix...",
  "ingredients": "flour, sugar, eggs, chocolate chips",
  "instructions": "Mix ingredients...",
  "chunk_type": "full_recipe",
  "source": "RecipeNLG"
}
```

### Why Chunk?
- **Smaller search units**: Better matching for specific queries
- **Context preservation**: Each chunk keeps recipe identity (title + ingredients)
- **Manageable size**: Fits in LLM context windows

---

## 🔍 Part 2: Retrieval Methods

Your system supports **3 retrieval methods**:

### Method 1: BM25 (Keyword-Based)

**File**: `src/retrieval/bm25_retriever.py`

#### How It Works:
1. **Tokenization**: 
   - Converts text to lowercase
   - Splits into words
   - Removes punctuation
   - Handles singular/plural variations

2. **Index Building**:
   - Creates inverted index (word → chunks containing that word)
   - Uses `BM25Okapi` algorithm from `rank_bm25` library
   - Stores tokenized chunks + BM25 scoring model

3. **Retrieval Process**:
   ```
   Query: "What can I cook with eggs and tomatoes?"
       ↓
   Tokenize: ["what", "can", "i", "cook", "with", "eggs", "and", "tomatoes"]
       ↓
   Query Expansion: Adds singular/plural variations
       ↓
   BM25 Scoring: Calculates relevance score for each chunk
       ↓
   Rank & Return: Top-k chunks by score
   ```

#### BM25 Scoring Formula:
- **Term Frequency (TF)**: How often query words appear in chunk
- **Inverse Document Frequency (IDF)**: Rare words weighted higher
- **Length Normalization**: Prevents long chunks from dominating

**Strengths:**
- ✅ Fast (no API calls needed)
- ✅ Great for exact keyword matches
- ✅ Works well for ingredient lists

**Weaknesses:**
- ❌ Misses semantic relationships ("eggs" vs "egg whites")
- ❌ No understanding of synonyms
- ❌ Struggles with conceptual queries

---

### Method 2: Embedding-Based (Semantic Search)

**File**: `src/retrieval/embedding_retriever_improved.py`

#### How It Works:

1. **Embedding Generation**:
   - Converts each chunk's text to a 1536-dimensional vector
   - Uses OpenAI's `text-embedding-ada-002` model
   - **Batching**: Processes 500 chunks per API call (configurable)
   - **Progress saving**: Saves every 5,000 chunks for resumption

2. **FAISS Index**:
   - Stores all embeddings in a FAISS index
   - Enables fast similarity search
   - Uses L2 (Euclidean) distance

3. **Retrieval Process**:
   ```
   Query: "What can I cook with eggs and tomatoes?"
       ↓
   Generate Query Embedding: [0.123, -0.456, ..., 0.789] (1536 dimensions)
       ↓
   FAISS Search: Find chunks with similar embeddings
       ↓
   Calculate Similarity: Cosine similarity or 1/(1 + distance)
       ↓
   Rank & Return: Top-k most similar chunks
   ```

#### Embedding Properties:
- **Semantic Understanding**: "eggs" and "egg whites" are similar
- **Context Awareness**: Understands cooking concepts
- **Dimensionality**: 1536 dimensions capture rich meaning

**Strengths:**
- ✅ Understands semantic relationships
- ✅ Handles synonyms and variations
- ✅ Good for conceptual queries ("healthy breakfast ideas")

**Weaknesses:**
- ❌ Slower (requires API calls)
- ❌ More expensive (API costs)
- ❌ Can miss exact keyword matches

---

### Method 3: Hybrid Retrieval (Combined)

**File**: `src/retrieval/hybrid_retriever.py`

#### How It Works:

1. **Retrieve from Both**:
   - Gets top-k results from BM25
   - Gets top-k results from Embedding
   - Retrieves 2×top_k from each (e.g., 10 if top_k=5)

2. **Score Normalization**:
   - Normalizes BM25 scores to [0, 1]
   - Normalizes embedding scores to [0, 1]
   - Ensures fair comparison

3. **Score Combination**:
   ```
   Combined Score = (bm25_weight × BM25_score) + (embedding_weight × Embedding_score)
   
   Default weights:
   - BM25: 0.4 (40%)
   - Embedding: 0.6 (60%)
   ```

4. **Deduplication & Ranking**:
   - Combines results from both methods
   - Removes duplicates (same chunk_id)
   - Sorts by combined score
   - Returns top-k

**Example**:
```
Query: "eggs and tomatoes"

BM25 Results:
- Recipe A (score: 0.8)
- Recipe B (score: 0.6)

Embedding Results:
- Recipe A (score: 0.9)
- Recipe C (score: 0.7)

Normalized & Combined:
- Recipe A: 0.4×0.8 + 0.6×0.9 = 0.86 (highest)
- Recipe C: 0.4×0.0 + 0.6×0.7 = 0.42
- Recipe B: 0.4×0.6 + 0.6×0.0 = 0.24
```

**Strengths:**
- ✅ Best of both worlds
- ✅ Handles exact matches AND semantic similarity
- ✅ More robust than either method alone

---

## 🤖 Part 3: Generation (LLM)

**File**: `src/rag/generator.py`

### Prompt Engineering:

Your system uses **strict grounding prompts** to ensure answers only come from retrieved recipes:

```
System Message:
"You are a helpful cooking assistant that provides accurate recipe 
information based ONLY on the verified sources provided. Do not use 
any information from your training data."

User Prompt:
"You are a helpful cooking assistant. Answer the user's question based 
ONLY on the following recipe information from the provided dataset.

IMPORTANT: You must ONLY use information from the recipes provided below. 
Do not use any information from your training data or general knowledge.

Available Recipes:
[Formatted retrieved recipes with titles, ingredients, instructions]

User Question: [query]

Please provide a helpful answer that:
1. Directly addresses the user's question using ONLY the recipes provided
2. References specific recipes (e.g., "Recipe 1", "Recipe 2")
3. Lists relevant ingredients and steps ONLY from the provided recipes
..."
```

### Generation Process:

1. **Format Context**: 
   - Converts retrieved chunks into structured text
   - Each recipe numbered and formatted clearly

2. **Create Prompt**:
   - Combines query + context + instructions
   - Emphasizes using ONLY provided recipes

3. **Generate Response**:
   - Uses GPT-4o-mini (faster, cheaper than GPT-4)
   - Temperature: 0.3 (more deterministic)
   - Max tokens: 1000 (keeps responses concise)

4. **Extract Sources**:
   - Returns response + source metadata
   - Includes titles, ingredients, sources, scores

---

## 🔄 Part 4: Complete Pipeline

**File**: `src/rag/pipeline.py`

### Initialization:
```python
RecipeRAGPipeline(retrieval_method="hybrid")
```

1. **Load Config**: Reads settings from `config.yaml`
2. **Load Indices**: 
   - BM25 index (if needed)
   - Embedding index (if needed)
3. **Initialize Retriever**:
   - BM25 only
   - Embedding only
   - Hybrid (combines both)
4. **Initialize Generator**: GPT-4o-mini client

### Query Processing:
```python
pipeline.query("What can I cook with eggs?")
```

1. **Retrieve** (`retriever.retrieve()`):
   - BM25: Keyword search
   - Embedding: Semantic search  
   - Hybrid: Combined search
   - Returns top-k chunks with scores

2. **Generate** (`generator.generate()`):
   - Formats chunks into context
   - Creates grounded prompt
   - Calls GPT-4o-mini
   - Extracts sources

3. **Return Result**:
   - Response text
   - Source recipes (with citations)
   - Metadata (method, num_retrieved)

---

## 📊 Index Building Process

**File**: `src/retrieval/build_indices.py`

### Step-by-Step:

1. **Load Chunks**:
   - Reads from `data/processed/all_chunks.json`
   - Or uses sampled chunks (`all_chunks_sampled.json`)

2. **Build BM25 Index**:
   - Tokenizes all chunks
   - Creates BM25Okapi model
   - Saves: `bm25_retriever.pkl`, `bm25_retriever_bm25.pkl`

3. **Build Embedding Index**:
   - Processes chunks in batches (500 at a time)
   - Calls OpenAI API for embeddings
   - Saves progress every 5,000 chunks
   - Builds FAISS index
   - Saves: `embedding_retriever.pkl`, `embedding_retriever.faiss`, `embedding_retriever_embeddings.npy`

### Optimizations:
- **Batch Processing**: 500 chunks per API call (vs 1)
- **Progress Saving**: Resume if interrupted
- **Retry Logic**: Exponential backoff for API errors
- **Efficient Storage**: FAISS for fast similarity search

---

## 🎯 Why This Architecture?

### 1. **Hybrid Retrieval**
- BM25 catches exact matches ("chocolate chip cookies")
- Embeddings catch semantic matches ("sweet baked treats with chocolate")
- Combined = better coverage

### 2. **Chunking Strategy**
- Full recipes for short queries
- Segmented for long recipes
- Maintains context (title + ingredients in each chunk)

### 3. **Strict Grounding**
- Prompts explicitly tell LLM to use ONLY retrieved recipes
- Prevents hallucination
- Ensures answers are verifiable

### 4. **Efficient Indexing**
- BM25: Fast, no API needed
- Embeddings: Cached, reusable
- FAISS: Fast similarity search

---

## 📈 Performance Characteristics

### BM25:
- **Speed**: ⚡⚡⚡⚡⚡ (Very fast - milliseconds)
- **Accuracy (Keywords)**: ⭐⭐⭐⭐⭐
- **Accuracy (Semantic)**: ⭐⭐
- **Cost**: Free

### Embedding:
- **Speed**: ⚡⚡⚡ (Fast after indexing - seconds)
- **Accuracy (Keywords)**: ⭐⭐⭐
- **Accuracy (Semantic)**: ⭐⭐⭐⭐⭐
- **Cost**: ~$0.10 per 1M tokens (one-time indexing cost)

### Hybrid:
- **Speed**: ⚡⚡⚡ (Combines both - slightly slower)
- **Accuracy (Keywords)**: ⭐⭐⭐⭐⭐
- **Accuracy (Semantic)**: ⭐⭐⭐⭐⭐
- **Cost**: Same as embedding (indexing cost only)

---

## 🔧 Configuration

**File**: `config.yaml`

Key settings:
- **`top_k`**: 5 (number of recipes to retrieve)
- **`bm25_weight`**: 0.4 (40% weight in hybrid)
- **`embedding_weight`**: 0.6 (60% weight in hybrid)
- **`chunk_size`**: 500 (max characters per chunk)
- **`embedding_batch_size`**: 500 (chunks per API call)
- **`temperature`**: 0.3 (LLM creativity - lower = more deterministic)

---

## 💡 Example Flow

**User Query**: "What can I cook with eggs and tomatoes?"

1. **BM25 Retrieval**:
   - Finds recipes with "eggs" AND "tomatoes"
   - Scores: Recipe A (0.85), Recipe B (0.72)

2. **Embedding Retrieval**:
   - Finds semantically similar recipes
   - Scores: Recipe A (0.91), Recipe C (0.78), Recipe D (0.65)

3. **Hybrid Combination**:
   - Normalizes scores
   - Combines: Recipe A (0.88), Recipe C (0.47), Recipe B (0.29)
   - Returns top 5

4. **Context Formatting**:
   ```
   Recipe 1: Tomato and Egg Scramble
   Ingredients: eggs, tomatoes, salt, pepper
   Instructions: Scramble eggs, add tomatoes...
   
   Recipe 2: Shakshuka
   ...
   ```

5. **LLM Generation**:
   - Reads formatted recipes
   - Generates answer using ONLY these recipes
   - References specific recipes
   - Lists ingredients and steps

6. **Response**:
   ```
   "Based on the recipes in our dataset, you can cook:
   
   1. Tomato and Egg Scramble (Recipe 1) - A simple dish with 
      scrambled eggs and fresh tomatoes...
   
   2. Shakshuka (Recipe 2) - Eggs poached in a tomato sauce..."
   ```

---

## 🎓 Key Concepts Summary

| Concept | Description |
|---------|-------------|
| **RAG** | Retrieval-Augmented Generation - retrieve context, then generate |
| **Chunking** | Breaking recipes into searchable pieces |
| **BM25** | Keyword-based ranking algorithm (term frequency + IDF) |
| **Embeddings** | Dense vector representations of text meaning (1536 dims) |
| **FAISS** | Fast similarity search library for embeddings |
| **Hybrid** | Combining BM25 + Embeddings with weighted scores |
| **Grounding** | Constraining LLM to use only retrieved context |

---

## 🔍 File Structure Overview

```
src/
├── data_processing/
│   └── preprocess.py          # Clean & chunk recipes
├── retrieval/
│   ├── bm25_retriever.py      # Keyword search
│   ├── embedding_retriever_improved.py  # Semantic search
│   ├── hybrid_retriever.py    # Combined search
│   └── build_indices.py       # Build both indices
├── rag/
│   ├── pipeline.py            # Main RAG orchestrator
│   └── generator.py           # LLM response generation
└── app/
    └── streamlit_app.py       # Web interface
```

---

This architecture gives you:
- ✅ **Fast retrieval** (BM25 for keywords)
- ✅ **Semantic understanding** (Embeddings)
- ✅ **Robust results** (Hybrid combination)
- ✅ **Grounded answers** (Strict prompt engineering)
- ✅ **Verifiable sources** (Recipe citations)

All working together to create a reliable, accurate recipe assistant!

