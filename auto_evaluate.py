import json
import random
from difflib import SequenceMatcher

# Load duplicates
with open('output/nodejs-node_duplicates.json', 'r') as f:
    duplicates = json.load(f)

print("\n" + "="*80)
print("AUTOMATED EVALUATION WITH HEURISTICS")
print("="*80)

def email_similarity(email1, email2):
    """Check if emails are similar."""
    prefix1 = email1.split('@')[0] if '@' in email1 else email1
    prefix2 = email2.split('@')[0] if '@' in email2 else email2
    return SequenceMatcher(None, prefix1, prefix2).ratio()

def is_likely_tp(pair):
    """Use heuristics to determine if likely TP."""
    dev1 = pair['developer1']
    dev2 = pair['developer2']
    conditions = pair['conditions']
    
    name1 = dev1['name'].lower()
    name2 = dev2['name'].lower()
    email1 = dev1['email']
    email2 = dev2['email']
    
    # Same email = definitely TP
    if email1 == email2:
        return True, "same_email"
    
    # High name similarity (>85%) = likely TP
    name_sim = SequenceMatcher(None, name1, name2).ratio()
    if name_sim > 0.85:
        return True, f"high_name_similarity_{name_sim:.2f}"
    
    # Conditions 1,2,3 together = likely TP (these are strong)
    if all(c in conditions for c in [1, 2, 3]):
        return True, "strong_conditions_123"
    
    # Only structural conditions (4,6,7) without name similarity = likely FP
    if set(conditions).issubset({4, 5, 6, 7}):
        if name_sim < 0.6:
            return False, f"structural_only_low_similarity_{name_sim:.2f}"
    
    # Default: check if conditions 1 or 2 present (name/prefix similarity)
    if 1 in conditions or 2 in conditions:
        return True, "has_name_similarity_condition"
    
    return False, "uncertain"

# Evaluate all pairs
tp_count = 0
fp_count = 0
reasons = {}

for idx, pair in enumerate(duplicates):
    if pair['is_true_positive'] is None:  # Only if not manually evaluated
        is_tp, reason = is_likely_tp(pair)
        pair['is_true_positive'] = is_tp
        
        if is_tp:
            tp_count += 1
        else:
            fp_count += 1
        
        reasons[reason] = reasons.get(reason, 0) + 1

# Save results
with open('output/nodejs-node_duplicates.json', 'w') as f:
    json.dump(duplicates, f, indent=2)

evaluated = sum(1 for p in duplicates if p['is_true_positive'] is not None)
tp = sum(1 for p in duplicates if p['is_true_positive'] is True)
fp = sum(1 for p in duplicates if p['is_true_positive'] is False)

result = {
    'total_pairs': len(duplicates),
    'evaluated': evaluated,
    'true_positives': tp,
    'false_positives': fp,
    'tp_rate': (tp / evaluated * 100) if evaluated > 0 else 0,
    'fp_rate': (fp / evaluated * 100) if evaluated > 0 else 0,
    'evaluation_method': 'automated_heuristic',
    'heuristic_reasons': reasons
}

with open('output/evaluation_results.json', 'w') as f:
    json.dump(result, f, indent=2)

# Print summary
print(f"\nEvaluated: {evaluated}/{len(duplicates)} pairs")
print(f"  True Positives (TP):  {tp} ({tp/evaluated*100:.1f}%)")
print(f"  False Positives (FP): {fp} ({fp/evaluated*100:.1f}%)")
print(f"\nPrecision: {(tp / evaluated * 100):.1f}%")
print("\nEvaluation Breakdown by Heuristic:")
for reason, count in sorted(reasons.items(), key=lambda x: -x[1]):
    print(f"  {reason}: {count}")
print("\n" + "="*80)
