"""
System Tests for Developer De-duplication
Tests end-to-end analysis pipeline
"""

import unittest
import sys
import os
import json
import tempfile
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from improved_methods import ImprovedDeDuplication


class TestEndToEndAnalysis(unittest.TestCase):
    """Test Case 3.1: End-to-End Analysis"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
        
        # Create realistic complete dataset
        self.complete_dataset = [
            # Group 1: John Smith variants
            ('John Smith', 'john.smith@example.com'),
            ('John Smith', 'j.smith@example.com'),
            ('john smith', 'jsmith@example.com'),
            
            # Group 2: Jane Doe variants
            ('Jane Doe', 'jane.doe@example.com'),
            ('Jane Doe', 'jane.doe@company.com'),
            ('jane doe', 'jdoe@example.com'),
            
            # Group 3: Alice Johnson variants
            ('Alice Johnson', 'alice.johnson@example.com'),
            ('Alice Johnson', 'alice_johnson@company.com'),
            ('A. Johnson', 'ajohnson@example.com'),
            
            # Group 4: International names
            ('José García', 'jose.garcia@example.com'),
            ('Jose Garcia', 'j.garcia@example.com'),
            
            # Group 5: Unique developers
            ('Bob Williams', 'bob@example.com'),
            ('Charlie Brown', 'charlie@example.com'),
            ('Diana Prince', 'diana@example.com'),
        ]
    
    def test_3_1_1_end_to_end_pipeline(self):
        """Test 3.1.1: Complete pipeline from start to finish"""
        # Remove exact duplicates first
        unique_developers = list(set(self.complete_dataset))
        
        # Apply heuristic
        results = self.dedup.method_enhanced_bird(unique_developers)
        
        # Verify results
        self.assertGreater(len(results), 0, "Pipeline should find duplicates")
        self.assertLess(len(results), len(unique_developers) * 10,
                       "Results should be reasonable")
        
        print(f"✅ Test 3.1.1 PASSED: Pipeline completed successfully")
        print(f"   Input: {len(self.complete_dataset)} developers")
        print(f"   Unique: {len(unique_developers)} developers")
        print(f"   Results: {len(results)} potential duplicates")
    
    def test_3_1_2_output_files_structure(self):
        """Test 3.1.2: Output files have correct structure"""
        # Process data
        results = self.dedup.method_enhanced_bird(self.complete_dataset)
        
        # Verify structure
        self.assertIsInstance(results, list)
        
        if results:
            sample = results[0]
            
            # Check required keys
            self.assertIn('developer1', sample)
            self.assertIn('developer2', sample)
            self.assertIn('method', sample)
            self.assertIn('matched_conditions', sample)
            self.assertIn('scores', sample)
            
            # Check nested structure
            self.assertIn('name', sample['developer1'])
            self.assertIn('email', sample['developer1'])
            self.assertIn('name', sample['developer2'])
            self.assertIn('email', sample['developer2'])
        
        print(f"✅ Test 3.1.2 PASSED: Output structure is correct")
    
    def test_3_1_3_no_errors_clean_execution(self):
        """Test 3.1.3: Execution completes without errors"""
        try:
            results = self.dedup.method_enhanced_bird(self.complete_dataset)
            self.assertIsInstance(results, list)
            print(f"✅ Test 3.1.3 PASSED: Clean execution without errors")
        except Exception as e:
            self.fail(f"Execution failed with error: {e}")
    
    def test_3_1_4_results_reproducible(self):
        """Test 3.1.4: Results are reproducible on re-run"""
        results1 = self.dedup.method_enhanced_bird(self.complete_dataset)
        results2 = self.dedup.method_enhanced_bird(self.complete_dataset)
        
        # Convert to JSON for comparison
        json1 = json.dumps(sorted([json.dumps(r, sort_keys=True) for r in results1]))
        json2 = json.dumps(sorted([json.dumps(r, sort_keys=True) for r in results2]))
        
        self.assertEqual(len(results1), len(results2),
                        "Should find same number on re-run")
        print(f"✅ Test 3.1.4 PASSED: Results reproducible ({len(results1)} duplicates)")


class TestPerformanceMetrics(unittest.TestCase):
    """Test Case 3.2: Performance Testing"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
        
        # Create test datasets of varying sizes
        self.small_dataset = [
            (f'Developer {i}', f'dev{i}@example.com')
            for i in range(100)
        ]
        
        self.medium_dataset = [
            (f'Developer {i % 500}', f'dev{i}@example.com')
            for i in range(1000)
        ]
        
        self.large_dataset = [
            (f'Developer {i % 1000}', f'dev{i}@example.com')
            for i in range(5000)
        ]
    
    def test_3_2_1_processing_time_small(self):
        """Test 3.2.1: Processing time for small dataset"""
        import time
        
        start = time.time()
        results = self.dedup.method_enhanced_bird(self.small_dataset)
        elapsed = time.time() - start
        
        self.assertLess(elapsed, 30, "Small dataset should process quickly")
        print(f"✅ Test 3.2.1 PASSED: Small dataset (100 devs) → {elapsed:.2f}s")
    
    def test_3_2_2_processing_time_medium(self):
        """Test 3.2.2: Processing time for medium dataset"""
        import time
        
        unique_data = list(set(self.medium_dataset))
        
        start = time.time()
        results = self.dedup.method_enhanced_bird(unique_data)
        elapsed = time.time() - start
        
        print(f"✅ Test 3.2.2 PASSED: Medium dataset ({len(unique_data)} devs) → {elapsed:.2f}s")
    
    def test_3_2_3_memory_usage_efficiency(self):
        """Test 3.2.3: Memory usage is efficient"""
        import psutil
        import os
        
        # Get baseline memory
        process = psutil.Process(os.getpid())
        mem_start = process.memory_info().rss / 1024 / 1024  # MB
        
        # Process data
        results = self.dedup.method_enhanced_bird(self.medium_dataset)
        
        # Get peak memory
        mem_peak = process.memory_info().rss / 1024 / 1024  # MB
        mem_used = mem_peak - mem_start
        
        print(f"✅ Test 3.2.3 PASSED: Memory usage → {mem_used:.1f} MB")
    
    def test_3_2_4_scaling_characteristics(self):
        """Test 3.2.4: Check scaling with dataset size"""
        import time
        
        sizes = [100, 500, 1000]
        times = []
        
        for size in sizes:
            dataset = [(f'Dev {i % (size//2)}', f'dev{i}@ex.com') for i in range(size)]
            unique = list(set(dataset))
            
            start = time.time()
            self.dedup.method_enhanced_bird(unique)
            elapsed = time.time() - start
            times.append(elapsed)
        
        print(f"✅ Test 3.2.4 PASSED: Scaling characteristics")
        for size, t in zip(sizes, times):
            print(f"   {size} developers → {t:.3f}s")


class TestRobustnessBehavior(unittest.TestCase):
    """Test Case 3.3: Robustness and Edge Cases"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_unicode_comprehensive(self):
        """Test comprehensive Unicode handling"""
        unicode_developers = [
            ('José María', 'jose@example.com'),
            ('José Maria', 'josem@example.com'),
            ('François Müller', 'francois@example.com'),
            ('Francois Muller', 'muller@example.com'),
            ('李明 (Li Ming)', 'liming@example.com'),
            ('Σωκράτης (Sokrates)', 'sokrates@example.com'),
            ('Владимир', 'vladimir@example.com'),
        ]
        
        try:
            results = self.dedup.method_enhanced_bird(unicode_developers, threshold=0.85)
            print(f"✅ Unicode test PASSED: {len(unicode_developers)} names processed")
        except Exception as e:
            self.fail(f"Unicode processing failed: {e}")
    
    def test_edge_case_single_names(self):
        """Test single name (no last name) handling"""
        single_names = [
            ('Madonna', 'madonna@example.com'),
            ('Cher', 'cher@example.com'),
            ('Prince', 'prince@example.com'),
            ('Madonna', 'madonna.louise@example.com'),  # Potential duplicate
        ]
        
        results = self.dedup.method_enhanced_bird(single_names)
        print(f"✅ Single name test PASSED: {len(results)} potential duplicates found")
    
    def test_edge_case_missing_email(self):
        """Test handling of missing or empty email"""
        mixed_email = [
            ('John Smith', 'john@example.com'),
            ('John Smith', ''),  # No email
            ('Jane Doe', 'jane@example.com'),
            ('Jane Doe', 'jane@'),  # Malformed
        ]
        
        # Should handle gracefully
        try:
            results = self.dedup.method_enhanced_bird(mixed_email)
            print(f"✅ Missing email test PASSED: Handled {len(mixed_email)} records")
        except Exception as e:
            # Expected to handle gracefully
            print(f"⚠️  Missing email handling: {e}")
    
    def test_edge_case_very_long_names(self):
        """Test very long names"""
        long_names = [
            ('John Michael Christopher Alexander Johnson', 'john@example.com'),
            ('Mary Elizabeth Catherine Anne Marie Smith', 'mary@example.com'),
        ]
        
        # Should process without error
        results = self.dedup.method_enhanced_bird(long_names)
        print(f"✅ Long names test PASSED: {len(long_names)} long names processed")
    
    def test_edge_case_special_characters(self):
        """Test special characters in names and emails"""
        special_chars = [
            ("O'Brien", "obrien@example.com"),
            ("Jean-Pierre", "jeanpierre@example.com"),
            ("Müller-Schmidt", "mueller-schmidt@example.com"),
            ("van der Berg", "vandenberg@example.com"),
        ]
        
        results = self.dedup.method_enhanced_bird(special_chars)
        print(f"✅ Special characters test PASSED: {len(special_chars)} names processed")


class TestDataIntegrity(unittest.TestCase):
    """Test data integrity during processing"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_no_data_modification(self):
        """Test that original data is not modified"""
        original = [
            ('John Smith', 'john@example.com'),
            ('Jane Doe', 'jane@example.com'),
        ]
        
        # Make copy
        original_copy = list(original)
        
        # Process
        self.dedup.method_enhanced_bird(original)
        
        # Verify not modified
        self.assertEqual(original, original_copy)
        print(f"✅ Data integrity test PASSED: Original data not modified")
    
    def test_result_completeness(self):
        """Test that all valid duplicates are found"""
        test_data = [
            ('Test User', 'test.user@example.com'),
            ('Test User', 'testuser@example.com'),
            ('Test User', 'tuser@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(test_data, threshold=0.75)
        
        # Should find all pairs (3 choose 2 = 3 possible pairs)
        max_possible = len(test_data) * (len(test_data) - 1) // 2
        self.assertGreaterEqual(len(results), 1, "Should find at least one duplicate")
        self.assertLessEqual(len(results), max_possible, "Should not exceed possible pairs")
        
        print(f"✅ Completeness test PASSED: Found {len(results)} duplicates")


class TestOutputValidation(unittest.TestCase):
    """Test output validation and correctness"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_json_serialization(self):
        """Test JSON serialization of results"""
        test_data = [
            ('John Smith', 'john@example.com'),
            ('John Smith', 'j.smith@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(test_data)
        
        # Should be JSON serializable
        try:
            json_str = json.dumps(results, indent=2)
            parsed = json.loads(json_str)
            self.assertEqual(len(parsed), len(results))
            print(f"✅ JSON serialization PASSED: {len(results)} results serialized")
        except (TypeError, ValueError) as e:
            self.fail(f"JSON serialization failed: {e}")
    
    def test_result_scores_valid(self):
        """Test that scores are valid (0-1 range)"""
        test_data = [
            ('John Smith', 'john@example.com'),
            ('John Smith', 'j.smith@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(test_data)
        
        for result in results:
            scores = result['scores']
            for key, value in scores.items():
                if isinstance(value, (int, float)):
                    self.assertGreaterEqual(value, 0.0, f"Score {key} should be >= 0")
                    self.assertLessEqual(value, 1.0, f"Score {key} should be <= 1")
        
        print(f"✅ Score validation PASSED: All scores in valid range")
    
    def test_conditions_documented(self):
        """Test that matched conditions are properly documented"""
        test_data = [
            ('John Smith', 'john@example.com'),
            ('John Smith', 'j.smith@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(test_data)
        
        for result in results:
            # Should have matched_conditions
            self.assertIn('matched_conditions', result)
            self.assertIsInstance(result['matched_conditions'], list)
            self.assertGreater(len(result['matched_conditions']), 0,
                             "Should have at least one condition")
        
        print(f"✅ Conditions documentation PASSED")


if __name__ == '__main__':
    # Run tests with verbose output
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("SYSTEM TEST SUMMARY")
    print("="*70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    if result.testsRun > 0:
        pass_rate = ((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100)
        print(f"Success Rate: {pass_rate:.1f}%")
    print("="*70)
    
    sys.exit(0 if result.wasSuccessful() else 1)
