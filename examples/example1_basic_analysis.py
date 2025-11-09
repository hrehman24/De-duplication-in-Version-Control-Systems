

from mine_commits import ProjectAnalyzer
import json


def main():    
    print("="*70)
    print("Developer De-duplication - Example Analysis")
    print("="*70)
    
    # Configure your project
    REPO_URL = 'https://github.com/nodejs/node'
    REPO_NAME = 'nodejs-node'
    THRESHOLD = 0.90  # High threshold + requires 2+ conditions for better precision
    
    print(f"\nProject: {REPO_NAME}")
    print(f"Repository: {REPO_URL}")
    print(f"Threshold: {THRESHOLD}\n")
    
    # Create analyzer
    analyzer = ProjectAnalyzer(
        repo_url=REPO_URL,
        repo_name=REPO_NAME,
        threshold=THRESHOLD
    )
    
    # Run complete analysis
    print("Starting analysis...\n")
    success = analyzer.run_analysis()
    
    if success:
        print("\n" + "="*70)
        print("Analysis Complete!")
        print("="*70)
        
        # Print summary
        stats = analyzer.project_stats
        print(f"\nProject Statistics:")
        print(f"  Total commit records: {stats.get('total_commit_records', 'N/A')}")
        print(f"  Unique developers: {stats.get('unique_developer_records', 'N/A')}")
        print(f"  Duplicate pairs found: {stats.get('duplicate_pairs_found', 'N/A')}")
        
        print(f"\nNext steps:")
        print(f"1. Review the duplicate pairs in: output/{REPO_NAME}_duplicates.json")
        print(f"2. Run: python evaluate_duplicates.py output/{REPO_NAME}_duplicates.json")
        print(f"3. Evaluate 500-1000 pairs to determine TP and FP counts")
        print(f"4. Analyze results and document findings")
    else:
        print("\nAnalysis failed. Check error messages above.")


if __name__ == '__main__':
    main()
