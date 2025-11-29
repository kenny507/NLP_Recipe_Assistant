"""
Evaluation metrics for retrieval and generation.
"""

from typing import List, Dict, Any, Set
import numpy as np


def mean_reciprocal_rank(relevant_indices: List[int], retrieved_indices: List[int]) -> float:
    """
    Calculate Mean Reciprocal Rank (MRR).
    
    Args:
        relevant_indices: List of indices of relevant items
        retrieved_indices: List of retrieved indices in order
    
    Returns:
        MRR score
    """
    if not relevant_indices:
        return 0.0
    
    relevant_set = set(relevant_indices)
    
    for rank, idx in enumerate(retrieved_indices, 1):
        if idx in relevant_set:
            return 1.0 / rank
    
    return 0.0


def recall_at_k(relevant_indices: List[int], retrieved_indices: List[int], k: int) -> float:
    """
    Calculate Recall@k.
    
    Args:
        relevant_indices: List of indices of relevant items
        retrieved_indices: List of retrieved indices in order
        k: Number of top results to consider
    
    Returns:
        Recall@k score
    """
    if not relevant_indices:
        return 0.0
    
    relevant_set = set(relevant_indices)
    retrieved_set = set(retrieved_indices[:k])
    
    intersection = relevant_set & retrieved_set
    return len(intersection) / len(relevant_set)


def precision_at_k(relevant_indices: List[int], retrieved_indices: List[int], k: int) -> float:
    """
    Calculate Precision@k.
    
    Args:
        relevant_indices: List of indices of relevant items
        retrieved_indices: List of retrieved indices in order
        k: Number of top results to consider
    
    Returns:
        Precision@k score
    """
    if k == 0:
        return 0.0
    
    relevant_set = set(relevant_indices)
    retrieved_set = set(retrieved_indices[:k])
    
    intersection = relevant_set & retrieved_set
    return len(intersection) / k


def evaluate_retrieval(
    queries: List[Dict[str, Any]],
    retriever,
    k_values: List[int] = [1, 3, 5, 10]
) -> Dict[str, Any]:
    """
    Evaluate retrieval performance.
    
    Args:
        queries: List of query dicts with 'query' and 'relevant_chunk_ids'
        retriever: Retriever object with retrieve() method
        k_values: List of k values for recall@k
    
    Returns:
        Dictionary of evaluation metrics
    """
    mrr_scores = []
    recall_scores = {k: [] for k in k_values}
    precision_scores = {k: [] for k in k_values}
    
    for query_data in queries:
        query = query_data['query']
        relevant_chunk_ids = set(query_data.get('relevant_chunk_ids', []))
        
        # Retrieve
        results = retriever.retrieve(query, top_k=max(k_values))
        retrieved_chunk_ids = [r['chunk']['chunk_id'] for r in results]
        
        # Convert to indices for metric calculation
        # For simplicity, we'll use chunk_ids directly
        relevant_list = list(relevant_chunk_ids)
        retrieved_list = retrieved_chunk_ids
        
        # Calculate MRR
        mrr = 0.0
        for rank, chunk_id in enumerate(retrieved_list, 1):
            if chunk_id in relevant_chunk_ids:
                mrr = 1.0 / rank
                break
        mrr_scores.append(mrr)
        
        # Calculate Recall@k and Precision@k
        for k in k_values:
            recall = recall_at_k(relevant_list, retrieved_list, k)
            precision = precision_at_k(relevant_list, retrieved_list, k)
            recall_scores[k].append(recall)
            precision_scores[k].append(precision)
    
    # Aggregate results
    results = {
        'mrr': np.mean(mrr_scores),
        'recall': {k: np.mean(scores) for k, scores in recall_scores.items()},
        'precision': {k: np.mean(scores) for k, scores in precision_scores.items()}
    }
    
    return results


def check_response_correctness(
    response: str,
    sources: List[Dict[str, Any]],
    query: str
) -> Dict[str, Any]:
    """
    Manually check if response is correct and supported by sources.
    
    This is a placeholder for manual evaluation.
    In practice, this would be done by human evaluators.
    
    Args:
        response: Generated response
        sources: List of source chunks
        query: Original query
    
    Returns:
        Dictionary with correctness metrics
    """
    # Placeholder metrics
    # In practice, these would be filled by human evaluators
    
    return {
        'is_supported': None,  # Whether response is supported by sources
        'is_relevant': None,   # Whether response is relevant to query
        'is_accurate': None,   # Whether information is accurate
        'has_citations': len(sources) > 0,
        'num_sources': len(sources)
    }

