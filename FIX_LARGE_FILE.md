# Fix: Remove Large File from Git History

## Problem
The file `embedding_retriever_embeddings.npy` (1.2GB) is in Git history, blocking push.

## Quick Fix (Recommended)

Since only 2 commits are ahead of origin/main, we can reset and recommit:

```bash
# 1. Save your current changes
git stash

# 2. Reset to origin/main (last pushed commit)
git reset --hard origin/main

# 3. Create commits without the large file
# (You'll need to rebuild indices, but that's fine since .gitignore will exclude them)

# OR - Better: Just don't commit the large files
# The .gitignore is already set up correctly
```

## Better Solution: Use git filter-repo

1. Install: `pip install git-filter-repo`

2. Remove file from all history:
```bash
git filter-repo --path data/indices/embedding_retriever_embeddings.npy --invert-paths
```

3. Force push:
```bash
git push origin main --force
```

⚠️ **Warning**: Force push rewrites history. Make sure you're the only one working on this branch!

## Alternative: Start Fresh Branch

If the above seems complicated:

```bash
# Create new branch from origin/main
git checkout -b main-clean origin/main

# Copy your code changes (but not data files)
# Commit code changes
git add src/ scripts/ *.md *.yaml
git commit -m "Code changes without large files"

# Push new branch
git push origin main-clean:main --force
```

