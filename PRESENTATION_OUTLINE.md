# Presentation Outline: Personal Recipe Assistant with RAG

## Slide 1: Title + Group Members

**Title:** Personal Recipe Assistant with Retrieval-Augmented Generation

**Group Members:**
- Kenny Tran (ypz6hw@virginia.edu)
- Rex Wang (xfg7ab@virginia.edu)
- Alex Song (wfc3gw@virginia.edu)

**Course:** NLP Class
**Date:** [Your Presentation Date]

---

## Slide 2: Introduction - Why RAG?

### The Core Problem
- **Challenge:** People need accurate, verifiable recipe information
- **Real-world need:** Answer questions like:
  - "What can I cook with ingredients X, Y, and Z?"
  - "How do I make a specific dish?"
  - "What ingredients do I need to buy for a dish?"

### Why NOT Plain LLM?
❌ **Hallucination:** May invent recipes that don't exist  
❌ **Outdated:** Training data may be old  
❌ **No Verification:** Can't check if recipes are real  
❌ **No Citations:** Can't verify sources  

**Example Problem:**
> "If a model gives wrong steps or incorrect ingredients, the recipe might not turn out as expected."

### Why NOT Fine-tuning?
❌ **Expensive:** Requires GPU training (thousands of dollars)  
❌ **Inflexible:** Can't add new recipes without retraining  
❌ **Time-consuming:** Days/weeks to fine-tune  
❌ **Black box:** Hard to verify what model learned  

### Why RAG? ✅
✅ **Accurate:** Only uses recipes from verified dataset  
✅ **Verifiable:** Provides source citations  
✅ **Flexible:** Add new recipes instantly (just rebuild index)  
✅ **Transparent:** Shows which recipes influenced the answer  
✅ **Cost-effective:** No training needed, just API calls  
✅ **Up-to-date:** Can update dataset anytime  

### The RAG Advantage
> **"RAG makes LLMs trustworthy by grounding responses in verified recipe data, providing source citations, and enabling easy updates - perfect for a domain where accuracy matters."**

**Key Insight:** This connects to the broader NLP challenge: **How to make large language models more trustworthy by linking their answers to real data.**

---

## Slide 3: Method/Models - Design Choices & Architecture

### Motivation Behind Design Choices

**1. Why Hybrid Retrieval?**
- **BM25 (Keyword-based):** Excellent for exact dish name matching
  - Example: "chocolate chip cookies" → finds recipes with those exact words
- **Dense Embeddings (Semantic):** Better for conceptual queries
  - Example: "healthy breakfast with eggs" → understands meaning, not just keywords
- **Hybrid Approach:** Combines strengths of both (40% BM25, 60% embeddings)

**2. Why RAG Instead of Fine-tuning?**
- **Flexibility:** Can add new recipes without retraining
- **Transparency:** Provides source citations (users can verify)
- **Cost-effective:** No need to fine-tune large models
- **Up-to-date:** Can update dataset without model retraining

**3. Model Selection:**
- **Embeddings:** OpenAI `text-embedding-ada-002` (1536 dimensions)
  - Pre-trained, high-quality semantic representations
- **Generator:** GPT-4o-mini
  - Strong reasoning ability, cost-effective
  - Temperature: 0.3 (balanced creativity/consistency)

### System Architecture

```
┌─────────────────────────────────────────────────┐
│ USER QUERY                                      │
│ "What can I cook with eggs and tomatoes?"       │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ RETRIEVER (Hybrid)                              │
│  ├─ BM25 Retriever (keyword matching)          │
│  └─ Embedding Retriever (semantic search)       │
│     → Returns top 5 relevant recipe chunks     │
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ CONTEXT AUGMENTATION                            │
│ Formats retrieved recipes into structured prompt│
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ GENERATOR (GPT-4o-mini)                         │
│ Generates response grounded in retrieved recipes│
└─────────────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────────────┐
│ RESPONSE + SOURCE CITATIONS                     │
└─────────────────────────────────────────────────┘
```

---

## Slide 4: Method/Models - Components & Implementation

### Component 1: Data Processing
- **Preprocessing:** Clean and normalize recipe text
  - Lowercasing, removing special characters
  - Handling inconsistent formatting across datasets
- **Chunking:** Split recipes into 500-token chunks with 50-token overlap
  - Each chunk contains: title, ingredients, instructions, source
- **Datasets:** RecipeNLG, Food.com, Epicurious, AllRecipes
  - Combined into unified chunk collection (~200K chunks for evaluation)

### Component 2: Retrieval System
- **BM25 Retriever:**
  - Uses `rank-bm25` library
  - Tokenizes queries and matches against indexed recipes
  - Fast keyword-based search

- **Embedding Retriever:**
  - Converts recipes to embeddings using OpenAI API
  - Stores in FAISS index for fast similarity search
  - Handles semantic queries (e.g., "quick dinner ideas")

- **Hybrid Retriever:**
  - Combines BM25 and embedding scores
  - Weights: 40% BM25, 60% embeddings (tuned experimentally)
  - Normalizes and merges rankings

### Component 3: Generation & Prompting
- **Prompt Engineering:**
  ```
  System: "You are a helpful cooking assistant that provides 
           accurate recipe information based ONLY on the 
           verified sources provided..."
  
  User: "Available Recipes: [retrieved recipes]
         User Question: [query]
         Please provide a helpful answer..."
  ```
- **Key Design:**
  - Strict instructions to use ONLY provided recipes
  - Structured format for recipe context
  - Temperature: 0.3 (balanced creativity/accuracy)

### Component 4: RAG Pipeline
- Orchestrates retrieval → augmentation → generation
- Handles error cases (no results found)
- Formats output with source citations

---

## Slide 5: Evaluation

### Dataset
- **Sources:**
  - RecipeNLG dataset (Kaggle)
  - Food.com dataset (Kaggle)
  - Epicurious dataset
  - AllRecipes dataset
- **Scale:** ~200,000 recipe chunks (sampled from full dataset)
- **Content:** Each chunk includes:
  - Recipe title
  - Ingredients list
  - Cooking instructions
  - Source attribution

### Experimental Settings

**Retrieval Methods Tested:**
1. **BM25 only** (keyword-based)
2. **Embedding only** (semantic search)
3. **Hybrid** (40% BM25 + 60% embeddings)

**Evaluation Metrics:**
- **Mean Reciprocal Rank (MRR):** Measures ranking quality
- **Recall@k:** Percentage of relevant recipes in top-k results
- **Manual Correctness:** Human evaluation of response accuracy
- **Source Verification:** Check if cited recipes actually support the answer

**Test Queries:**
- Ingredient-based: "What can I cook with X, Y, Z?"
- Recipe requests: "How do I make [dish name]?"
- Ingredient lists: "What ingredients do I need for [dish]?"

**Configuration:**
- Top-k retrieval: 5 chunks per query
- Chunk size: 500 tokens
- Temperature: 0.3
- Max tokens: 1000

---

## Slide 6: Outcomes

### Key Results

**1. Hybrid Retrieval Outperforms Individual Methods**
- **BM25 alone:** Good for exact dish names, struggles with conceptual queries
  - Example: "healthy breakfast" → misses recipes without those exact words
- **Embeddings alone:** Better semantic understanding, but can miss specific terms
- **Hybrid (40/60):** Best balance - captures both keyword matches and semantic similarity

**2. RAG Ensures Grounded Responses**
- ✅ All responses come from verified recipe sources
- ✅ Source citations allow users to verify information
- ✅ No hallucinated recipes or ingredients
- ✅ Responses are specific to the actual dataset

**3. Prompt Engineering Matters**
- Strict "ONLY use provided recipes" instruction prevents hallucination
- Structured prompt format improves consistency
- Temperature 0.3 balances accuracy with natural language

### Challenges & Solutions

**Challenge 1: Dataset Noise**
- **Problem:** Inconsistent formatting across sources (Food.com had visual artifacts)
- **Solution:** Aggressive text preprocessing, filtering, normalization

**Challenge 2: Retrieval Ambiguity**
- **Problem:** BM25 struggles with queries like "Give me a recipe with eggs and bone broth" (no exact dish name)
- **Solution:** Hybrid approach - embeddings handle semantic queries, BM25 handles specific names

**Challenge 3: Prompt Sensitivity**
- **Problem:** Small wording changes led to different outputs
- **Solution:** Iterative prompt refinement, strict grounding instructions

### Takeaways

1. **Hybrid retrieval** (BM25 + embeddings) provides the best retrieval quality
2. **RAG architecture** successfully grounds LLM responses in verified data
3. **Prompt engineering** is crucial for preventing hallucination
4. **Source attribution** increases trust and verifiability

### Future Work
- Experiment with different chunking strategies (by-recipe vs. by-paragraph)
- Test different retrieval weight combinations
- Expand evaluation with more diverse query types
- Compare against baseline (no RAG) quantitatively

---

## Additional Notes for Presenters

### Key Points to Emphasize:
1. **RAG vs. Plain LLM:** Emphasize the trust/verifiability advantage
2. **Hybrid Retrieval:** Explain why combining keyword + semantic search works better
3. **Real-world Application:** Cooking is a domain where accuracy matters
4. **Evaluation:** Show that responses are grounded in actual recipes

### Potential Demo:
- Show a query example: "What can I cook with eggs and tomatoes?"
- Walk through: retrieval → context → generation → response with sources
- Highlight that all information comes from the dataset

### Visual Suggestions:
- Architecture diagram (Slide 3)
- Comparison table: BM25 vs. Embeddings vs. Hybrid
- Example query flow with actual output
- Screenshot of the Streamlit UI showing source citations

---

## Quick Reference: Technical Details

**Technologies Used:**
- OpenAI API (embeddings + GPT-4o-mini)
- FAISS (vector similarity search)
- rank-bm25 (keyword retrieval)
- Streamlit (web interface)
- Python 3.8+

**Key Files:**
- `src/retrieval/bm25_retriever.py` - Keyword retrieval
- `src/retrieval/embedding_retriever_improved.py` - Semantic retrieval
- `src/retrieval/hybrid_retriever.py` - Combined retrieval
- `src/rag/pipeline.py` - RAG orchestration
- `src/rag/generator.py` - LLM response generation

**Configuration:**
- Hybrid weights: 40% BM25, 60% embeddings
- Top-k: 5 chunks per query
- Temperature: 0.3
- Chunk size: 500 tokens

