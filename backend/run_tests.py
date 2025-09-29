#!/usr/bin/env python3
"""
Comprehensive API Test Runner
Runs all API tests and generates a report
"""
import subprocess
import sys
import os

def run_tests():
    """Run all API tests"""
    print("🚀 Running Financial Document Analyzer API Tests\n")

    # Set environment variable for mock database
    os.environ["MONGODB_URL"] = "mongodb://nonexistent:27017"

    try:
        # Run pytest with coverage
        cmd = [
            "python", "-m", "pytest",
            "tests/",
            "-v",
            "--tb=short",
            "--asyncio-mode=auto"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        print("📊 Test Results:")
        print("=" * 50)
        print(result.stdout)

        if result.stderr:
            print("\n⚠️  Warnings/Errors:")
            print("-" * 30)
            print(result.stderr)

        print("\n" + "=" * 50)

        if result.returncode == 0:
            print("✅ All tests passed!")
            return True
        else:
            print("❌ Some tests failed!")
            return False

    except FileNotFoundError:
        print("❌ pytest not found. Please install pytest:")
        print("   pip install pytest")
        return False
    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False

def run_specific_test(test_file):
    """Run a specific test file"""
    print(f"🎯 Running specific test: {test_file}\n")

    os.environ["MONGODB_URL"] = "mongodb://nonexistent:27017"

    try:
        cmd = [
            "python", "-m", "pytest",
            f"tests/{test_file}",
            "-v",
            "--tb=short",
            "--asyncio-mode=auto"
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        print(result.stdout)
        if result.stderr:
            print(result.stderr)

        return result.returncode == 0

    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_file = sys.argv[1]
        success = run_specific_test(test_file)
    else:
        success = run_tests()

    sys.exit(0 if success else 1)