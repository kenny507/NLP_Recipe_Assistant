# Removing Large File from Git History

## The Problem
The file `data/indices/embedding_retriever_embeddings.npy` (1.2GB) is still in Git history, preventing push.

## Solutions

### Option 1: Use BFG Repo-Cleaner (Recommended - Easiest)
1. Download BFG: https://rtyley.github.io/bfg-repo-cleaner/
2. Run:
   ```bash
   java -jar bfg.jar --delete-files embedding_retriever_embeddings.npy
   git reflog expire --expire=now --all
   git gc --prune=now --aggressive
   ```

### Option 2: Reset and Recommit (Simplest - if only 2 commits have it)
If only recent commits have the large file:

```bash
# Reset to before the problematic commits
git reset --soft origin/main

# Recommit without the large file
git reset HEAD data/indices/embedding_retriever_embeddings.npy
git commit -m "Ran 200,000 chunks for more recipes and testing effect"
git commit -m "Remove large data files from repository"
git push origin main --force
```

### Option 3: Use git filter-repo (Best for clean history)
Install: `pip install git-filter-repo`

Then:
```bash
git filter-repo --path data/indices/embedding_retriever_embeddings.npy --invert-paths
git push origin main --force
```

**WARNING**: Force push will rewrite remote history. Make sure team is aware!

## Current Status
- Large file is in commits: fcb8e00, 9fc45b4
- File is already removed from current working tree
- .gitignore updated to prevent future issues

