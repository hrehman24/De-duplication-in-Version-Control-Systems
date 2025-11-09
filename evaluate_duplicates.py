import json
import os
from typing import Dict, List, Tuple


class DuplicateEvaluator:
    """Interactive tool for evaluating duplicate developer pairs"""
    
    def __init__(self, duplicates_file: str):
        """
        Initialize evaluator
        Args:
            duplicates_file: Path to JSON file with duplicates
        """
        self.duplicates_file = duplicates_file
        self.duplicates = []
        self.evaluated = []
        self.load_duplicates()
    
    def load_duplicates(self):
        """Load duplicates from JSON file"""
        if os.path.exists(self.duplicates_file):
            with open(self.duplicates_file, 'r') as f:
                self.duplicates = json.load(f)
            print(f"Loaded {len(self.duplicates)} duplicate pairs")
        else:
            print(f"File not found: {self.duplicates_file}")
    
    def display_pair(self, index: int):
        """Display a duplicate pair"""
        if index >= len(self.duplicates):
            print("No more pairs to evaluate")
            return False
        
        pair = self.duplicates[index]
        dev1 = pair['developer1']
        dev2 = pair['developer2']
        
        print(f"\n{'='*70}")
        print(f"Pair {index + 1} of {len(self.duplicates)}")
        print(f"{'='*70}")
        print(f"\nDeveloper 1:")
        print(f"  Name:  {dev1['name']}")
        print(f"  Email: {dev1['email']}")
        
        print(f"\nDeveloper 2:")
        print(f"  Name:  {dev2['name']}")
        print(f"  Email: {dev2['email']}")
        
        print(f"\nMatched Conditions: {pair['conditions']}")
        print(f"  C1: Full name similarity")
        print(f"  C2: Email prefix similarity")
        print(f"  C3: First and last name similarity")
        print(f"  C4: Name2 prefix has initial of name1 + lastname1")
        print(f"  C5: Name2 prefix has initial of lastname1 + firstname1")
        print(f"  C6: Name1 prefix has initial of name2 + lastname2")
        print(f"  C7: Name1 prefix has initial of lastname2 + firstname2")
        
        return True
    
    def evaluate_pair(self, index: int, is_tp: bool, notes: str = ""):
        """
        Evaluate a pair
        Args:
            index: Index of pair
            is_tp: True if True Positive, False if False Positive
            notes: Optional notes about the evaluation
        """
        if index < len(self.duplicates):
            self.duplicates[index]['is_true_positive'] = is_tp
            self.duplicates[index]['notes'] = notes
            self.evaluated.append(index)
    
    def interactive_evaluation(self):
        """Start interactive evaluation session"""
        index = 0
        
        while index < len(self.duplicates):
            self.display_pair(index)
            
            print("\nEvaluation options:")
            print("  (y) Yes, True Positive (same developer)")
            print("  (n) No, False Positive (different developers)")
            print("  (s) Skip")
            print("  (q) Quit and save")
            print("  (j) Jump to index")
            
            choice = input("\nYour choice: ").lower().strip()
            
            if choice == 'y':
                notes = input("Notes (optional): ").strip()
                self.evaluate_pair(index, True, notes)
                index += 1
            elif choice == 'n':
                notes = input("Notes (optional): ").strip()
                self.evaluate_pair(index, False, notes)
                index += 1
            elif choice == 's':
                index += 1
            elif choice == 'q':
                self.save_evaluation()
                break
            elif choice == 'j':
                try:
                    new_index = int(input("Jump to index (0-based): "))
                    if 0 <= new_index < len(self.duplicates):
                        index = new_index
                    else:
                        print("Invalid index")
                except ValueError:
                    print("Invalid input")
        
        if index >= len(self.duplicates):
            self.save_evaluation()
    
    def save_evaluation(self):
        """Save evaluation results"""
        output_file = self.duplicates_file.replace('.json', '_evaluated.json')
        with open(output_file, 'w') as f:
            json.dump(self.duplicates, f, indent=2)
        print(f"\nEvaluation saved to {output_file}")
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print evaluation summary"""
        tp_count = sum(1 for d in self.duplicates if d['is_true_positive'] == True)
        fp_count = sum(1 for d in self.duplicates if d['is_true_positive'] == False)
        unevaluated = sum(1 for d in self.duplicates if d['is_true_positive'] is None)
        
        print(f"\n{'='*70}")
        print("Evaluation Summary:")
        print(f"{'='*70}")
        print(f"Total pairs: {len(self.duplicates)}")
        print(f"True Positives (TP): {tp_count}")
        print(f"False Positives (FP): {fp_count}")
        print(f"Unevaluated: {unevaluated}")
        
        if tp_count + fp_count > 0:
            accuracy = tp_count / (tp_count + fp_count) * 100
            print(f"Accuracy: {accuracy:.1f}%")
        
        print(f"{'='*70}\n")
    
    def batch_evaluate(self, sample_size: int = 100):
        """
        Print a sample of pairs for manual batch evaluation
        Args:
            sample_size: Number of pairs to show
        """
        import random
        
        sample = random.sample(range(len(self.duplicates)), 
                               min(sample_size, len(self.duplicates)))
        sample.sort()
        
        output = []
        for i, idx in enumerate(sample):
            pair = self.duplicates[idx]
            output.append({
                'index': idx,
                'pair_number': i + 1,
                'developer1': pair['developer1'],
                'developer2': pair['developer2'],
                'conditions': pair['conditions']
            })
        
        # Save sample for evaluation
        sample_file = self.duplicates_file.replace('.json', '_sample.json')
        with open(sample_file, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"Sample of {len(sample)} pairs saved to {sample_file}")
        print("Please evaluate this sample and provide results")


def main():
    """Main evaluation interface"""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python evaluate_duplicates.py <duplicates_file.json>")
        print("\nExample: python evaluate_duplicates.py output/nodejs-node_duplicates.json")
        sys.exit(1)
    
    duplicates_file = sys.argv[1]
    evaluator = DuplicateEvaluator(duplicates_file)
    
    print("\nDuplicate Evaluation Tool")
    print("="*70)
    print("Options:")
    print("  (i) Interactive evaluation")
    print("  (s) Show sample for evaluation")
    print("  (q) Quit")
    
    choice = input("\nYour choice: ").lower().strip()
    
    if choice == 'i':
        evaluator.interactive_evaluation()
    elif choice == 's':
        sample_size = input("Sample size (default 100): ").strip()
        try:
            sample_size = int(sample_size) if sample_size else 100
            evaluator.batch_evaluate(sample_size)
        except ValueError:
            print("Invalid input, using default sample size")
            evaluator.batch_evaluate()
    else:
        print("Exiting...")


if __name__ == '__main__':
    main()
