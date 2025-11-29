"""
LLM-based response generator using GPT-4o-mini.
"""

import os
from typing import List, Dict, Any
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class RecipeGenerator:
    """Generates responses using GPT-4o-mini."""
    
    def __init__(
        self,
        model: str = "gpt-4o-mini",
        temperature: float = 0.3,
        max_tokens: int = 1000
    ):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def _format_context(self, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved chunks into context."""
        context_parts = []
        
        for i, result in enumerate(retrieved_chunks, 1):
            chunk = result['chunk']
            context_parts.append(
                f"Recipe {i}: {chunk['title']}\n"
                f"Ingredients: {chunk['ingredients']}\n"
                f"Instructions: {chunk['instructions']}\n"
            )
        
        return "\n".join(context_parts)
    
    def _create_prompt(self, query: str, context: str) -> str:
        """Create prompt for the LLM."""
        prompt = f"""You are a helpful cooking assistant. Answer the user's question based ONLY on the following recipe information from the provided dataset.

IMPORTANT: You must ONLY use information from the recipes provided below. Do not use any information from your training data or general knowledge.

Available Recipes:
{context}

User Question: {query}

Please provide a helpful answer that:
1. Directly addresses the user's question using ONLY the recipes provided above
2. References specific recipes from the provided context (e.g., "Recipe 1", "Recipe 2")
3. Lists relevant ingredients and steps ONLY from the provided recipes
4. Is clear, concise, and user-friendly
5. If the recipes contain ingredients similar to what the user asked for (e.g., "egg" vs "eggs", "tomato" vs "tomatoes"), use those recipes
6. If the provided recipes don't fully answer the question, try to provide partial information from what is available, or suggest similar recipes that might help

Answer:"""
        return prompt
    
    def generate(
        self,
        query: str,
        retrieved_chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generate response from query and retrieved chunks."""
        if not retrieved_chunks:
            return {
                'response': "I couldn't find any relevant recipes for your query. Please try rephrasing your question or check if the ingredients are spelled correctly.",
                'sources': []
            }
        
        # Format context
        context = self._format_context(retrieved_chunks)
        
        # Create prompt
        prompt = self._create_prompt(query, context)
        
        # Generate response
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful cooking assistant that provides accurate recipe information based ONLY on the verified sources provided in the user's message. Do not use any information from your training data - only use the recipes explicitly provided."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            generated_text = response.choices[0].message.content
            
            # Extract sources
            sources = [
                {
                    'title': chunk['chunk']['title'],
                    'ingredients': chunk['chunk']['ingredients'],
                    'source': chunk['chunk'].get('source', 'Unknown'),
                    'score': chunk['score']
                }
                for chunk in retrieved_chunks
            ]
            
            return {
                'response': generated_text,
                'sources': sources,
                'retrieved_chunks': retrieved_chunks
            }
        
        except Exception as e:
            return {
                'response': f"I encountered an error while generating a response: {str(e)}",
                'sources': [],
                'error': str(e)
            }

