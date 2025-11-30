"""Quick script to check which datasets will be processed."""
from pathlib import Path

data_dir = Path('data/raw')
processed_dir = Path('data/processed')

# Define what datasets preprocess.py looks for
datasets = {
    'RecipeNLG': 'recipe_nlg',
    'Food.com': 'food_com',
    'Epicurious': 'epicurious',
    'AllRecipes': 'food_com'
}

print("=" * 60)
print("DATASET PROCESSING CHECK")
print("=" * 60)

print("\n📁 Files in data/raw:")
csv_files = [f for f in data_dir.iterdir() if f.is_file() and f.suffix == '.csv']
for f in csv_files:
    print(f"  ✓ {f.name}")

print("\n🔍 What preprocess.py will process:\n")

all_found = True
for dataset_name, dataset_type in datasets.items():
    # Look for dataset files (same logic as preprocess.py)
    dataset_files = list(data_dir.glob(f"*{dataset_name.lower()}*"))
    if not dataset_files:
        dataset_files = list(data_dir.glob(f"*{dataset_name}*"))
    
    # Special case: AllRecipes
    if dataset_name == 'AllRecipes':
        alt_files = list(data_dir.glob("*allrecipes*"))
        alt_files.extend(list(data_dir.glob("*all_recipes*")))
        if alt_files:
            dataset_files = alt_files
    
    # Special case: Food.com
    if dataset_name == 'Food.com':
        alt_files = list(data_dir.glob("*recipes_w_search_terms*"))
        alt_files.extend(list(data_dir.glob("*food.com*")))
        alt_files.extend(list(data_dir.glob("*food_com*")))
        if alt_files:
            dataset_files = alt_files
    
    if dataset_files:
        print(f"  ✅ {dataset_name:15} → Found: {[f.name for f in dataset_files]}")
        print(f"     Type: {dataset_type}, Source: {dataset_name}")
    else:
        print(f"  ❌ {dataset_name:15} → Not found (will be skipped)")
        if dataset_name != 'Epicurious':  # Epicurious is optional
            all_found = False

print("\n" + "=" * 60)
if all_found:
    print("✅ All your datasets will be processed!")
else:
    print("⚠️  Some expected datasets not found (but that's okay)")
print("=" * 60)

