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
        prompt = f"""You are a helpful cooking assistant. Answer the user's question based on the following recipe information.

Available Recipes:
{context}

User Question: {query}

Please provide a helpful answer that:
1. Directly addresses the user's question
2. References specific recipes from the provided context
3. Lists relevant ingredients and steps when appropriate
4. Is clear, concise, and user-friendly
5. Includes citations to the recipes you reference (e.g., "Recipe 1", "Recipe 2")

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
                    {"role": "system", "content": "You are a helpful cooking assistant that provides accurate recipe information based on verified sources."},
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

