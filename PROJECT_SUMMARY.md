# Project Summary: Personal Recipe Assistant with RAG

## Overview

This project implements a complete Retrieval-Augmented Generation (RAG) system for answering cooking-related questions. The system combines keyword-based (BM25) and semantic (dense embeddings) retrieval methods to provide accurate, source-grounded answers.

## Architecture

### 1. Data Processing (`src/data_processing/`)
- **Preprocessing**: Cleans and normalizes recipe text
- **Chunking**: Splits recipes into manageable chunks
- **Format Support**: Handles RecipeNLG, Food.com, and Epicurious datasets

### 2. Retrieval (`src/retrieval/`)
- **BM25Retriever**: Keyword-based retrieval using rank-bm25
- **EmbeddingRetriever**: Semantic retrieval using OpenAI embeddings + FAISS
- **HybridRetriever**: Combines both methods with configurable weights

### 3. RAG Pipeline (`src/rag/`)
- **Generator**: Uses GPT-4o-mini to generate responses
- **Pipeline**: Orchestrates retrieval and generation
- **Prompt Engineering**: Structured prompts for accurate responses

### 4. Evaluation (`src/evaluation/`)
- **Metrics**: MRR, Recall@k, Precision@k
- **Correctness Checks**: Framework for manual evaluation
- **Comparison**: Evaluates different retrieval methods

### 5. Applications (`src/app/`)
- **CLI Interface**: Command-line tool for queries
- **Web Interface**: Streamlit-based web app

## Key Features

✅ **Hybrid Retrieval**: Combines BM25 and dense embeddings  
✅ **Multiple Datasets**: Supports RecipeNLG, Food.com, Epicurious  
✅ **Source Citations**: Responses include recipe sources  
✅ **Configurable**: Easy to adjust weights, chunk sizes, etc.  
✅ **Evaluation Framework**: Built-in metrics for testing  
✅ **User-Friendly**: Both CLI and web interfaces  

## Workflow

1. **Data Collection**: Download recipe datasets
2. **Preprocessing**: Clean and chunk recipes
3. **Index Building**: Create BM25 and embedding indices
4. **Query Processing**: Retrieve relevant chunks and generate answers
5. **Evaluation**: Measure performance with metrics

## Configuration

All settings are in `config.yaml`:
- OpenAI model settings
- Retrieval parameters (weights, top_k, chunk sizes)
- Data paths
- Evaluation settings

## Usage Examples

### Command Line
```bash
# Single query
python src/app/main.py --method hybrid --query "What can I cook with eggs?"

# Interactive mode
python src/app/main.py --method hybrid --interactive
```

### Python API
```python
from src.rag.pipeline import RecipeRAGPipeline

pipeline = RecipeRAGPipeline(retrieval_method="hybrid")
result = pipeline.query("What can I cook with eggs and tomatoes?")
print(result['response'])
```

### Web Interface
```bash
streamlit run src/app/streamlit_app.py
```

## File Structure

```
NLP_Recipe_Assistant/
├── config.yaml                 # Configuration
├── requirements.txt            # Dependencies
├── setup.py                    # Package setup
├── .env.example                # Environment template
├── README.md                   # Main documentation
├── SETUP_GUIDE.md             # Detailed setup instructions
├── QUICKSTART.md              # Quick start guide
├── PROJECT_SUMMARY.md          # This file
├── data/
│   ├── raw/                   # Raw datasets (download here)
│   ├── processed/             # Processed chunks
│   └── indices/               # Built indices
├── src/
│   ├── data_processing/       # Preprocessing
│   ├── retrieval/             # Retrievers
│   ├── rag/                   # RAG pipeline
│   ├── evaluation/            # Evaluation metrics
│   └── app/                   # Interfaces
└── scripts/                   # Utility scripts
```

## Next Steps for Development

1. **Dataset Integration**: Download and integrate actual recipe datasets
2. **Testing**: Create test queries and evaluate performance
3. **Optimization**: Tune retrieval weights and chunking strategies
4. **Prompt Refinement**: Experiment with different prompt templates
5. **Evaluation**: Run full evaluation suite and compare methods
6. **Deployment**: Consider deploying web interface for users

## Dependencies

- **OpenAI API**: For embeddings and generation
- **FAISS**: Vector similarity search
- **rank-bm25**: Keyword retrieval
- **Streamlit**: Web interface (optional)
- **Standard libraries**: pandas, numpy, etc.

## Notes

- **API Costs**: Building embedding indices uses OpenAI API credits
- **Processing Time**: Large datasets may take hours to process
- **Storage**: Indices can be large (several GB for large datasets)
- **Environment**: Requires Python 3.8+ and OpenAI API key

## Authors

- Kenny Tran (ypz6hw@virginia.edu)
- Rex Wang (xfg7ab@virginia.edu)
- Alex Song (wfc3gw@virginia.edu)

## License

See LICENSE file.

