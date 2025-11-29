"""
Command-line interface for the recipe assistant.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import argparse
from src.rag.pipeline import RecipeRAGPipeline


def main():
    """Main CLI application."""
    parser = argparse.ArgumentParser(description="Recipe Assistant with RAG")
    parser.add_argument(
        "--method",
        type=str,
        default="hybrid",
        choices=["bm25", "embedding", "hybrid"],
        help="Retrieval method to use"
    )
    parser.add_argument(
        "--query",
        type=str,
        help="Query to process"
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive mode"
    )
    
    args = parser.parse_args()
    
    # Initialize pipeline
    print(f"Initializing RAG pipeline with {args.method} retrieval...")
    try:
        pipeline = RecipeRAGPipeline(retrieval_method=args.method)
        print("Pipeline initialized successfully!")
    except Exception as e:
        print(f"Error initializing pipeline: {e}")
        return
    
    # Process single query
    if args.query:
        result = pipeline.query(args.query)
        print("\n" + pipeline.format_response(result))
        return
    
    # Interactive mode
    if args.interactive:
        print("\n" + "="*50)
        print("Recipe Assistant - Interactive Mode")
        print("Type 'quit' or 'exit' to stop")
        print("="*50 + "\n")
        
        while True:
            try:
                query = input("Enter your question: ").strip()
                
                if query.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye!")
                    break
                
                if not query:
                    continue
                
                print("\nProcessing your query...")
                result = pipeline.query(query)
                print("\n" + pipeline.format_response(result))
                print("\n" + "-"*50 + "\n")
            
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"Error: {e}\n")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

