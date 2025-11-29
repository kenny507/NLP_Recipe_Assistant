"""
Streamlit web interface for the recipe assistant.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
from src.rag.pipeline import RecipeRAGPipeline
import yaml


@st.cache_resource
def load_pipeline(retrieval_method: str):
    """Load and cache the RAG pipeline."""
    return RecipeRAGPipeline(retrieval_method=retrieval_method)


def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="Recipe Assistant",
        page_icon="🍳",
        layout="wide"
    )
    
    st.title("🍳 Personal Recipe Assistant")
    st.markdown("Ask questions about recipes, ingredients, and cooking!")
    
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Sidebar for settings
    with st.sidebar:
        st.header("Settings")
        retrieval_method = st.selectbox(
            "Retrieval Method",
            ["hybrid", "bm25", "embedding"],
            index=0,
            help="Choose the retrieval method to use"
        )
        
        top_k = st.slider(
            "Number of recipes to retrieve",
            min_value=1,
            max_value=10,
            value=config['retrieval']['top_k'],
            help="How many recipes to consider when generating the answer"
        )
    
    # Load pipeline
    try:
        pipeline = load_pipeline(retrieval_method)
    except Exception as e:
        st.error(f"Error loading pipeline: {e}")
        st.info("Please make sure you have:")
        st.info("1. Set your OPENAI_API_KEY in .env file")
        st.info("2. Run preprocessing: python src/data_processing/preprocess.py")
        st.info("3. Built indices: python src/retrieval/build_indices.py")
        return
    
    # Example queries
    st.markdown("### Example Queries:")
    example_queries = [
        "What can I cook with eggs and tomatoes?",
        "How do I make pasta?",
        "What ingredients do I need for chocolate cake?",
        "Give me a recipe with chicken and rice"
    ]
    
    cols = st.columns(len(example_queries))
    for i, example in enumerate(example_queries):
        if cols[i].button(example, key=f"example_{i}"):
            st.session_state.query = example
    
    # Query input
    query = st.text_input(
        "Enter your question:",
        value=st.session_state.get('query', ''),
        placeholder="e.g., What can I cook with eggs and tomatoes?"
    )
    
    if st.button("Search", type="primary") or query:
        if query:
            with st.spinner("Searching recipes and generating answer..."):
                try:
                    result = pipeline.query(query, top_k=top_k)
                    
                    # Display response
                    st.markdown("### Answer:")
                    st.markdown(result['response'])
                    
                    # Display sources
                    if result['sources']:
                        st.markdown("### Sources:")
                        for i, source in enumerate(result['sources'], 1):
                            source_name = source.get('source', 'Unknown')
                            with st.expander(f"{i}. {source['title']} (Source: {source_name}, Score: {source['score']:.3f})"):
                                st.markdown(f"**Dataset:** {source_name}")
                                st.markdown(f"**Ingredients:** {source['ingredients']}")
                    
                    # Display metadata
                    with st.expander("Query Metadata"):
                        st.json({
                            'retrieval_method': result['retrieval_method'],
                            'num_retrieved': result['num_retrieved']
                        })
                
                except Exception as e:
                    st.error(f"Error processing query: {e}")


if __name__ == "__main__":
    main()

