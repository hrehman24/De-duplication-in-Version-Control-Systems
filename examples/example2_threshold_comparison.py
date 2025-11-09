from mine_commits import ProjectAnalyzer, GitMiner


def main():
    print("="*70)
    print("Threshold Comparison Tool")
    print("="*70)
    
    REPO_URL = 'https://github.com/nodejs/node'
    REPO_NAME = 'nodejs-node'
    
    print(f"\nProject: {REPO_NAME}")
    print("Testing different thresholds...\n")
    
    # First, mine the developers (do this once)
    print("Mining commits...")
    developers = GitMiner.mine_commits(f'data/{REPO_NAME}')
    print(f"Mined {len(developers)} commit records\n")
    
    # Try different thresholds
    thresholds = [0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90]
    
    print("Threshold | Duplicates Found | Recommendation")
    print("-" * 70)
    
    for threshold in thresholds:
        analyzer = ProjectAnalyzer(REPO_URL, REPO_NAME, threshold=threshold)
        analyzer.developers = developers
        analyzer.apply_bird_heuristic()
        
        count = len(analyzer.duplicates)
        
        # Recommendation
        if 400 <= count <= 1200:
            recommendation = "✓ GOOD (500-1000 range)"
        elif count < 400:
            recommendation = "  Too few pairs (lower threshold)"
        else:
            recommendation = "  Too many pairs (raise threshold)"
        
        print(f"  {threshold:.2f}   |      {count:6d}        | {recommendation}")
    
    print("\n" + "="*70)
    print("Recommendation:")
    print("Choose a threshold that gives you 500-1000 pairs for manual evaluation")
    print("="*70)


if __name__ == '__main__':
    # First ensure repository is cloned
    from mine_commits import ProjectAnalyzer
    analyzer = ProjectAnalyzer('https://github.com/nodejs/node', 'nodejs-node')
    analyzer.clone_repository()
    
    # Then run comparison
    main()
