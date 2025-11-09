import os
import subprocess
import sys

def main():
    repo_url = 'https://github.com/nodejs/node'
    repo_path = 'data/nodejs-node'
    
    print("=" * 70)
    print("Cloning Node.js Repository")
    print("=" * 70)
    print(f"\nURL: {repo_url}")
    print(f"Destination: {repo_path}")
    print(f"\nThis will download the full repository history (~1GB)")
    print("This may take 5-15 minutes depending on your connection...\n")
    
    # Check if path exists
    if os.path.exists(repo_path):
        response = input(f"{repo_path} already exists. Delete it first? (y/n): ").strip().lower()
        if response == 'y':
            print("Removing existing directory...")
            import shutil
            shutil.rmtree(repo_path)
            print("✓ Removed")
        else:
            print("Keeping existing directory. Skipping clone.")
            return True
    
    # Create data directory if needed
    os.makedirs('data', exist_ok=True)
    
    # Clone the repository
    print(f"\nCloning (this may take a while)...")
    print("-" * 70)
    
    try:
        cmd = ['git', 'clone', repo_url, repo_path]
        result = subprocess.run(cmd, timeout=1200)  # 20 minute timeout
        
        if result.returncode == 0:
            print("-" * 70)
            print(f"\n✓ Clone successful!")
            
            # Count commits
            print(f"\nVerifying repository...")
            cmd = ['git', '-C', repo_path, 'rev-list', '--count', 'HEAD']
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                commit_count = result.stdout.strip()
                print(f"✓ Total commits: {commit_count}")
            
            # Mine sample developers
            print(f"\nSample developers:")
            cmd = ['git', '-C', repo_path, 'log', '--format=%aN%x00%aE%x00', '--reverse']
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60, encoding='utf-8', errors='ignore')
                if result.returncode == 0:
                    pairs = result.stdout.strip().split('\x00')
                    developers = set()
                    for i in range(0, len(pairs)-1, 2):
                        name = pairs[i].strip()
                        email = pairs[i+1].strip()
                        if name and email:
                            developers.add((name, email))
                    
                    for name, email in list(developers)[:10]:
                        print(f"  • {name} <{email}>")
                    
                    print(f"\n✓ Total unique developers: {len(developers)}")
            except Exception as e:
                print(f"  (Could not list sample developers: {e})")
                print(f"  But the repository is cloned and ready!")
            
            return True
        else:
            print("-" * 70)
            print(f"\n✗ Clone failed!")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"\n✗ Clone timed out (exceeded 20 minutes)")
        return False
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return False


if __name__ == '__main__':
    success = main()
    
    if success:
        print("\n" + "=" * 70)
        print("READY FOR ANALYSIS")
        print("=" * 70)
        print("\nNext step: python examples/example1_basic_analysis.py")
    else:
        print("\n" + "=" * 70)
        print("CLONE FAILED")
        print("=" * 70)
        print("\nCheck your internet connection and try again")
        sys.exit(1)
