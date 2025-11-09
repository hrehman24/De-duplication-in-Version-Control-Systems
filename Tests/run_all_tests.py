import unittest
import sys
import os
from pathlib import Path
from io import StringIO

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import all test modules
from Tests import test_unit, test_integration, test_system, test_robustness_acceptance


class TestRunner:
    """Orchestrates test execution and reporting"""
    
    def __init__(self):
        """Initialize test runner"""
        self.results = {}
        self.total_passed = 0
        self.total_failed = 0
        self.total_errors = 0
        self.total_tests = 0
    
    def run_all_tests(self):
        """Run all test suites"""
        print("\n" + "="*80)
        print("COMPREHENSIVE TEST SUITE - DEVELOPER DE-DUPLICATION PROJECT")
        print("="*80)
        print()
        
        test_suites = [
            ('Unit Tests', test_unit),
            ('Integration Tests', test_integration),
            ('System Tests', test_system),
            ('Robustness & Acceptance Tests', test_robustness_acceptance),
        ]
        
        for suite_name, test_module in test_suites:
            self._run_test_suite(suite_name, test_module)
        
        self._print_overall_summary()
    
    def _run_test_suite(self, suite_name, test_module):
        """Run a single test suite"""
        print(f"\n{'='*80}")
        print(f"RUNNING: {suite_name}")
        print(f"{'='*80}\n")
        
        # Create test suite
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromModule(test_module)
        
        # Run tests
        stream = StringIO()
        runner = unittest.TextTestRunner(stream=stream, verbosity=2)
        result = runner.run(suite)
        
        # Print output
        print(stream.getvalue())
        
        # Collect results
        passed = result.testsRun - len(result.failures) - len(result.errors)
        self.results[suite_name] = {
            'total': result.testsRun,
            'passed': passed,
            'failed': len(result.failures),
            'errors': len(result.errors),
        }
        
        self.total_tests += result.testsRun
        self.total_passed += passed
        self.total_failed += len(result.failures)
        self.total_errors += len(result.errors)
        
        # Print suite summary
        self._print_suite_summary(suite_name, result)
    
    def _print_suite_summary(self, suite_name, result):
        """Print summary for a single test suite"""
        passed = result.testsRun - len(result.failures) - len(result.errors)
        pass_rate = (passed / result.testsRun * 100) if result.testsRun > 0 else 0
        
        print(f"\n{suite_name} Results:")
        print(f"  Total:  {result.testsRun}")
        print(f"  Passed: {passed} ✅")
        print(f"  Failed: {len(result.failures)} ❌")
        print(f"  Errors: {len(result.errors)} ⚠️")
        print(f"  Pass Rate: {pass_rate:.1f}%")
        
        if len(result.failures) > 0:
            print(f"\n  Failures:")
            for test, traceback in result.failures:
                print(f"    - {test}")
        
        if len(result.errors) > 0:
            print(f"\n  Errors:")
            for test, traceback in result.errors:
                print(f"    - {test}")
    
    def _print_overall_summary(self):
        """Print overall test summary"""
        print("\n" + "="*80)
        print("OVERALL TEST SUMMARY")
        print("="*80)
        
        print(f"\nTotal Tests Run: {self.total_tests}")
        print(f"Total Passed:   {self.total_passed} ✅")
        print(f"Total Failed:   {self.total_failed} ❌")
        print(f"Total Errors:   {self.total_errors} ⚠️")
        
        if self.total_tests > 0:
            pass_rate = (self.total_passed / self.total_tests * 100)
            print(f"Overall Pass Rate: {pass_rate:.1f}%")
        
        print(f"\nDetailed Results by Suite:")
        for suite_name, results in self.results.items():
            total = results['total']
            passed = results['passed']
            pass_rate = (passed / total * 100) if total > 0 else 0
            status = "✅ PASS" if results['failed'] == 0 and results['errors'] == 0 else "❌ ISSUES"
            print(f"  {suite_name:<40} {passed:>3}/{total:<3} ({pass_rate:>5.1f}%) {status}")
        
        # Final status
        print(f"\n{'='*80}")
        if self.total_failed == 0 and self.total_errors == 0:
            print("✅ ALL TESTS PASSED!")
            print("The Developer De-duplication implementation is production-ready.")
        else:
            print("⚠️  SOME TESTS FAILED - Please review above for details")
        print("="*80)


def main():
    """Main entry point"""
    runner = TestRunner()
    
    try:
        runner.run_all_tests()
        sys.exit(0 if runner.total_failed == 0 and runner.total_errors == 0 else 1)
    except KeyboardInterrupt:
        print("\n\nTest execution interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error during test execution: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
