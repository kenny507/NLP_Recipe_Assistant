"""
Evaluation script for the recipe assistant.
"""

import json
import yaml
from pathlib import Path
from src.rag.pipeline import RecipeRAGPipeline
from src.evaluation.metrics import evaluate_retrieval, check_response_correctness
from dotenv import load_dotenv

load_dotenv()


def main():
    """Run evaluation."""
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Load test queries
    queries_file = Path(config['evaluation']['test_queries_file'])
    if not queries_file.exists():
        print(f"Test queries file not found: {queries_file}")
        print("Creating sample test queries file...")
        
        # Create sample queries
        sample_queries = [
            {
                "query": "What can I cook with eggs and tomatoes?",
                "relevant_chunk_ids": []  # Would be filled with actual relevant IDs
            },
            {
                "query": "How do I make pasta?",
                "relevant_chunk_ids": []
            }
        ]
        
        queries_file.parent.mkdir(parents=True, exist_ok=True)
        with open(queries_file, 'w') as f:
            json.dump(sample_queries, f, indent=2)
        
        print(f"Created sample queries file at {queries_file}")
        print("Please edit this file with your test queries and relevant chunk IDs.")
        return
    
    with open(queries_file, 'r') as f:
        test_queries = json.load(f)
    
    print(f"Loaded {len(test_queries)} test queries")
    
    # Evaluate different retrieval methods
    methods = ["bm25", "embedding", "hybrid"]
    results = {}
    
    for method in methods:
        print(f"\n{'='*50}")
        print(f"Evaluating {method.upper()} retrieval")
        print(f"{'='*50}")
        
        try:
            pipeline = RecipeRAGPipeline(retrieval_method=method)
            
            # Evaluate retrieval
            retrieval_results = evaluate_retrieval(
                test_queries,
                pipeline.retriever,
                k_values=[1, 3, 5, 10]
            )
            
            results[method] = {
                'retrieval': retrieval_results
            }
            
            print(f"MRR: {retrieval_results['mrr']:.4f}")
            for k in [1, 3, 5, 10]:
                print(f"Recall@{k}: {retrieval_results['recall'][k]:.4f}")
                print(f"Precision@{k}: {retrieval_results['precision'][k]:.4f}")
            
            # Evaluate generation (sample a few queries)
            print(f"\nGenerating responses for sample queries...")
            generation_results = []
            for query_data in test_queries[:3]:  # Sample first 3
                result = pipeline.query(query_data['query'])
                correctness = check_response_correctness(
                    result['response'],
                    result['sources'],
                    query_data['query']
                )
                generation_results.append({
                    'query': query_data['query'],
                    'correctness': correctness
                })
            
            results[method]['generation'] = generation_results
        
        except Exception as e:
            print(f"Error evaluating {method}: {e}")
            results[method] = {'error': str(e)}
    
    # Save results
    results_file = Path("evaluation_results.json")
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n{'='*50}")
    print("Evaluation complete!")
    print(f"Results saved to {results_file}")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()

