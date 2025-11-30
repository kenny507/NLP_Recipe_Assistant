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
import base64
import os


@st.cache_resource
def load_pipeline(retrieval_method: str):
    """Load and cache the RAG pipeline."""
    return RecipeRAGPipeline(retrieval_method=retrieval_method)


def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="Recipe Assistant",
        page_icon="🍳",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Load background image if available (supports .jpg, .jpeg, .png)
    background_image_css = ""
    image_extensions = [".jpg", ".jpeg", ".png"]
    background_image_path = None
    
    # Try to find image with any supported extension
    for ext in image_extensions:
        potential_path = project_root / "assets" / f"header_background{ext}"
        if potential_path.exists():
            background_image_path = potential_path
            break
    
    if background_image_path and background_image_path.exists():
        # Determine MIME type based on extension
        ext = background_image_path.suffix.lower()
        if ext in [".jpg", ".jpeg"]:
            mime_type = "image/jpeg"
        elif ext == ".png":
            mime_type = "image/png"
        else:
            mime_type = "image/jpeg"  # default
        
        with open(background_image_path, "rb") as img_file:
            img_data = base64.b64encode(img_file.read()).decode()
            background_image_css = f"""background-image: linear-gradient(135deg, rgba(139, 111, 71, 0.7) 0%, rgba(160, 130, 109, 0.7) 100%),
                              url('data:{mime_type};base64,{img_data}');"""
    else:
        # Fallback to warm brown gradient if image not found
        background_image_css = "background: linear-gradient(135deg, #8B6F47 0%, #A0826D 100%);"
    
    # Custom CSS for beautiful styling - use .format() to avoid f-string issues
    css_template = """
    <style>
    /* Main page background - warm tan/brown */
    .main {{
        background-color: #F5E6D3;
    }}
    
    /* Main container background */
    .block-container {{
        background-color: #F5E6D3;
        padding-top: 2rem;
    }}
    
    /* Main styling */
    .main-header {{
        {background_image_css}
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        position: relative;
    }}
    .main-header h1 {{
        font-size: 3.5rem;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }}
    .main-header p {{
        font-size: 1.3rem;
        margin-top: 0.5rem;
        opacity: 0.95;
    }}
    
    /* Query input styling - warm tan */
    .stTextInput>div>div>input {{
        background-color: #FFFFFF;
        border: 2px solid #D4C4A8;
        border-radius: 10px;
        padding: 0.75rem;
        font-size: 1.1rem;
    }}
    .stTextInput>div>div>input:focus {{
        border-color: #8B6F47;
        box-shadow: 0 0 0 3px rgba(139, 111, 71, 0.1);
    }}
    
    /* Button styling - warm brown */
    .stButton>button {{
        background: linear-gradient(135deg, #8B6F47 0%, #A0826D 100%);
        color: white;
        font-weight: bold;
        border-radius: 10px;
        border: none;
        padding: 0.75rem 2rem;
        font-size: 1.1rem;
        transition: all 0.3s;
        box-shadow: 0 4px 15px rgba(139, 111, 71, 0.4);
    }}
    .stButton>button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(139, 111, 71, 0.6);
    }}
    
    /* Answer card - warm tan gradient */
    .answer-card {{
        background: linear-gradient(135deg, #F7EDD4 0%, #E8D5B7 100%);
        padding: 2rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        border-left: 5px solid #8B6F47;
    }}
    
    /* Source card - warm cream/tan */
    .source-card {{
        background: #FDF8F0;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1.5rem 0;
        box-shadow: 0 3px 10px rgba(0,0,0,0.08);
        border: 1px solid #E8D5B7;
        transition: all 0.3s;
    }}
    .source-card:hover {{
        box-shadow: 0 5px 15px rgba(139, 111, 71, 0.2);
        transform: translateY(-2px);
        background: #F9F1E6;
    }}
    
    /* Divider styling - warm brown */
    hr {{
        border: none;
        border-top: 2px solid #D4C4A8;
        margin: 1.5rem 0;
    }}
    
    /* Badge styling */
    .badge {{
        display: inline-block;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
        margin: 0.25rem;
    }}
    .badge-source {{
        background: linear-gradient(135deg, #8B6F47 0%, #A0826D 100%);
        color: white;
    }}
    .badge-score {{
        background: linear-gradient(135deg, #B8935F 0%, #D4A574 100%);
        color: white;
    }}
    
    /* Example query section - warm tan */
    div[data-testid="stContainer"]:has(> div > div > h4) {{
        background: linear-gradient(135deg, #FDF8F0 0%, #F7EDD4 100%);
        padding: 1.25rem;
        border-radius: 10px;
        margin: 0.75rem 0;
        border: 1px solid #E8D5B7;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }}
    
    div[data-testid="stContainer"]:has(> div > div > h4):hover {{
        border-color: #8B6F47;
        box-shadow: 0 4px 12px rgba(139, 111, 71, 0.15);
    }}
    
    /* Search button styling - warm brown */
    div[data-testid="stForm"] button[type="submit"] {{
        background: linear-gradient(135deg, #8B6F47 0%, #A0826D 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-size: 1.1rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(139, 111, 71, 0.3);
        width: 100%;
    }}
    
    div[data-testid="stForm"] button[type="submit"]:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(139, 111, 71, 0.4);
        background: linear-gradient(135deg, #A0826D 0%, #8B6F47 100%);
    }}
    
    div[data-testid="stForm"] button[type="submit"]:active {{
        transform: translateY(0);
        box-shadow: 0 2px 10px rgba(139, 111, 71, 0.3);
    }}
    
    /* Sidebar styling - warm tan */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #F7EDD4 0%, #E8D5B7 100%);
    }}
    
    .sidebar .sidebar-content {{
        background: linear-gradient(180deg, #F7EDD4 0%, #E8D5B7 100%);
    }}
    
    /* Sidebar text and headings */
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {{
        color: #8B6F47;
    }}
    
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] div {{
        color: #5C4738;
    }}
    
    /* Sidebar selectbox */
    section[data-testid="stSidebar"] [data-baseweb="select"] {{
        background-color: #FFFFFF;
        border: 1px solid #D4C4A8;
        border-radius: 6px;
    }}
    
    /* Sidebar slider */
    section[data-testid="stSidebar"] [data-baseweb="slider"] {{
        background-color: #E8D5B7;
    }}
    
    section[data-testid="stSidebar"] .stSlider {{
        background-color: #FDF8F0;
    }}
    
    /* Sidebar info boxes */
    section[data-testid="stSidebar"] .stInfo {{
        background-color: #F9F1E6;
        border-left: 4px solid #8B6F47;
        border-radius: 6px;
    }}
    
    /* Sidebar dividers */
    section[data-testid="stSidebar"] hr {{
        border-top: 2px solid #D4C4A8;
        margin: 1rem 0;
    }}
    
    /* Sidebar markdown content */
    section[data-testid="stSidebar"] .stMarkdown {{
        color: #5C4738;
    }}
    
    section[data-testid="stSidebar"] .stMarkdown strong {{
        color: #8B6F47;
    }}
    
    /* Sidebar labels */
    section[data-testid="stSidebar"] label {{
        color: #8B6F47;
        font-weight: 600;
    }}
    
    /* Sidebar toggle button styling - warm brown */
    button[title="Close sidebar"] {{
        background-color: #8B6F47 !important;
        color: white !important;
    }}
    
    button[title="Close sidebar"]:hover {{
        background-color: #A0826D !important;
    }}
    
    /* Hide Streamlit branding but keep sidebar toggle visible */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    /* Show header to keep sidebar toggle button visible */
    header {{visibility: visible !important;}}
    
    /* Style the header bar background - warm brown/tan to match theme */
    [data-testid="stHeader"],
    header[data-testid="stHeader"],
    .stHeader {{
        background: linear-gradient(135deg, #8B6F47 0%, #A0826D 100%) !important;
        border-bottom: 2px solid #6B5637 !important;
        visibility: visible !important;
        display: block !important;
    }}
    
    /* Style the sidebar toggle button - make it more visible - warm brown */
    button[kind="header"],
    button[data-testid="baseButton-header"],
    [data-testid="stHeader"] button {{
        background-color: rgba(255, 255, 255, 0.2) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
        border-radius: 8px !important;
        padding: 0.5rem !important;
        margin: 0.5rem !important;
        transition: all 0.3s !important;
    }}
    
    [data-testid="stHeader"] button:hover {{
        background-color: rgba(255, 255, 255, 0.3) !important;
        border-color: rgba(255, 255, 255, 0.5) !important;
    }}
    
    /* Style deploy button if present */
    [data-testid="stHeader"] [data-testid="stDecoration"],
    [data-testid="stHeader"] [data-testid="baseButton-header"] {{
        background-color: rgba(255, 255, 255, 0.2) !important;
        color: white !important;
    }}
    
    /* Streamlit native elements - match warm theme */
    [data-testid="stExpander"] {{
        background-color: #FDF8F0;
        border: 1px solid #E8D5B7;
        border-radius: 8px;
    }}
    
    [data-baseweb="base-input"] {{
        background-color: #FFFFFF;
    }}
    
    /* Metric cards - warm tan */
    [data-testid="stMetricValue"] {{
        color: #8B6F47;
    }}
    
    /* Info boxes - warm theme */
    .stInfo {{
        background-color: #F9F1E6;
        border-left: 4px solid #8B6F47;
    }}
    
    /* Selectbox and other inputs */
    [data-baseweb="select"] {{
        background-color: #FFFFFF;
    }}
    
    /* Slider */
    [data-baseweb="slider"] {{
        background-color: #E8D5B7;
    }}
    </style>
    """
    
    css_content = css_template.format(background_image_css=background_image_css)
    st.markdown(css_content, unsafe_allow_html=True)
    
    # Header Section
    st.markdown("""
    <div class="main-header">
        <h1>Personal Recipe Assistant</h1>
        <p>Powered by RAG • Your Cooking Companion</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙️ Configuration")
        st.markdown("---")
        
        retrieval_method = st.selectbox(
            "**Retrieval Method**",
            ["hybrid", "bm25", "embedding"],
            index=0,
            help="Hybrid combines keyword and semantic search for best results"
        )
        
        top_k = st.slider(
            "**Recipes to Retrieve**",
            min_value=1,
            max_value=10,
            value=config['retrieval']['top_k'],
            help="Number of recipes to consider"
        )
        
        st.markdown("---")
        st.markdown("### How It Works")
        st.markdown("""
        This assistant uses **RAG** to answer your cooking questions:
        
        1. 🔍 **Retrieves** relevant recipes from multiple sources
        2. 📝 **Augments** prompts with retrieved recipe context
        3. ✨ **Generates** accurate and grounded responses
        
        All answers come **only** from our datasets!
        """)
        
        st.markdown("---")
        st.markdown("### Tips")
        st.info("💬 Be specific in your questions for better results")
        st.info("📖 Check sources to verify information")
    
    # Initialize session state first
    if 'query' not in st.session_state:
        st.session_state.query = ''
    if 'auto_search' not in st.session_state:
        st.session_state.auto_search = False
    
    # Main Content Area - Load pipeline
    pipeline_loaded = False
    pipeline = None
    try:
        with st.spinner("🔄 Loading recipe database..."):
            pipeline = load_pipeline(retrieval_method)
        pipeline_loaded = True
    except Exception as e:
        st.error(f"❌ **Error Loading Pipeline**")
        st.error(str(e))
        st.info("""
        **Setup Required:**
        1. Set `OPENAI_API_KEY` in `.env`
        2. Run: `python src/data_processing/preprocess.py`
        3. Run: `python scripts/build_indices_subset.py`
        """)
    
    # Display metrics side by side
    if pipeline_loaded:
        metric_col1, metric_col2 = st.columns(2)
        with metric_col1:
            st.metric("Recipes", "10,000+")
        with metric_col2:
            st.metric("Method", retrieval_method.upper())
    
    st.markdown("---")
    
    # Example Queries Section - Better organized
    st.markdown("### Try These Questions")
    st.markdown("*Click on any question below to get started*")
    
    example_queries = [
        {
            "title": "🥚 Ingredient-Based Search",
            "query": "What can I cook with eggs and tomatoes?",
            "description": "Find recipes using specific ingredients"
        },
        {
            "title": "🍝 Recipe Instructions",
            "query": "How do I make pasta?",
            "description": "Get step-by-step cooking instructions"
        },
        {
            "title": "🍰 Ingredient List",
            "query": "What ingredients do I need for chocolate cake?",
            "description": "See what you need to buy"
        },
        {
            "title": "🍗 Dish Combination",
            "query": "Give me a recipe with chicken and rice",
            "description": "Find dishes with multiple ingredients"
        }
    ]
    
    # Display in a 2x2 grid with styled cards
    col1, col2 = st.columns(2)
    
    with col1:
        for i in range(0, len(example_queries), 2):
            example = example_queries[i]
            with st.container():
                st.markdown(f"**{example['title']}**")
                st.markdown(f"*{example['description']}*")
                if st.button(example['query'], key=f"example_{i}", use_container_width=True):
                    st.session_state.query = example['query']
                    st.session_state.auto_search = True
                    st.rerun()
    
    with col2:
        for i in range(1, len(example_queries), 2):
            example = example_queries[i]
            with st.container():
                st.markdown(f"**{example['title']}**")
                st.markdown(f"*{example['description']}*")
                if st.button(example['query'], key=f"example_{i}", use_container_width=True):
                    st.session_state.query = example['query']
                    st.session_state.auto_search = True
                    st.rerun()
    
    st.markdown("---")
    
    # Query Input Section
    st.markdown("### Ask Your Question")
    
    # Use a form to allow Enter key submission
    with st.form(key="search_form", clear_on_submit=False):
        # Get current query from session state
        current_query = st.session_state.get('query', '')
        query = st.text_input(
            "Enter your cooking question",
            value=current_query,
            placeholder="e.g., What can I cook with eggs and tomatoes?",
            label_visibility="collapsed"
        )
        
        # Center the search button with better spacing
        st.markdown("<br>", unsafe_allow_html=True)  # Add some spacing
        search_col1, search_col2, search_col3 = st.columns([1, 2, 1])
        with search_col2:
            search_submitted = st.form_submit_button(
                "Search Recipes", 
                type="primary", 
                use_container_width=True
            )
        
        # Update session state if query changed
        if query != current_query:
            st.session_state.query = query
        
        # If form is submitted (either button click or Enter key), trigger search
        if search_submitted:
            st.session_state.query = query  # Ensure latest query is saved
            st.session_state.auto_search = False  # Reset auto_search when manually submitting
            st.session_state.form_submitted = True  # Flag to trigger search
    
    # Process Query
    auto_search = st.session_state.get('auto_search', False)
    form_submitted = st.session_state.get('form_submitted', False)
    should_search = form_submitted or (query and auto_search and pipeline_loaded)
    
    # Reset form_submitted flag after processing
    if form_submitted:
        st.session_state.form_submitted = False
    
    if should_search and query and pipeline_loaded:
        # Reset auto_search after processing
        if auto_search:
            st.session_state.auto_search = False
        
        with st.spinner("🔍 Searching recipes and generating answer..."):
                try:
                    result = pipeline.query(query, top_k=top_k)
                    
                    st.markdown("---")
                    
                    # Answer Section
                    st.markdown("### 💬 Answer")
                    st.markdown(f'<div class="answer-card">{result["response"]}</div>', unsafe_allow_html=True)
                    
                    # Sources Section
                    if result['sources']:
                        st.markdown("---")
                        st.markdown("### 📖 Recipe Sources")
                        st.markdown(f"*Found **{len(result['sources'])}** relevant recipes from your dataset*")
                        
                        # Display sources in a grid
                        for i, source in enumerate(result['sources'], 1):
                            # Add divider between recipes (except before first one)
                            if i > 1:
                                st.markdown("---")
                            
                            # Build the card content
                            source_name = source.get('source', 'Unknown')
                            score = source['score']
                            ingredients = source['ingredients']
                            if isinstance(ingredients, str):
                                ingredients_text = ingredients
                            else:
                                ingredients_text = ', '.join(ingredients) if isinstance(ingredients, list) else str(ingredients)
                            
                            # Create card HTML
                            card_html = f"""
                            <div class="source-card">
                                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                                    <h4 style="margin: 0;">🍽️ {i}. {source['title']}</h4>
                                    <div>
                                        <span class="badge badge-source">📚 {source_name}</span>
                                        <span class="badge badge-score">⭐ {score:.3f}</span>
                                    </div>
                                </div>
                                <p><strong>🥘 Ingredients:</strong><br><em>{ingredients_text}</em></p>
                            </div>
                            """
                            st.markdown(card_html, unsafe_allow_html=True)
                            
                            # Instructions preview (outside the card HTML to use Streamlit expander)
                            if 'instructions' in source and source['instructions']:
                                with st.expander("📝 View Instructions"):
                                    instructions = source['instructions']
                                    if len(str(instructions)) > 500:
                                        st.markdown(f"*{instructions[:500]}...*")
                                    else:
                                        st.markdown(f"*{instructions}*")
                    
                    # Metadata Section
                    st.markdown("---")
                    with st.expander("📊 Query Information", expanded=False):
                        meta_col1, meta_col2, meta_col3 = st.columns(3)
                        with meta_col1:
                            st.metric("🔍 Method", result['retrieval_method'].upper())
                        with meta_col2:
                            st.metric("📚 Retrieved", result['num_retrieved'])
                        with meta_col3:
                            st.metric("💬 Query Length", len(query))
                
                except Exception as e:
                    st.error(f"❌ **Error Processing Query**")
                    st.error(str(e))
                    with st.expander("🔍 Error Details"):
                        st.exception(e)
    
    # Handle case where query exists but pipeline not loaded
    if query and not pipeline_loaded and not should_search:
        st.warning("⚠️ Please wait for the pipeline to load, or check the error message above.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #8B6F47; padding: 2rem;'>
        <p style='font-size: 1.1rem; margin-bottom: 0.5rem;'>
            <strong>💬 Ask any sort of recipe questions you like!</strong>
        </p>
        <p style='font-size: 0.9rem;'>
            All recipes are from your uploaded dataset • Sources are provided for verification
        </p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
