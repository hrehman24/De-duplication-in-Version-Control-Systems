# 🚀 QUICK START GUIDE - Running Tests
---

## ⚡ Quick Commands

### Run All Tests (Recommended)
```powershell
python run_all_tests.py
```

### Run Individual Suites
```powershell
python test_unit.py                    # Unit tests (13 cases)
python test_integration.py             # Integration tests (12 cases)
python test_system.py                  # System tests (15 cases)
```

---

## 📊 Test Summary

| Suite | File | Tests | Topics |
|-------|------|-------|--------|
| Unit | test_unit.py | 13 | Core functions, similarity, conditions |
| Integration | test_integration.py | 12 | Git mining, heuristic, pipeline |
| System | test_system.py | 15 | End-to-end, performance, robustness |

---

## ✅ Expected Result

```
================================================================================
COMPREHENSIVE TEST SUITE - DEVELOPER DE-DUPLICATION PROJECT
================================================================================

Total Passed: 30 ✅
Total Failed: 0 ❌
Overall Pass Rate: 100.0%

✅ ALL TESTS PASSED!
The Developer De-duplication implementation is production-ready.
```

---

---

## 🎯 What Each Test Suite Tests

### test_unit.py (13 tests)
- ✅ Levenshtein/Jaro-Winkler similarity
- ✅ Bird heuristic conditions (C1, C2, C3)
- ✅ Name/email component extraction
- ✅ Accent removal and Unicode
- ✅ Edge cases (empty strings, special chars)

### test_integration.py (12 tests)
- ✅ Git data extraction (mining)
- ✅ Unicode name handling
- ✅ Heuristic application to developer pairs
- ✅ Evaluation pipeline
- ✅ JSON output validation
- ✅ Fuzzy phonetic matching

### test_system.py (15 tests)
- ✅ End-to-end analysis pipeline
- ✅ Performance metrics (time & memory)
- ✅ Reproducibility of results
- ✅ Scalability testing
- ✅ Data integrity verification
- ✅ Output validation

---


### Issue: ModuleNotFoundError: psutil
- psutil is optional for memory testing
- Tests will run without it
- To install: `pip install psutil`

### Issue: UnicodeDecodeError
- Set environment variable: `$env:PYTHONIOENCODING="utf-8"`
- Then run tests again

---

## 🎯 Next Steps

1. **Run tests:**
   ```powershell
   python run_all_tests.py
   ```

2. **Check results** - Should see ✅ ALL TESTS PASSED
