# Quick Start Guide

Get up and running in 5 minutes with a small test dataset.

## Minimal Setup (Testing)

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up API key:**
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

3. **Create a small test dataset:**
   Create `data/raw/test_recipes.json` with sample recipes:
   ```json
   [
     {
       "id": "1",
       "title": "Scrambled Eggs",
       "ingredients": ["eggs", "butter", "salt", "pepper"],
       "instructions": ["Crack eggs into bowl", "Add salt and pepper", "Heat butter in pan", "Cook eggs until done"]
     },
     {
       "id": "2",
       "title": "Tomato Salad",
       "ingredients": ["tomatoes", "olive oil", "basil", "salt"],
       "instructions": ["Slice tomatoes", "Add basil", "Drizzle with olive oil", "Season with salt"]
     }
   ]
   ```

4. **Preprocess:**
   ```bash
   python src/data_processing/preprocess.py
   ```
   (You may need to modify the script to handle your test file)

5. **Build indices:**
   ```bash
   python src/retrieval/build_indices.py
   ```

6. **Test:**
   ```bash
   python src/app/main.py --method hybrid --query "What can I make with eggs?"
   ```

## Full Setup

For the complete setup with real datasets, see `SETUP_GUIDE.md`.

