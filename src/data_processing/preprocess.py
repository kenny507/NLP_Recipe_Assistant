"""
Data preprocessing and chunking for recipe datasets.
Handles cleaning, normalization, and chunking of recipe data.
"""

import json
import re
import os
import ast
from typing import List, Dict, Any
from pathlib import Path
import pandas as pd
from tqdm import tqdm


class RecipePreprocessor:
    """Preprocesses recipe data for indexing."""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        if not text or not isinstance(text, str):
            return ""
        
        # Lowercase
        text = text.lower()
        
        # Remove non-ASCII characters (keep essential punctuation)
        text = re.sub(r'[^\x00-\x7F]+', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-\']', ' ', text)
        
        return text.strip()
    
    def extract_recipe_info(self, recipe: Dict[str, Any]) -> Dict[str, Any]:
        """Extract and clean recipe information."""
        title = self.clean_text(recipe.get('title', ''))
        ingredients = recipe.get('ingredients', [])
        instructions = recipe.get('instructions', [])
        
        # Clean ingredients
        if isinstance(ingredients, str):
            ingredients = [ing.strip() for ing in ingredients.split(',')]
        elif isinstance(ingredients, list):
            ingredients = [self.clean_text(str(ing)) for ing in ingredients]
        
        # Clean instructions
        if isinstance(instructions, str):
            instructions = [inst.strip() for inst in instructions.split('.')]
        elif isinstance(instructions, list):
            instructions = [self.clean_text(str(inst)) for inst in instructions]
        
        # Combine into text
        ingredients_text = ', '.join([ing for ing in ingredients if ing])
        instructions_text = '. '.join([inst for inst in instructions if inst])
        
        return {
            'title': title,
            'ingredients': ingredients,
            'ingredients_text': ingredients_text,
            'instructions': instructions,
            'instructions_text': instructions_text,
            'full_text': f"{title}. Ingredients: {ingredients_text}. Instructions: {instructions_text}",
            'source': recipe.get('source', 'unknown'),
            'recipe_id': recipe.get('id', recipe.get('recipe_id', ''))
        }
    
    def chunk_recipe(self, recipe_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Chunk a recipe into smaller pieces."""
        chunks = []
        
        # Method 1: By recipe (one chunk per recipe)
        chunk = {
            'chunk_id': f"{recipe_info['recipe_id']}_0",
            'recipe_id': recipe_info['recipe_id'],
            'title': recipe_info['title'],
            'text': recipe_info['full_text'],
            'ingredients': recipe_info['ingredients_text'],
            'instructions': recipe_info['instructions_text'],
            'chunk_type': 'full_recipe',
            'source': recipe_info.get('source', 'unknown')
        }
        chunks.append(chunk)
        
        # Method 2: Split by instructions if too long
        if len(recipe_info['full_text']) > self.chunk_size:
            # Split instructions into chunks
            instructions = recipe_info['instructions']
            current_chunk = []
            current_length = len(recipe_info['title']) + len(recipe_info['ingredients_text'])
            chunk_idx = 1
            
            for inst in instructions:
                inst_length = len(inst)
                if current_length + inst_length > self.chunk_size and current_chunk:
                    # Save current chunk
                    chunk_text = f"{recipe_info['title']}. Ingredients: {recipe_info['ingredients_text']}. Instructions: {' '.join(current_chunk)}"
                    chunks.append({
                        'chunk_id': f"{recipe_info['recipe_id']}_{chunk_idx}",
                        'recipe_id': recipe_info['recipe_id'],
                        'title': recipe_info['title'],
                        'text': chunk_text,
                        'ingredients': recipe_info['ingredients_text'],
                        'instructions': ' '.join(current_chunk),
                        'chunk_type': 'instruction_segment',
                        'source': recipe_info.get('source', 'unknown')
                    })
                    current_chunk = []
                    current_length = len(recipe_info['title']) + len(recipe_info['ingredients_text'])
                    chunk_idx += 1
                
                current_chunk.append(inst)
                current_length += inst_length
            
            # Add remaining chunk
            if current_chunk:
                chunk_text = f"{recipe_info['title']}. Ingredients: {recipe_info['ingredients_text']}. Instructions: {' '.join(current_chunk)}"
                chunks.append({
                    'chunk_id': f"{recipe_info['recipe_id']}_{chunk_idx}",
                    'recipe_id': recipe_info['recipe_id'],
                    'title': recipe_info['title'],
                    'text': chunk_text,
                    'ingredients': recipe_info['ingredients_text'],
                    'instructions': ' '.join(current_chunk),
                    'chunk_type': 'instruction_segment',
                    'source': recipe_info.get('source', 'unknown')
                })
        
        return chunks
    
    def load_recipe_nlg(self, file_path: str) -> List[Dict[str, Any]]:
        """Load RecipeNLG dataset (JSONL or CSV format)."""
        # Try CSV first (common format)
        if file_path.endswith('.csv'):
            try:
                df = pd.read_csv(file_path)
                recipes = []
                for _, row in df.iterrows():
                    # Handle RecipeNLG CSV format: title, ingredients, directions
                    recipe = {
                        'id': str(row.get('Unnamed: 0', row.get('id', ''))),
                        'title': row.get('title', ''),
                        'ingredients': row.get('ingredients', ''),
                        'instructions': row.get('directions', row.get('instructions', '')),
                        'source': 'RecipeNLG'  # Always set to RecipeNLG for RecipeNLG datasets
                    }
                    # Parse JSON strings if needed
                    if isinstance(recipe['ingredients'], str) and recipe['ingredients'].startswith('['):
                        try:
                            recipe['ingredients'] = json.loads(recipe['ingredients'])
                        except:
                            pass
                    if isinstance(recipe['instructions'], str) and recipe['instructions'].startswith('['):
                        try:
                            recipe['instructions'] = json.loads(recipe['instructions'])
                        except:
                            pass
                    recipes.append(recipe)
                return recipes
            except Exception as e:
                print(f"Error loading as CSV, trying JSONL: {e}")
        
        # Try JSONL format
        recipes = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    recipe = json.loads(line)
                    # Always set source to RecipeNLG for RecipeNLG datasets
                    recipe['source'] = 'RecipeNLG'
                    recipes.append(recipe)
                except json.JSONDecodeError:
                    continue
        return recipes
    
    def _parse_list_field(self, value: Any) -> Any:
        """Parse a field that might be a string representation of a list."""
        if value is None or value == '':
            return []
        
        # If already a list, return as-is
        if isinstance(value, list):
            return value
        
        # If it's a string, try to parse it as a list
        if isinstance(value, str):
            value = value.strip()
            # Check if it looks like a list/dict string representation
            if (value.startswith('[') and value.endswith(']')) or \
               (value.startswith('{') and value.endswith('}')):
                try:
                    parsed = ast.literal_eval(value)
                    if isinstance(parsed, list):
                        return parsed
                    elif isinstance(parsed, set):
                        return list(parsed)
                except (ValueError, SyntaxError):
                    pass
            # If not a list string, split by comma (for simple comma-separated values)
            return [item.strip() for item in value.split(',') if item.strip()]
        
        return value
    
    def load_food_com(self, file_path: str) -> List[Dict[str, Any]]:
        """Load Food.com dataset (CSV format)."""
        # Try different encodings
        encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
        df = None
        for encoding in encodings:
            try:
                df = pd.read_csv(file_path, encoding=encoding)
                break
            except UnicodeDecodeError:
                continue
        
        if df is None:
            raise ValueError(f"Could not read {file_path} with any encoding")
        
        recipes = []
        file_path_lower = str(file_path).lower()
        
        # Determine default source based on filename
        default_source = 'Food.com'
        if 'allrecipes' in file_path_lower or 'all_recipes' in file_path_lower:
            default_source = 'AllRecipes'
        elif 'recipes_w_search_terms' in file_path_lower:
            default_source = 'Food.com'
        
        for idx, row in df.iterrows():
            # Use explicit source from row if present, otherwise use filename-based default
            source = row.get('source', default_source)
            
            # Final check: ensure source matches filename pattern
            if 'allrecipes' in file_path_lower or 'all_recipes' in file_path_lower:
                source = 'AllRecipes'
            elif 'recipes_w_search_terms' in file_path_lower:
                source = 'Food.com'
            # If filename doesn't match any pattern, use default from row or 'Food.com'
            elif source not in ['Food.com', 'AllRecipes']:
                source = default_source
            
            # Get ingredients and instructions, parsing list strings if needed
            ingredients_raw = row.get('ingredients', row.get('ingredient', ''))
            instructions_raw = row.get('steps', row.get('instructions', row.get('process', row.get('directions', ''))))
            
            recipe = {
                'id': str(row.get('id', idx)),
                'title': row.get('name', row.get('title', '')),
                'ingredients': self._parse_list_field(ingredients_raw),
                'instructions': self._parse_list_field(instructions_raw),
                'source': source
            }
            recipes.append(recipe)
        
        return recipes
    
    def load_epicurious(self, file_path: str) -> List[Dict[str, Any]]:
        """Load Epicurious dataset (JSON format)."""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        recipes = []
        if isinstance(data, list):
            recipes = data
        elif isinstance(data, dict) and 'recipes' in data:
            recipes = data['recipes']
        
        # Ensure source is set to Epicurious for all recipes
        for recipe in recipes:
            if 'source' not in recipe or not recipe.get('source'):
                recipe['source'] = 'Epicurious'
            # Override any existing source to ensure it's Epicurious
            recipe['source'] = 'Epicurious'
        
        return recipes
    
    def process_dataset(self, input_path: str, output_path: str, dataset_type: str = 'auto'):
        """Process a dataset and save chunks."""
        print(f"Processing dataset: {input_path}")
        
        # Detect dataset type
        if dataset_type == 'auto':
            filename_lower = input_path.lower()
            if 'recipe' in filename_lower and 'nlg' in filename_lower:
                dataset_type = 'recipe_nlg'
            elif 'allrecipes' in filename_lower or 'all_recipes' in filename_lower:
                dataset_type = 'food_com'  # AllRecipes uses similar format
            elif 'food.com' in filename_lower or 'food_com' in filename_lower or 'recipes_w_search_terms' in filename_lower:
                dataset_type = 'food_com'
            elif 'epicurious' in filename_lower:
                dataset_type = 'epicurious'
            elif filename_lower.endswith('.csv'):
                # Can't determine type - raise error instead of defaulting
                raise ValueError(
                    f"Cannot auto-detect dataset type for {input_path}. "
                    f"Please specify dataset_type explicitly. "
                    f"Expected filename patterns: *recipe*nlg*, *food.com*, *allrecipes*, *epicurious*"
                )
            else:
                # Can't determine type - raise error instead of defaulting
                raise ValueError(
                    f"Cannot auto-detect dataset type for {input_path}. "
                    f"Please specify dataset_type explicitly."
                )
        
        # Load data
        if dataset_type == 'recipe_nlg':
            recipes = self.load_recipe_nlg(input_path)
            # Ensure all recipes have RecipeNLG as source
            for recipe in recipes:
                recipe['source'] = 'RecipeNLG'
        elif dataset_type == 'food_com':
            recipes = self.load_food_com(input_path)
            # Source is determined by filename in load_food_com, so we don't override
        elif dataset_type == 'epicurious':
            recipes = self.load_epicurious(input_path)
            # Ensure all recipes have Epicurious as source
            for recipe in recipes:
                recipe['source'] = 'Epicurious'
        else:
            raise ValueError(f"Unknown dataset type: {dataset_type}")
        
        print(f"Loaded {len(recipes)} recipes")
        
        # Process recipes
        all_chunks = []
        for recipe in tqdm(recipes, desc="Processing recipes"):
            try:
                recipe_info = self.extract_recipe_info(recipe)
                if recipe_info['title'] and recipe_info['ingredients_text']:
                    chunks = self.chunk_recipe(recipe_info)
                    all_chunks.extend(chunks)
            except Exception as e:
                print(f"Error processing recipe: {e}")
                continue
        
        print(f"Generated {len(all_chunks)} chunks")
        
        # Save chunks
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(all_chunks, f, indent=2, ensure_ascii=False)
        
        print(f"Saved chunks to {output_path}")
        return all_chunks


def main():
    """Main preprocessing function."""
    import yaml
    from dotenv import load_dotenv
    
    load_dotenv()
    
    # Load config
    with open('config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    preprocessor = RecipePreprocessor(
        chunk_size=config['retrieval']['chunk_size'],
        chunk_overlap=config['retrieval']['chunk_overlap']
    )
    
    data_dir = Path(config['data']['raw_dir'])
    processed_dir = Path(config['data']['processed_dir'])
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    # Process each dataset
    datasets = {
        'RecipeNLG': 'recipe_nlg',
        'Food.com': 'food_com',
        'Epicurious': 'epicurious',
        'AllRecipes': 'food_com'  # AllRecipes uses similar format to Food.com
    }
    
    all_chunks = []
    for dataset_name, dataset_type in datasets.items():
        # Look for dataset files
        dataset_files = list(data_dir.glob(f"*{dataset_name.lower()}*"))
        if not dataset_files:
            dataset_files = list(data_dir.glob(f"*{dataset_name}*"))
        
        # Special case: also check for allrecipes/all_recipes variations
        if dataset_name == 'AllRecipes':
            alt_files = list(data_dir.glob("*allrecipes*"))
            alt_files.extend(list(data_dir.glob("*all_recipes*")))
            if alt_files:
                dataset_files = alt_files
        
        # Special case: also check for Food.com variations (recipes_w_search_terms, etc.)
        if dataset_name == 'Food.com':
            alt_files = list(data_dir.glob("*recipes_w_search_terms*"))
            alt_files.extend(list(data_dir.glob("*food.com*")))
            alt_files.extend(list(data_dir.glob("*food_com*")))
            if alt_files:
                dataset_files = alt_files
        
        for dataset_file in dataset_files:
            output_file = processed_dir / f"{dataset_name.lower()}_chunks.json"
            chunks = preprocessor.process_dataset(
                str(dataset_file),
                str(output_file),
                dataset_type
            )
            all_chunks.extend(chunks)
    
    # Save combined chunks
    combined_file = processed_dir / "all_chunks.json"
    with open(combined_file, 'w', encoding='utf-8') as f:
        json.dump(all_chunks, f, indent=2, ensure_ascii=False)
    
    print(f"\nTotal chunks created: {len(all_chunks)}")
    print(f"Combined chunks saved to {combined_file}")


if __name__ == "__main__":
    main()

