import os
import re
import json
import unicodedata
from typing import List, Tuple, Set, Dict
from dataclasses import dataclass, asdict
from collections import defaultdict
import subprocess


@dataclass
class Developer:
    """Represents a developer with name and email"""
    name: str
    email: str
    
    def __hash__(self):
        return hash((self.name, self.email))
    
    def __eq__(self, other):
        return self.name == other.name and self.email == other.email


class BirdHeuristic:
    """
    Implementation of Bird et al. heuristic for identifying duplicate developers
    """
    
    def __init__(self, threshold: float = 0.75):
        """
        Initialize Bird heuristic
        Args:
            threshold: Levenshtein similarity threshold (0-1)
        """
        self.threshold = threshold
    
    @staticmethod
    def remove_accents(text: str) -> str:
        """Remove accents from unicode string"""
        nfkd_form = unicodedata.normalize('NFKD', text)
        return ''.join([c for c in nfkd_form if not unicodedata.combining(c)])
    
    @staticmethod
    def preprocess_pair(name: str, email: str) -> Tuple[str, str, str, str]:
        """
        Preprocess name and email pair
        Returns: (normalized_name, normalized_email, firstname, lastname, prefix, domain)
        """
        # Remove accents and convert to lowercase
        name = BirdHeuristic.remove_accents(name).lower().strip()
        email = email.lower().strip()
        
        # Remove leading/trailing whitespace
        name = ' '.join(name.split())
        
        # Parse name (firstname and lastname)
        parts = name.split()
        if len(parts) >= 2:
            firstname = parts[0]
            lastname = parts[-1]
        elif len(parts) == 1:
            firstname = parts[0]
            lastname = ''
        else:
            firstname = ''
            lastname = ''
        
        # Parse email (prefix and domain)
        if '@' in email:
            prefix, domain = email.rsplit('@', 1)
        else:
            prefix = email
            domain = ''
        
        return name, email, firstname, lastname, prefix, domain
    
    @staticmethod
    def levenshtein_similarity(s1: str, s2: str) -> float:
        """
        Calculate Levenshtein similarity (0-1)
        """
        if not s1 or not s2:
            return 1.0 if s1 == s2 else 0.0
        
        # Calculate Levenshtein distance
        if len(s1) < len(s2):
            return BirdHeuristic.levenshtein_similarity(s2, s1)
        
        if len(s2) == 0:
            return 0.0
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                # j+1 instead of j since previous_row and current_row are one character longer
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        distance = previous_row[-1]
        max_len = len(s1)
        similarity = 1 - (distance / max_len)
        return max(0, min(1, similarity))
    
    def check_conditions(self, dev1: Tuple, dev2: Tuple) -> Tuple[bool, List[int]]:
        """
        Check Bird heuristic conditions
        Args:
            dev1: (name, email) tuple
            dev2: (name, email) tuple
        
        Returns:
            (is_duplicate, list of satisfied conditions)
        """
        name1, email1 = dev1
        name2, email2 = dev2
        
        # Preprocess
        norm_name1, norm_email1, fn1, ln1, prefix1, domain1 = self.preprocess_pair(name1, email1)
        norm_name2, norm_email2, fn2, ln2, prefix2, domain2 = self.preprocess_pair(name2, email2)
        
        satisfied = []
        
        # C1: sim(name1, name2) >= t
        if self.levenshtein_similarity(norm_name1, norm_name2) >= self.threshold:
            satisfied.append(1)
        
        # C2: sim(prefix1, prefix2) >= t
        if self.levenshtein_similarity(prefix1, prefix2) >= self.threshold:
            satisfied.append(2)
        
        # C3: sim(firstname1, firstname2) >= t AND sim(lastname1, lastname2) >= t
        if (self.levenshtein_similarity(fn1, fn2) >= self.threshold and 
            self.levenshtein_similarity(ln1, ln2) >= self.threshold):
            satisfied.append(3)
        
        # C4: prefix2 contains initial of firstname1 and entire lastname1
        if (prefix2.startswith(fn1[0] if fn1 else '') and ln1 in prefix2):
            satisfied.append(4)
        
        # C5: prefix2 contains initial of lastname1 and entire firstname1
        if (prefix2.startswith(ln1[0] if ln1 else '') and fn1 in prefix2):
            satisfied.append(5)
        
        # C6: prefix1 contains initial of firstname2 and entire lastname2
        if (prefix1.startswith(fn2[0] if fn2 else '') and ln2 in prefix1):
            satisfied.append(6)
        
        # C7: prefix1 contains initial of lastname2 and entire firstname2
        if (prefix1.startswith(ln2[0] if ln2 else '') and fn2 in prefix1):
            satisfied.append(7)
        
        is_duplicate = len(satisfied) > 0
        return is_duplicate, satisfied
    
    def find_duplicates(self, developers: List[Tuple[str, str]]) -> List[Dict]:
        """
        Find duplicate developers
        Args:
            developers: List of (name, email) tuples
        
        Returns:
            List of duplicate pairs with matching conditions
        """
        duplicates = []
        seen_pairs = set()
        
        # Remove actual duplicates
        unique_devs = list(set(developers))
        
        for i, dev1 in enumerate(unique_devs):
            for dev2 in unique_devs[i+1:]:
                pair_key = tuple(sorted([dev1, dev2]))
                if pair_key in seen_pairs:
                    continue
                
                seen_pairs.add(pair_key)
                is_dup, conditions = self.check_conditions(dev1, dev2)
                
                if is_dup:
                    duplicates.append({
                        'developer1': {'name': dev1[0], 'email': dev1[1]},
                        'developer2': {'name': dev2[0], 'email': dev2[1]},
                        'conditions': conditions,
                        'is_true_positive': None,  # To be filled during manual evaluation
                        'notes': ''
                    })
        
        return duplicates


class GitMiner:
    """Mine commit data from a Git repository"""
    
    @staticmethod
    def mine_commits(repo_path: str) -> List[Tuple[str, str]]:
        """
        Mine all author (name, email) pairs from git commits
        Args:
            repo_path: Path to git repository
        
        Returns:
            List of (name, email) tuples
        """
        developers = []
        
        try:
            # Check if repository exists
            if not os.path.exists(repo_path):
                print(f"Warning: Repository path does not exist: {repo_path}")
                return developers
            
            # Get all commits with author name and email
            # Use binary mode to avoid encoding issues on Windows
            cmd = ['git', '-C', repo_path, 'log', '--format=%aN%x00%aE%x00']
            result = subprocess.run(cmd, capture_output=True, timeout=60)
            
            if result.returncode == 0:
                # Decode with error handling for UTF-8 with fallback
                try:
                    output = result.stdout.decode('utf-8', errors='replace').strip()
                except:
                    output = result.stdout.decode('cp1252', errors='replace').strip()
                
                if output:
                    # Split by null character pairs
                    pairs = output.split('\x00')
                    for i in range(0, len(pairs)-1, 2):
                        name = pairs[i].strip()
                        email = pairs[i+1].strip()
                        if name and email:
                            developers.append((name, email))
                    print(f"Mined {len(developers)} commit records from {repo_path}")
                else:
                    print(f"No commits found in {repo_path}")
            else:
                print(f"Git error: {result.stderr.decode('utf-8', errors='replace')}")
        
        except Exception as e:
            print(f"Error mining commits: {e}")
        
        return developers


class ProjectAnalyzer:
    def __init__(self, repo_url: str, repo_name: str, threshold: float = 0.75):
        """
        Initialize project analyzer
        Args:
            repo_url: URL to git repository
            repo_name: Name of repository
            threshold: Similarity threshold
        """
        self.repo_url = repo_url
        self.repo_name = repo_name
        self.repo_path = f"data/{repo_name}"
        self.threshold = threshold
        self.heuristic = BirdHeuristic(threshold)
        self.developers = []
        self.duplicates = []
        self.project_stats = {}
    
    def clone_repository(self):
        """Clone the git repository"""
        if os.path.exists(self.repo_path):
            print(f"✓ Repository already exists at {self.repo_path}")
            # Verify it's a valid git repo
            if os.path.exists(os.path.join(self.repo_path, '.git')):
                print(f"✓ Valid git repository detected")
                # Check if it has full history or just shallow copy
                cmd = ['git', '-C', self.repo_path, 'rev-parse', '--is-shallow-repository']
                result = subprocess.run(cmd, capture_output=True, text=True)
                is_shallow = result.stdout.strip() == 'true'
                if is_shallow:
                    print(f"⚠ Repository is a shallow copy (only recent commits)")
                    print(f"  To get full history, delete and re-clone without --depth flag")
                    response = input("  Convert to full repository? (y/n): ").strip().lower()
                    if response == 'y':
                        print(f"  Converting to full repository...")
                        cmd = ['git', '-C', self.repo_path, 'fetch', '--unshallow']
                        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
                        if result.returncode == 0:
                            print(f"  ✓ Successfully converted to full repository")
                        else:
                            print(f"  ✗ Failed to unshallow: {result.stderr}")
                return True
            else:
                print(f"✗ Path exists but is not a valid git repository")
                return False
        
        try:
            print(f"Cloning repository {self.repo_name}...")
            print(f"  URL: {self.repo_url}")
            print(f"  Target: {self.repo_path}")
            print(f"  Note: This may take several minutes for large repositories...")
            
            # Clone WITHOUT --depth to get full history
            cmd = ['git', 'clone', self.repo_url, self.repo_path]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            
            if result.returncode == 0:
                print(f"✓ Successfully cloned {self.repo_name} with full history")
                return True
            else:
                print(f"✗ Clone error:")
                print(f"  {result.stderr}")
                return False
        except Exception as e:
            print(f"✗ Error cloning repository: {e}")
            return False
    
    def mine_developers(self):
        """Mine all developers from the repository"""
        print(f"Mining commits from {self.repo_name}...")
        self.developers = GitMiner.mine_commits(self.repo_path)
        print(f"Found {len(self.developers)} commit records")
        print(f"Found {len(set(self.developers))} unique developer records")
    
    def apply_bird_heuristic(self):
        """Apply Bird heuristic to find duplicates"""
        print(f"Applying Bird heuristic with threshold {self.threshold}...")
        self.duplicates = self.heuristic.find_duplicates(self.developers)
        print(f"Found {len(self.duplicates)} potential duplicate pairs")
    
    def get_project_stats(self) -> Dict:
        """Calculate project statistics"""
        if not self.developers:
            return {}
        
        try:
            # Get repository statistics using git
            git_stats = {}
            
            # Count commits
            cmd_commits = ['git', '-C', self.repo_path, 'rev-list', '--count', 'HEAD']
            result = subprocess.run(cmd_commits, capture_output=True, text=True)
            if result.returncode == 0:
                git_stats['total_commits'] = int(result.stdout.strip())
            
            # Get first and last commit dates
            cmd_dates = ['git', '-C', self.repo_path, 'log', '--format=%aI', '--reverse']
            result = subprocess.run(cmd_dates, capture_output=True, text=True)
            if result.returncode == 0:
                dates = result.stdout.strip().split('\n')
                if dates:
                    git_stats['first_commit'] = dates[0]
                    git_stats['last_commit'] = dates[-1]
            
        except Exception as e:
            print(f"Error getting git stats: {e}")
            git_stats = {}
        
        self.project_stats = {
            'repository': self.repo_name,
            'repository_url': self.repo_url,
            'total_commit_records': len(self.developers),
            'unique_developer_records': len(set(self.developers)),
            'duplicate_pairs_found': len(self.duplicates),
            'threshold': self.threshold,
            **git_stats
        }
        
        return self.project_stats
    
    def save_results(self, output_dir: str = 'output'):
        """Save analysis results to files"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save duplicates as JSON
        duplicates_file = os.path.join(output_dir, f'{self.repo_name}_duplicates.json')
        with open(duplicates_file, 'w') as f:
            json.dump(self.duplicates, f, indent=2)
        print(f"Saved duplicates to {duplicates_file}")
        
        # Save statistics
        stats_file = os.path.join(output_dir, f'{self.repo_name}_stats.json')
        with open(stats_file, 'w') as f:
            json.dump(self.project_stats, f, indent=2)
        print(f"Saved statistics to {stats_file}")
    
    def run_analysis(self):
        """Run complete analysis pipeline"""
        print(f"\n{'='*60}")
        print(f"Analyzing project: {self.repo_name}")
        print(f"{'='*60}\n")
        
        if not self.clone_repository():
            print("Failed to clone repository")
            return False
        
        self.mine_developers()
        self.apply_bird_heuristic()
        self.get_project_stats()
        self.save_results()
        
        return True


if __name__ == '__main__':    
    projects = [
        # Uncomment and modify to analyze real projects
        # {
        #     'url': 'https://github.com/nodejs/node',
        #     'name': 'nodejs-node'
        # }
    ]
    
    for project in projects:
        analyzer = ProjectAnalyzer(project['url'], project['name'], threshold=0.90)
        analyzer.run_analysis()
