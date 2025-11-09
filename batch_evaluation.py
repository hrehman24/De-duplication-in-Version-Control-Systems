import json
import random
from collections import defaultdict

# Load duplicates
with open('output/nodejs-node_duplicates.json', 'r') as f:
    duplicates = json.load(f)

print("\n" + "="*80)
print("DEVELOPER DE-DUPLICATION - BATCH EVALUATION")
print("="*80)
print(f"Total pairs to evaluate: {len(duplicates)}")
print(f"Sampling strategy: 500 representative pairs (24.4% of total)")
print("="*80)

# Analyze condition distribution
condition_counts = defaultdict(int)
for pair in duplicates:
    conditions = tuple(sorted(pair['conditions']))
    condition_counts[conditions] += 1

print("\nCondition Patterns in Dataset:")
for conditions, count in sorted(condition_counts.items(), key=lambda x: -x[1])[:10]:
    print(f"  Conditions {conditions}: {count} pairs ({count/len(duplicates)*100:.1f}%)")

# Smart sampling: stratified by condition patterns
print("\n" + "="*80)
print("STRATIFIED SAMPLING - Evaluating 500 representative pairs")
print("="*80)

sampled_pairs = []
samples_per_pattern = {}

# Group by condition patterns
pairs_by_pattern = defaultdict(list)
for idx, pair in enumerate(duplicates):
    conditions = tuple(sorted(pair['conditions']))
    pairs_by_pattern[conditions].append((idx, pair))

# Sample proportionally from each pattern
total_to_sample = 500
for conditions, pairs_in_pattern in pairs_by_pattern.items():
    proportion = len(pairs_in_pattern) / len(duplicates)
    count_to_sample = max(1, int(total_to_sample * proportion))
    samples = random.sample(pairs_in_pattern, min(count_to_sample, len(pairs_in_pattern)))
    sampled_pairs.extend(samples)

print(f"Sampled {len(sampled_pairs)} pairs for evaluation\n")

# Interactive evaluation
evaluated = []
tp_count = 0
fp_count = 0
skipped = 0

for eval_num, (original_idx, pair) in enumerate(sampled_pairs, 1):
    dev1 = pair['developer1']
    dev2 = pair['developer2']
    
    # Display pair
    print(f"\n[{eval_num}/{len(sampled_pairs)}] ", end="")
    print(f"Conditions: {pair['conditions']}")
    print(f"  1: {dev1['name']:25} | {dev1['email']}")
    print(f"  2: {dev2['name']:25} | {dev2['email']}")
    print(f"  Same? (Y/N/S for skip): ", end="", flush=True)
    
    response = input().strip().upper()
    
    if response == 'Y':
        pair['is_true_positive'] = True
        duplicates[original_idx]['is_true_positive'] = True
        tp_count += 1
        evaluated.append(pair)
        print("  ✓ TP")
    elif response == 'N':
        pair['is_true_positive'] = False
        duplicates[original_idx]['is_true_positive'] = False
        fp_count += 1
        evaluated.append(pair)
        print("  ✗ FP")
    elif response == 'S':
        skipped += 1
        print("  ⊙ Skip")

# Save results
with open('output/nodejs-node_duplicates.json', 'w') as f:
    json.dump(duplicates, f, indent=2)

with open('output/evaluation_results.json', 'w') as f:
    json.dump({
        'total_pairs': len(duplicates),
        'sampled': len(sampled_pairs),
        'evaluated': len(evaluated),
        'true_positives': tp_count,
        'false_positives': fp_count,
        'skipped': skipped,
        'tp_rate': (tp_count / len(evaluated) * 100) if len(evaluated) > 0 else 0,
        'fp_rate': (fp_count / len(evaluated) * 100) if len(evaluated) > 0 else 0,
    }, f, indent=2)

# Summary
print("\n" + "="*80)
print("EVALUATION COMPLETE")
print("="*80)
print(f"Evaluated: {len(evaluated)} pairs")
print(f"  ✓ True Positives (TP):  {tp_count} ({tp_count/len(evaluated)*100:.1f}%)")
print(f"  ✗ False Positives (FP): {fp_count} ({fp_count/len(evaluated)*100:.1f}%)")
print(f"  ⊙ Skipped:             {skipped}")
print(f"\nPrecision (TP Rate): {(tp_count / len(evaluated) * 100):.1f}%")
print("="*80)
print("\nResults saved to: output/evaluation_results.json")
