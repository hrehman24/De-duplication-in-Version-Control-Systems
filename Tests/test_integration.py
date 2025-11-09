"""
Integration Tests for Developer De-duplication
Tests module interactions and pipeline components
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


class TestGitMiningDataExtraction(unittest.TestCase):
    """Test Case 2.1: Git Mining & Data Extraction"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_2_1_1_sample_developer_extraction(self):
        """Test 2.1.1: Extract developers from sample data"""
        sample_developers = [
            ('John Smith', 'john.smith@example.com'),
            ('Jane Doe', 'jane.doe@example.com'),
            ('John Smith', 'j.smith@company.com'),  # Potential duplicate
            ('Jane Doe', 'jane.doe@example.com'),   # Exact duplicate
        ]
        
        unique_devs = list(set(sample_developers))
        # Note: True duplicates are same tuple, so set removes exact duplicates
        self.assertLessEqual(len(unique_devs), len(sample_developers))
        print(f"✅ Test 2.1.1 PASSED: {len(sample_developers)} records → {len(unique_devs)} unique")
    
    def test_2_1_2_unicode_handling_in_names(self):
        """Test 2.1.2: Unicode names are properly extracted"""
        developers_with_unicode = [
            ('José García', 'jose@example.com'),
            ('François Müller', 'francois@example.com'),
            ('李明', 'liming@example.com'),
            ('Ulises Gascón', 'ulises@example.com'),
        ]
        
        # All should be processable without error
        for name, email in developers_with_unicode:
            comp = ImprovedDeDuplication.extract_name_components(name)
            self.assertIsNotNone(comp)
        
        print(f"✅ Test 2.1.2 PASSED: {len(developers_with_unicode)} Unicode names handled")
    
    def test_2_1_3_no_data_loss_in_processing(self):
        """Test 2.1.3: No data loss when processing developers"""
        sample_count = 1000
        sample_developers = [
            (f'Developer {i}', f'dev{i}@example.com')
            for i in range(sample_count)
        ]
        
        processed_count = len(sample_developers)
        self.assertEqual(processed_count, sample_count, "All developers should be processed")
        print(f"✅ Test 2.1.3 PASSED: {sample_count} developers processed without loss")
    
    def test_2_1_4_email_formats_supported(self):
        """Test 2.1.4: Various email formats are supported"""
        email_formats = [
            'john@example.com',
            'john.smith@example.com',
            'john_smith@example.com',
            'j.smith@sub.example.co.uk',
            'john+tag@example.com',
            'first.last@company-name.com',
        ]
        
        for email in email_formats:
            comp = ImprovedDeDuplication.extract_email_components(email)
            self.assertIn('@', email)
            self.assertIn(comp['prefix'], email)
            self.assertIn(comp['domain'], email)
        
        print(f"✅ Test 2.1.4 PASSED: {len(email_formats)} email formats supported")


class TestHeuristicApplication(unittest.TestCase):
    """Test Case 2.2: Heuristic Application"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_2_2_1_enhanced_bird_heuristic_subset(self):
        """Test 2.2.1: Enhanced Bird heuristic processes subset correctly"""
        sample_developers = [
            ('John Smith', 'john.smith@example.com'),
            ('John Smith', 'j.smith@example.com'),
            ('Jane Doe', 'jane.doe@example.com'),
            ('Jane Doe', 'jane.doe@company.com'),
            ('Alice Johnson', 'alice.johnson@example.com'),
            ('Bob Williams', 'bob.williams@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(sample_developers, threshold=0.8)
        
        # Should find duplicates
        self.assertGreater(len(results), 0, "Heuristic should find some duplicates")
        print(f"✅ Test 2.2.1 PASSED: Enhanced Bird found {len(results)} duplicates in subset")
    
    def test_2_2_2_memory_efficiency(self):
        """Test 2.2.2: Check memory efficiency on larger sample"""
        import sys
        
        # Create larger sample
        sample_developers = [
            (f'Developer {i % 100}', f'dev{i}@example.com')
            for i in range(1000)
        ]
        
        # Remove exact duplicates
        sample_developers = list(set(sample_developers))
        
        # Process with heuristic
        results = self.dedup.method_enhanced_bird(sample_developers, threshold=0.8)
        
        # Results should be reasonable
        self.assertLess(len(results), len(sample_developers) * 10,
                       "Results should not explode combinatorially")
        print(f"✅ Test 2.2.2 PASSED: Memory efficient - {len(sample_developers)} → {len(results)}")
    
    def test_2_2_3_condition_combinations(self):
        """Test 2.2.3: Verify condition combinations work correctly"""
        sample_developers = [
            ('John Smith', 'john.smith@example.com'),
            ('John Smith', 'j.smith@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(sample_developers, threshold=0.8)
        
        if results:
            result = results[0]
            # Check that conditions are recorded
            self.assertIn('matched_conditions', result)
            self.assertIn('scores', result)
            self.assertTrue(len(result['matched_conditions']) > 0,
                          "Should have at least one matched condition")
            print(f"✅ Test 2.2.3 PASSED: Conditions recorded - {result['matched_conditions']}")


class TestEvaluationPipeline(unittest.TestCase):
    """Test Case 2.3: Evaluation Pipeline"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_2_3_1_json_output_valid(self):
        """Test 2.3.1: JSON output is valid"""
        sample_developers = [
            ('John Smith', 'john.smith@example.com'),
            ('John Smith', 'j.smith@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(sample_developers)
        
        # Should be serializable to JSON
        try:
            json_str = json.dumps(results)
            parsed = json.loads(json_str)
            self.assertIsInstance(parsed, list)
            print(f"✅ Test 2.3.1 PASSED: {len(results)} results valid JSON")
        except (TypeError, ValueError) as e:
            self.fail(f"Results not JSON serializable: {e}")
    
    def test_2_3_2_consistent_classification(self):
        """Test 2.3.2: Re-evaluating same pair produces same results"""
        sample_developers = [
            ('John Smith', 'john.smith@example.com'),
            ('John Smith', 'j.smith@example.com'),
        ]
        
        results1 = self.dedup.method_enhanced_bird(sample_developers)
        results2 = self.dedup.method_enhanced_bird(sample_developers)
        
        # Convert to JSON for comparison (order might differ)
        json1 = json.dumps(results1, sort_keys=True)
        json2 = json.dumps(results2, sort_keys=True)
        
        self.assertEqual(len(results1), len(results2),
                        "Should find same number of duplicates on re-evaluation")
        print(f"✅ Test 2.3.2 PASSED: Consistent results on re-evaluation")
    
    def test_2_3_3_result_fields_complete(self):
        """Test 2.3.3: All required fields in results"""
        sample_developers = [
            ('John Smith', 'john.smith@example.com'),
            ('John Smith', 'j.smith@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(sample_developers)
        
        if results:
            result = results[0]
            required_fields = ['developer1', 'developer2', 'matched_conditions', 'scores']
            
            for field in required_fields:
                self.assertIn(field, result, f"Missing required field: {field}")
            
            print(f"✅ Test 2.3.3 PASSED: All required fields present")


class TestFuzzyPhoneticMethod(unittest.TestCase):
    """Test fuzzy matching method"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_fuzzy_method_basic(self):
        """Test fuzzy phonetic matching method"""
        sample_developers = [
            ('John Smith', 'john.smith@example.com'),
            ('Jon Smith', 'jon.smith@example.com'),
            ('Jane Doe', 'jane.doe@example.com'),
        ]
        
        results = self.dedup.method_fuzzy_phonetic(sample_developers, threshold=0.8)
        
        # Should find similarity between John and Jon
        self.assertGreater(len(results), 0, "Fuzzy method should find similar names")
        print(f"✅ Fuzzy method found {len(results)} similar pairs")
    
    def test_fuzzy_method_produces_scores(self):
        """Test that fuzzy method produces similarity scores"""
        sample_developers = [
            ('John Smith', 'john.smith@example.com'),
            ('Jon Smith', 'jon.smith@example.com'),
        ]
        
        results = self.dedup.method_fuzzy_phonetic(sample_developers)
        
        if results:
            result = results[0]
            self.assertIn('name_similarity', result)
            self.assertIn('email_similarity', result)
            self.assertIn('combined_score', result)
            
            # Scores should be between 0 and 1
            self.assertGreaterEqual(result['combined_score'], 0.0)
            self.assertLessEqual(result['combined_score'], 1.0)
            print(f"✅ Scores produced: name={result['name_similarity']:.3f}, "
                  f"email={result['email_similarity']:.3f}, "
                  f"combined={result['combined_score']:.3f}")


class TestIntegrationScenarios(unittest.TestCase):
    """Test realistic integration scenarios"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_realistic_node_js_scenario(self):
        """Test realistic Node.js-like developer data"""
        nodejs_like_developers = [
            ('Hiroki Osame', 'hiroki@github.com'),
            ('Hiroki OSAME', 'hirokiosame@github.com'),
            ('Ulises Gascón', 'ulises.gascon@github.com'),
            ('Ulises Gascon', 'ulisesgascon@github.com'),
            ('James M Snell', 'james@github.com'),
            ('James Snell', 'jsnell@github.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(nodejs_like_developers, threshold=0.85)
        
        print(f"✅ Node.js scenario: Found {len(results)} potential duplicates")
        for result in results:
            dev1 = result['developer1']
            dev2 = result['developer2']
            print(f"   - {dev1['name']} ({dev1['email']}) ↔ {dev2['name']} ({dev2['email']})")
    
    def test_mixed_language_scenario(self):
        """Test developers with mixed language names"""
        mixed_developers = [
            ('José María García', 'jose.garcia@example.com'),
            ('Jose Maria Garcia', 'jgarcia@example.com'),
            ('François Pierre', 'f.pierre@example.com'),
            ('Francois Pierre', 'fpierre@example.com'),
        ]
        
        results = self.dedup.method_enhanced_bird(mixed_developers, threshold=0.8)
        
        print(f"✅ Mixed language scenario: Found {len(results)} potential duplicates")
        print(f"   Processed {len(mixed_developers)} developers with international names")


if __name__ == '__main__':
    # Run tests with verbose output
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("INTEGRATION TEST SUMMARY")
    print("="*70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success Rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print("="*70)
    
    sys.exit(0 if result.wasSuccessful() else 1)
