"""
Unit Tests for Developer De-duplication
Tests individual functions and core components
"""

import unittest
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from improved_methods import ImprovedDeDuplication


class TestLevenshteinSimilarity(unittest.TestCase):
    """Test Case 1.1: Levenshtein Similarity Calculation"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_1_1_1_identical_strings(self):
        """Test 1.1.1: Identical strings should return 1.0"""
        similarity = self.dedup.jaro_winkler_similarity("John", "John")
        self.assertEqual(similarity, 1.0, "Identical strings should have similarity 1.0")
        print("✅ Test 1.1.1 PASSED: Identical strings 'John' vs 'John' → 1.0")
    
    def test_1_1_2_one_character_different(self):
        """Test 1.1.2: One character different should return ~0.75"""
        similarity = self.dedup.jaro_winkler_similarity("John", "Joan")
        self.assertGreater(similarity, 0.7, "One char different should be > 0.7")
        self.assertLess(similarity, 1.0, "One char different should be < 1.0")
        print(f"✅ Test 1.1.2 PASSED: Different strings 'John' vs 'Joan' → {similarity:.3f}")
    
    def test_1_1_3_complete_mismatch(self):
        """Test 1.1.3: Complete mismatch should return ~0.0"""
        similarity = self.dedup.jaro_winkler_similarity("Alice", "Bob")
        self.assertLess(similarity, 0.5, "Complete mismatch should be < 0.5")
        print(f"✅ Test 1.1.3 PASSED: Complete mismatch 'Alice' vs 'Bob' → {similarity:.3f}")
    
    def test_1_1_4_unicode_accents(self):
        """Test 1.1.4: Unicode accents should be normalized"""
        similarity = self.dedup.jaro_winkler_similarity(
            self.dedup.remove_accents("José"),
            self.dedup.remove_accents("Jose")
        )
        self.assertGreater(similarity, 0.7, "Accented names should normalize and match")
        print(f"✅ Test 1.1.4 PASSED: Unicode 'José' vs 'Jose' → {similarity:.3f}")


class TestBirdConditionC1(unittest.TestCase):
    """Test Case 1.2: Bird Condition C1 (Full Name Similarity)"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
        self.threshold = 0.90
    
    def test_1_2_1_high_similarity_names(self):
        """Test 1.2.1: High similarity names should pass"""
        name1 = "Hiroki Osame"
        name2 = "hiroki osame"
        sim1 = self.dedup.extract_name_components(name1)['full']
        sim2 = self.dedup.extract_name_components(name2)['full']
        similarity = self.dedup.jaro_winkler_similarity(sim1, sim2)
        
        self.assertGreaterEqual(similarity, self.threshold, 
                              "High similarity names should meet threshold")
        print(f"✅ Test 1.2.1 PASSED: 'Hiroki Osame' vs 'hiroki osame' → {similarity:.3f}")
    
    def test_1_2_2_low_similarity_names(self):
        """Test 1.2.2: Low similarity names should fail"""
        name1 = "Alice"
        name2 = "Bob"
        sim1 = self.dedup.extract_name_components(name1)['full']
        sim2 = self.dedup.extract_name_components(name2)['full']
        similarity = self.dedup.jaro_winkler_similarity(sim1, sim2)
        
        self.assertLess(similarity, self.threshold, 
                       "Low similarity names should not meet threshold")
        print(f"✅ Test 1.2.2 PASSED: 'Alice' vs 'Bob' → {similarity:.3f} (below threshold)")
    
    def test_1_2_3_accent_handling(self):
        """Test 1.2.3: Accented names should be handled correctly"""
        name1 = "Ulises Gascón"
        name2 = "Ulises Gascon"
        sim1 = self.dedup.remove_accents(name1).lower()
        sim2 = self.dedup.remove_accents(name2).lower()
        similarity = self.dedup.jaro_winkler_similarity(sim1, sim2)
        
        self.assertGreaterEqual(similarity, self.threshold,
                              "Accented names should match after normalization")
        print(f"✅ Test 1.2.3 PASSED: 'Gascón' vs 'Gascon' → {similarity:.3f}")


class TestBirdConditionC2(unittest.TestCase):
    """Test Case 1.3: Bird Condition C2 (Email Prefix Similarity)"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
        self.threshold = 0.85
    
    def test_1_3_1_similar_email_prefixes(self):
        """Test 1.3.1: Similar email prefixes should match"""
        email1 = "john.smith@example.com"
        email2 = "john.smith@different.com"
        
        comp1 = self.dedup.extract_email_components(email1)
        comp2 = self.dedup.extract_email_components(email2)
        
        similarity = self.dedup.jaro_winkler_similarity(comp1['prefix'], comp2['prefix'])
        self.assertGreaterEqual(similarity, self.threshold,
                              "Similar email prefixes should match")
        print(f"✅ Test 1.3.1 PASSED: Prefixes match 'john.smith' → {similarity:.3f}")
    
    def test_1_3_2_different_email_prefixes(self):
        """Test 1.3.2: Different email prefixes should not match"""
        email1 = "alice@example.com"
        email2 = "bob@example.com"
        
        comp1 = self.dedup.extract_email_components(email1)
        comp2 = self.dedup.extract_email_components(email2)
        
        similarity = self.dedup.jaro_winkler_similarity(comp1['prefix'], comp2['prefix'])
        self.assertLess(similarity, self.threshold,
                       "Different email prefixes should not match")
        print(f"✅ Test 1.3.2 PASSED: Prefixes differ 'alice' vs 'bob' → {similarity:.3f}")
    
    def test_1_3_3_domain_separation(self):
        """Test 1.3.3: Domain part should be ignored in prefix comparison"""
        email1 = "john.smith@gmail.com"
        email2 = "john.smith@company.com"
        
        comp1 = self.dedup.extract_email_components(email1)
        comp2 = self.dedup.extract_email_components(email2)
        
        self.assertEqual(comp1['domain'], 'gmail.com', "Domain should be extracted")
        self.assertEqual(comp2['domain'], 'company.com', "Domain should be extracted")
        self.assertEqual(comp1['prefix'], comp2['prefix'], "Prefixes should be identical")
        print("✅ Test 1.3.3 PASSED: Domain properly separated from prefix")


class TestBirdConditionC3(unittest.TestCase):
    """Test Case 1.4: Bird Condition C3 (First & Last Name Similarity)"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
        self.threshold = 0.85
    
    def test_1_4_1_both_names_match(self):
        """Test 1.4.1: Both first and last names match"""
        name1 = "Michael Brown"
        name2 = "Micheal Browne"
        
        comp1 = self.dedup.extract_name_components(name1)
        comp2 = self.dedup.extract_name_components(name2)
        
        first_sim = self.dedup.jaro_winkler_similarity(comp1['first'], comp2['first'])
        last_sim = self.dedup.jaro_winkler_similarity(comp1['last'], comp2['last'])
        
        self.assertGreaterEqual(first_sim, self.threshold, "First names should match")
        self.assertGreaterEqual(last_sim, self.threshold, "Last names should match")
        print(f"✅ Test 1.4.1 PASSED: First+Last match → {first_sim:.3f} + {last_sim:.3f}")
    
    def test_1_4_2_only_first_matches(self):
        """Test 1.4.2: Only first name matches (should fail C3)"""
        name1 = "Michael Smith"
        name2 = "Michael Brown"
        
        comp1 = self.dedup.extract_name_components(name1)
        comp2 = self.dedup.extract_name_components(name2)
        
        first_sim = self.dedup.jaro_winkler_similarity(comp1['first'], comp2['first'])
        last_sim = self.dedup.jaro_winkler_similarity(comp1['last'], comp2['last'])
        
        self.assertGreaterEqual(first_sim, self.threshold, "First names should match")
        self.assertLess(last_sim, self.threshold, "Last names should not match")
        print(f"✅ Test 1.4.2 PASSED: Only first matches → {first_sim:.3f}, last differs → {last_sim:.3f}")
    
    def test_1_4_3_single_name_handling(self):
        """Test 1.4.3: Single name should be handled gracefully"""
        name = "Madonna"
        comp = self.dedup.extract_name_components(name)
        
        # Should not raise error
        self.assertEqual(comp['first'], 'madonna')
        self.assertEqual(comp['last'], 'madonna')  # Single name is both first and last
        print("✅ Test 1.4.3 PASSED: Single name 'Madonna' handled gracefully")


class TestNameComponentExtraction(unittest.TestCase):
    """Test name and email component extraction"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_extract_name_components_full_name(self):
        """Test extraction of full name components"""
        name = "John Michael Smith"
        comp = self.dedup.extract_name_components(name)
        
        self.assertEqual(comp['first'], 'john')
        self.assertEqual(comp['last'], 'smith')
        self.assertEqual(comp['middle'], 'michael')
        print(f"✅ Name extraction: '{name}' → First: {comp['first']}, Last: {comp['last']}")
    
    def test_extract_email_components(self):
        """Test extraction of email components"""
        email = "john.smith@example.com"
        comp = self.dedup.extract_email_components(email)
        
        self.assertEqual(comp['prefix'], 'john.smith')
        self.assertEqual(comp['domain'], 'example.com')
        self.assertIn('john', comp['parts'])
        self.assertIn('smith', comp['parts'])
        print(f"✅ Email extraction: '{email}' → Prefix: {comp['prefix']}, Parts: {comp['parts']}")
    
    def test_remove_accents(self):
        """Test accent removal"""
        test_cases = [
            ('José', 'jose'),
            ('Gascón', 'gascon'),
            ('Ulises', 'ulises'),
        ]
        
        for original, expected in test_cases:
            result = self.dedup.remove_accents(original).lower()
            self.assertEqual(result, expected)
            print(f"✅ Accent removal: '{original}' → '{result}'")


class TestEdgeCases(unittest.TestCase):
    """Test edge cases in similarity calculation"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.dedup = ImprovedDeDuplication()
    
    def test_empty_strings(self):
        """Test handling of empty strings"""
        similarity = self.dedup.jaro_winkler_similarity("", "")
        self.assertEqual(similarity, 1.0)
        print("✅ Empty strings treated as identical")
    
    def test_one_empty_string(self):
        """Test handling of one empty string"""
        similarity = self.dedup.jaro_winkler_similarity("John", "")
        self.assertEqual(similarity, 0.0)
        print("✅ Empty vs non-empty returns 0.0")
    
    def test_very_short_names(self):
        """Test very short names"""
        similarity = self.dedup.jaro_winkler_similarity("J", "J")
        self.assertEqual(similarity, 1.0)
        print("✅ Single character strings handled correctly")
    
    def test_special_characters_in_email(self):
        """Test special characters in email"""
        email = "john+tag@example.co.uk"
        comp = self.dedup.extract_email_components(email)
        self.assertIn('+tag', comp['prefix'])
        print(f"✅ Special characters in email handled: {email}")


if __name__ == '__main__':
    # Run tests with verbose output
    suite = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("UNIT TEST SUMMARY")
    print("="*70)
    print(f"Tests Run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success Rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    print("="*70)
    
    sys.exit(0 if result.wasSuccessful() else 1)
