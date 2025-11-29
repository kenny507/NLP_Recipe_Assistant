# Personal Recipe Assistant with Retrieval-Augmented Generation

A RAG-based cooking assistant that answers questions like:
- "What can I cook with ingredients X, Y, and Z?"
- "How do I make a specific dish?"
- "What ingredients do I need to buy for a dish?"

## Project Overview

This project implements a Retrieval-Augmented Generation (RAG) system that combines:
- **BM25** for keyword-based retrieval
- **Dense embeddings** (OpenAI text-embedding-ada-002) for semantic search
- **Hybrid retrieval** combining both methods
- **GPT-4o-mini** for response generation

## Project Structure

```
NLP_Recipe_Assistant/
├── data/
│   ├── raw/              # Raw recipe datasets
│   ├── processed/        # Preprocessed recipe chunks
│   └── indices/          # FAISS indices and BM25 models
├── src/
│   ├── data_processing/  # Data preprocessing and chunking
│   ├── retrieval/        # BM25, embedding, and hybrid retrievers
│   ├── rag/              # RAG pipeline components
│   ├── evaluation/       # Evaluation metrics
│   └── app/              # Application interface
├── config.yaml           # Configuration file
├── requirements.txt      # Python dependencies
└── README.md
```

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   Create a `.env` file with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

3. **Download recipe datasets:**
   - RecipeNLG: Available on Kaggle
   - Food.com: Available on Kaggle
   - Epicurious: Available publicly
   
   Place them in `data/raw/` directory.

4. **Preprocess data:**
   ```bash
   python src/data_processing/preprocess.py
   ```

5. **Build indices:**
   ```bash
   python src/retrieval/build_indices.py
   ```

6. **Run the application:**
   ```bash
   python src/app/main.py
   ```

## Usage

### Command Line Interface
```python
from src.rag.pipeline import RecipeRAGPipeline

pipeline = RecipeRAGPipeline()
response = pipeline.query("What can I cook with eggs and tomatoes?")
print(response)
```

### Web Interface
```bash
streamlit run src/app/streamlit_app.py
```

## Evaluation

Run evaluation metrics:
```bash
python src/evaluation/evaluate.py
```

Metrics include:
- Mean Reciprocal Rank (MRR)
- Recall@k
- Manual correctness checks

## Authors

- Kenny Tran (ypz6hw@virginia.edu)
- Rex Wang (xfg7ab@virginia.edu)
- Alex Song (wfc3gw@virginia.edu)

## License

See LICENSE file for details.
