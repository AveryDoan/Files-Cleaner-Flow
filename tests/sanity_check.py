import sys
import os
from pathlib import Path
from datetime import datetime

# Add src to path for direct testing
sys.path.append(os.getcwd())

from src.engine.scanner import FileSystemScanner
from src.engine.rules import RulesEngine
from src.engine.python_detector import PythonDetector

def test_hard_exclusions():
    print("Testing Hard Exclusions...")
    scanner = FileSystemScanner()
    should_be_excluded = ["/System", "/private/var/db", "/Volumes"]
    for path in should_be_excluded:
        if scanner.is_excluded(path):
            print(f"✅ Correctly excluded: {path}")
        else:
            print(f"❌ FAILED to exclude: {path}")

def test_rule_priority():
    print("\nTesting Rule Priority...")
    # Create a temporary rules file for testing
    test_rules_path = "tests/test_rules.yaml"
    os.makedirs("tests", exist_ok=True)
    with open(test_rules_path, "w") as f:
        f.write("""
rules:
  - name: "Low Priority Generic"
    priority: 100
    path_regex: ".*"
    category: "Generic"
    risk: "REVIEW"
  - name: "High Priority Specific"
    priority: 10
    path_starts_with: "/tmp/high_priority"
    category: "Specific"
    risk: "SAFE"
""")
    
    engine = RulesEngine(test_rules_path)
    
    # Test high priority match
    metadata = {
        "path": "/tmp/high_priority/file.txt",
        "atime": datetime.now(),
        "mtime": datetime.now()
    }
    classification = engine.classify(metadata)
    if classification['rule_name'] == "High Priority Specific":
        print("✅ Correctly matched high priority specific rule.")
    else:
        print(f"❌ FAILED: matched {classification['rule_name']} instead.")

    # Test default/low priority match
    metadata = {
        "path": "/some/other/path/file.txt",
        "atime": datetime.now(),
        "mtime": datetime.now()
    }
    classification = engine.classify(metadata)
    if classification['rule_name'] == "Low Priority Generic":
        print("✅ Correctly matched low priority generic rule.")
    else:
        print(f"❌ FAILED: matched {classification['rule_name']} instead.")

if __name__ == "__main__":
    test_hard_exclusions()
    test_rule_priority()
