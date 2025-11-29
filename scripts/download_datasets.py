"""
Helper script to download recipe datasets.
Note: This is a placeholder. Actual download depends on dataset sources.
"""

import os
from pathlib import Path

def main():
    """Download datasets (placeholder)."""
    data_dir = Path("data/raw")
    data_dir.mkdir(parents=True, exist_ok=True)
    
    print("="*50)
    print("Dataset Download Helper")
    print("="*50)
    print("\nPlease download datasets manually:")
    print("\n1. RecipeNLG:")
    print("   - Kaggle: https://www.kaggle.com/datasets/paultimothymooney/recipe-nlg-dataset")
    print("   - Save to: data/raw/")
    print("\n2. Food.com:")
    print("   - Kaggle: https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions")
    print("   - Save to: data/raw/")
    print("\n3. Epicurious:")
    print("   - Search for Epicurious recipe dataset on Kaggle or GitHub")
    print("   - Save to: data/raw/")
    print("\nAfter downloading, run:")
    print("  python src/data_processing/preprocess.py")

if __name__ == "__main__":
    main()

