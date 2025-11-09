# Developer De-duplication Project

This project implements developer de-duplication for open-source software repositories using the Bird heuristic and custom improved methods.

## 📋 Project Overview

The goal is to identify duplicate developer identities in Git commit data. When developers contribute to projects from different machines or with different Git configurations, the same person may appear as multiple records with different names/emails.

This project:
1. **Mines** commit data from GitHub repositories
2. **Applies** the Bird heuristic to identify potential duplicates
3. **Evaluates** results manually to measure accuracy
4. **Proposes** improved methods to increase accuracy
5. **Compares** results across different projects

## 🗂️ Project Structure

```
Project1/
├── examples/mine_commits.py              # Main mining and Bird heuristic implementation
├── improved_methods.py          # Alternative de-duplication methods
├── evaluate_duplicates.py       # Interactive evaluation tool
├── auto_evaluate.py             # evaluation tool auto
├── batch_evaluation.py          # Batch evaluation tool
├── clone_repo.py                # Clone repository tool
├── data/                        # Git repositories cloned here
├── output/                      # Analysis results saved here
└── examples/                    # Example usage scripts
```

## ⚙️ Prerequisites

- **Python 3.7+**
- **Git** (for cloning repositories and mining commits)

## 🚀 Quick Start

### Step 1: Prepare a Repository

Choose a GitHub project with **at least 1000 commits** and **1000 unique contributors**.

Good examples:
- https://github.com/nodejs/node
- https://github.com/python/cpython
- https://github.com/rust-lang/rust
- https://github.com/kubernetes/kubernetes
- https://github.com/tensorflow/tensorflow

### Step 2: Run the Mining and Analysis

```python
from mine_commits import ProjectAnalyzer

# Create analyzer for your project
analyzer = ProjectAnalyzer(
    repo_url='https://github.com/nodejs/node',
    repo_name='nodejs-node',
    threshold=0.75  # Adjust this to get 500-1000 pairs
)

# Run complete analysis
analyzer.run_analysis()
```

This will:
1. Clone the repository
2. Mine all commits
3. Apply Bird heuristic
4. Save results to `output/` directory

### Step 3: Evaluate Results

```bash
python evaluate_duplicates.py output/node_duplicates.json
```

Interactive options:
- **(y)** Mark as True Positive (same developer)
- **(n)** Mark as False Positive (different developers)
- **(s)** Skip
- **(j)** Jump to specific pair index
- **(q)** Save and quit

### Step 4: Try Improved Method

```python
from improved_methods import ImprovedDeDuplication
from mine_commits import ProjectAnalyzer

# Mine developers first
analyzer = ProjectAnalyzer(...)
analyzer.mine_developers()

# Try improved method
improved_duplicates = ImprovedDeDuplication.method_enhanced_bird(
    analyzer.developers,
    threshold=0.8
)

# Save for evaluation
import json
with open('output/improved_results.json', 'w') as f:
    json.dump(improved_duplicates, f, indent=2)
```

## 🔧 Configuration

### Adjusting Threshold

The similarity threshold affects how many pairs are detected:
- **Higher threshold (0.85-0.95):** Fewer pairs, higher precision, lower recall
- **Lower threshold (0.60-0.75):** More pairs, lower precision, higher recall

**Goal:** Find threshold that produces 500-1000 pairs for manual evaluation

```python
# Try different thresholds
for threshold in [0.65, 0.70, 0.75, 0.80, 0.85]:
    analyzer = ProjectAnalyzer(..., threshold=threshold)
    analyzer.mine_developers()
    analyzer.apply_bird_heuristic()
    print(f"Threshold {threshold}: {len(analyzer.duplicates)} pairs found")
```

## 📈 Output Files

After running analysis:

```
output/
├── {repo_name}_stats.json           # Project statistics
├── {repo_name}_duplicates.json      # Detected duplicate pairs
├── {repo_name}_duplicates_sample.json  # Random sample
└── {repo_name}_duplicates_evaluated.json  # With manual evaluation
```

### stats.json format:
```json
{
  "repository": "nodejs-node",
  "total_commit_records": 150000,
  "unique_developer_records": 3500,
  "duplicate_pairs_found": 650,
  "threshold": 0.75,
  "total_commits": 45000,
  "first_commit": "2009-09-08T...",
  "last_commit": "2024-10-30T..."
}
```

### duplicates.json format:
```json
[
  {
    "developer1": {
      "name": "John Smith",
      "email": "john.smith@example.com"
    },
    "developer2": {
      "name": "J. Smith",
      "email": "j.smith@example.com"
    },
    "conditions": [2, 4, 5],
    "is_true_positive": null,
    "notes": ""
  },
  ...
]
```

### Credit

A lot of help is taken from Ai to develop this code.