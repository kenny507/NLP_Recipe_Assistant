# How This System Uses RAG (Retrieval-Augmented Generation)

## What is RAG?

RAG combines **Retrieval** (finding relevant information) with **Generation** (creating responses using an LLM). Instead of relying solely on the LLM's training data, RAG:

1. **Retrieves** relevant documents/chunks from your dataset
2. **Augments** the LLM prompt with this retrieved context
3. **Generates** a response grounded in the retrieved information

This makes responses more accurate, verifiable, and up-to-date.

## RAG Flow in This Recipe Assistant

```
User Query: "What can I cook with eggs and tomatoes?"
    ↓
┌─────────────────────────────────────────────────┐
│ STEP 1: RETRIEVAL                                │
│ Find relevant recipes from your dataset          │
└─────────────────────────────────────────────────┘
    ↓
    ├─→ BM25 Retriever (keyword matching)
    │   Searches for recipes containing "eggs", "tomatoes"
    │
    ├─→ Embedding Retriever (semantic search)
    │   Finds recipes similar in meaning to the query
    │
    └─→ Hybrid Retriever (combines both)
        Returns top 5 most relevant recipe chunks
    ↓
┌─────────────────────────────────────────────────┐
│ STEP 2: CONTEXT AUGMENTATION                    │
│ Format retrieved recipes into context           │
└─────────────────────────────────────────────────┘
    ↓
Context sent to LLM:
"""
Available Recipes:
Recipe 1: Scrambled Eggs with Tomatoes
Ingredients: eggs, tomatoes, butter, salt
Instructions: Heat butter, add eggs, add tomatoes...

Recipe 2: Tomato and Egg Stir Fry
Ingredients: eggs, tomatoes, oil, garlic
Instructions: Heat oil, scramble eggs, add tomatoes...

User Question: What can I cook with eggs and tomatoes?
"""
    ↓
┌─────────────────────────────────────────────────┐
│ STEP 3: GENERATION                              │
│ GPT-4o-mini generates response using context    │
└─────────────────────────────────────────────────┘
    ↓
Response: "You can make several dishes with eggs and tomatoes:
1. Scrambled Eggs with Tomatoes (Recipe 1) - A simple breakfast...
2. Tomato and Egg Stir Fry (Recipe 2) - A quick stir-fry..."
    ↓
┌─────────────────────────────────────────────────┐
│ STEP 4: SOURCE CITATION                         │
│ Include references to the retrieved recipes      │
└─────────────────────────────────────────────────┘
    ↓
Final Output with Sources
```

## Key Components

### 1. Retrieval Component (`src/retrieval/`)

**BM25 Retriever:**
- Keyword-based search
- Matches exact words from query
- Fast, good for specific dish names

**Embedding Retriever:**
- Semantic search using OpenAI embeddings
- Understands meaning, not just keywords
- Good for queries like "healthy breakfast with eggs"

**Hybrid Retriever:**
- Combines BM25 (40%) + Embeddings (60%)
- Best of both worlds

### 2. Generation Component (`src/rag/generator.py`)

**What it does:**
1. Takes the user query
2. Takes the retrieved recipe chunks
3. Formats them into a structured prompt
4. Sends to GPT-4o-mini with instructions to:
   - Answer based ONLY on the provided recipes
   - Cite which recipes it's using
   - Be accurate and helpful

**The Prompt Structure:**
```
System: "You are a helpful cooking assistant..."
User: "Available Recipes: [retrieved recipes]
       User Question: [query]
       Please provide a helpful answer..."
```

### 3. Pipeline (`src/rag/pipeline.py`)

Orchestrates the entire flow:
1. Loads retrieval indices
2. Retrieves relevant chunks
3. Passes to generator
4. Returns formatted response with sources

## Why RAG is Better Than Plain LLM

| Plain LLM | RAG System |
|-----------|------------|
| Relies on training data (may be outdated) | Uses your actual recipe dataset |
| Can hallucinate recipes | Only uses real recipes from your data |
| No way to verify | Provides source citations |
| Generic responses | Specific to your dataset |

## Example Flow

**Query:** "What can I cook with eggs and tomatoes?"

1. **Retrieval:** System searches 10,000 indexed recipes
   - Finds 5 most relevant recipes containing eggs and tomatoes
   - Uses hybrid retrieval (BM25 + embeddings)

2. **Context Building:** Formats the 5 recipes:
   ```
   Recipe 1: Scrambled Eggs with Tomatoes
   Ingredients: eggs, tomatoes, butter...
   Instructions: Heat butter, add eggs...
   
   Recipe 2: Tomato Egg Drop Soup
   Ingredients: eggs, tomatoes, broth...
   ...
   ```

3. **Generation:** GPT-4o-mini reads the context and generates:
   ```
   "You can make several dishes with eggs and tomatoes:
   1. Scrambled Eggs with Tomatoes (Recipe 1) - A simple...
   2. Tomato Egg Drop Soup (Recipe 2) - A comforting..."
   ```

4. **Output:** Response + Sources showing which recipes were used

## Benefits of This RAG Implementation

✅ **Accurate:** Only uses recipes from your dataset  
✅ **Verifiable:** Provides source citations  
✅ **Up-to-date:** Can add new recipes without retraining  
✅ **Flexible:** Can use different retrieval methods  
✅ **Transparent:** Shows which recipes influenced the answer  

## The "Augmentation" Part

The "augmentation" happens when we:
- Take the user's query
- **Add** retrieved recipe context to it
- Send the **augmented prompt** (query + context) to the LLM
- The LLM generates a response **grounded in** the provided context

This is different from just asking the LLM directly, because we're giving it specific, relevant information to work with.

