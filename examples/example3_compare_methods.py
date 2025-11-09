import json
from mine_commits import ProjectAnalyzer, BirdHeuristic
from improved_methods import ImprovedDeDuplication


def main():
    print("="*70)
    print("Method Comparison: Bird vs Improved Methods")
    print("="*70)
    
    REPO_URL = 'https://github.com/nodejs/node'
    REPO_NAME = 'nodejs-node'
    THRESHOLD = 0.75
    
    print(f"\nProject: {REPO_NAME}")
    print(f"Threshold: {THRESHOLD}\n")
    
    # Create analyzer and mine data
    print("Mining commits...")
    analyzer = ProjectAnalyzer(REPO_URL, REPO_NAME, threshold=THRESHOLD)
    
    if not analyzer.clone_repository():
        return
    
    analyzer.mine_developers()
    print(f"Mined {len(analyzer.developers)} commit records\n")
    
    # Method 1: Bird Heuristic
    print("Applying Bird Heuristic...")
    analyzer.apply_bird_heuristic()
    bird_duplicates = analyzer.duplicates
    print(f"  Found: {len(bird_duplicates)} duplicate pairs")
    
    # Method 2: Enhanced Bird
    print("\nApplying Enhanced Bird (with Jaro-Winkler)...")
    enhanced_duplicates = ImprovedDeDuplication.method_enhanced_bird(
        analyzer.developers,
        threshold=0.80
    )
    print(f"  Found: {len(enhanced_duplicates)} duplicate pairs")
    
    # Method 3: Fuzzy Phonetic
    print("\nApplying Fuzzy Phonetic Method...")
    fuzzy_duplicates = ImprovedDeDuplication.method_fuzzy_phonetic(
        analyzer.developers,
        threshold=0.85
    )
    print(f"  Found: {len(fuzzy_duplicates)} duplicate pairs")
    
    # Compare results
    print("\n" + "="*70)
    print("Comparison Summary")
    print("="*70)
    
    print(f"\nMethod                  | Duplicates Found | Threshold")
    print("-" * 70)
    print(f"Bird Heuristic          | {len(bird_duplicates):16d} | {THRESHOLD:.2f}")
    print(f"Enhanced Bird (JW)      | {len(enhanced_duplicates):16d} | 0.80")
    print(f"Fuzzy Phonetic          | {len(fuzzy_duplicates):16d} | 0.85")
    
    # Save results
    print("\n" + "="*70)
    print("Saving results for comparison...")
    print("="*70)
    
    import os
    os.makedirs('output', exist_ok=True)
    
    with open('output/bird_duplicates.json', 'w') as f:
        json.dump(bird_duplicates, f, indent=2)
    print("\nSaved Bird results to: output/bird_duplicates.json")
    
    with open('output/enhanced_bird_duplicates.json', 'w') as f:
        json.dump(enhanced_duplicates, f, indent=2)
    print("Saved Enhanced Bird results to: output/enhanced_bird_duplicates.json")
    
    with open('output/fuzzy_phonetic_duplicates.json', 'w') as f:
        json.dump(fuzzy_duplicates, f, indent=2)
    print("Saved Fuzzy Phonetic results to: output/fuzzy_phonetic_duplicates.json")
    
    # Overlap analysis
    print("\n" + "="*70)
    print("Overlap Analysis")
    print("="*70)
    
    # Convert to sets for comparison
    bird_set = set(
        (d['developer1']['name'], d['developer1']['email'], 
         d['developer2']['name'], d['developer2']['email'])
        for d in bird_duplicates
    )
    enhanced_set = set(
        (d['developer1']['name'], d['developer1']['email'],
         d['developer2']['name'], d['developer2']['email'])
        for d in enhanced_duplicates
    )
    fuzzy_set = set(
        (d['developer1']['name'], d['developer1']['email'],
         d['developer2']['name'], d['developer2']['email'])
        for d in fuzzy_duplicates
    )
    
    print(f"\nBird ∩ Enhanced: {len(bird_set & enhanced_set)} pairs found by both")
    print(f"Bird ∩ Fuzzy: {len(bird_set & fuzzy_set)} pairs found by both")
    print(f"Enhanced ∩ Fuzzy: {len(enhanced_set & fuzzy_set)} pairs found by both")
    
    print(f"\nBird only: {len(bird_set - enhanced_set - fuzzy_set)} pairs")
    print(f"Enhanced only: {len(enhanced_set - bird_set - fuzzy_set)} pairs")
    print(f"Fuzzy only: {len(fuzzy_set - bird_set - enhanced_set)} pairs")
    
    print("\n" + "="*70)
    print("Next steps:")
    print("1. Manually evaluate pairs from each method")
    print("2. Compare the accuracy (TP vs FP) of each method")
    print("3. Identify which method performs best for this project")
    print("="*70)


if __name__ == '__main__':
    main()
