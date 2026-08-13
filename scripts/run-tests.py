#!/usr/bin/env python3
"""
Vietnam Criminal Law Advisor — Test Execution Script

This script runs test cases from evals/evals.json and generates reports.
Integrates with Claude Code or Claude.ai for test execution.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
import subprocess


class TestRunner:
    """Runs and manages test cases for the skill."""

    def __init__(self, skill_root: Path):
        self.skill_root = skill_root
        self.evals_file = skill_root / "evals" / "evals.json"
        self.results_dir = skill_root / "evals" / "results"
        self.results_dir.mkdir(exist_ok=True)

    def load_evals(self) -> List[Dict]:
        """Load test cases from evals.json."""
        if not self.evals_file.exists():
            print(f"Error: {self.evals_file} not found")
            return []

        with open(self.evals_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return data.get('evals', [])

    def print_test_summary(self):
        """Print summary of available tests."""
        evals = self.load_evals()

        if not evals:
            print("No test cases found")
            return

        print(f"Found {len(evals)} test cases:")
        print("-" * 50)

        for i, eval_case in enumerate(evals, 1):
            print(f"\n{i}. {eval_case.get('name', 'Unnamed')}")
            print(f"   ID: {eval_case.get('id', 'N/A')}")
            print(f"   Assertions: {len(eval_case.get('assertions', []))}")

    def run_test_manually(self, test_id: int):
        """Prompt for manual test execution."""
        evals = self.load_evals()

        test_case = next((e for e in evals if e['id'] == test_id), None)
        if not test_case:
            print(f"Test case {test_id} not found")
            return

        print(f"\n{'='*50}")
        print(f"Test Case: {test_case.get('name')}")
        print(f"{'='*50}\n")

        print("PROMPT:")
        print("-" * 50)
        print(test_case['prompt'])
        print("-" * 50)

        print("\nExpected Output:")
        print(test_case.get('expected_output', 'Not specified'))

        print("\nAssertions to check:")
        for i, assertion in enumerate(test_case.get('assertions', []), 1):
            print(f"\n{i}. {assertion.get('name', 'Unnamed')}")
            print(f"   {assertion.get('description', '')}")

        print("\n" + "=" * 50)
        print("To run this test:")
        print("1. Use the PROMPT above with Claude Code/Claude.ai")
        print("2. Review the output against expected output")
        print("3. Check each assertion manually")
        print("4. Record results using --record-results")

    def create_test_results_template(self, test_id: int):
        """Create a template for recording test results."""
        evals = self.load_evals()
        test_case = next((e for e in evals if e['id'] == test_id), None)

        if not test_case:
            print(f"Test case {test_id} not found")
            return

        timestamp = datetime.now().isoformat()
        template = {
            "test_id": test_id,
            "test_name": test_case.get('name'),
            "timestamp": timestamp,
            "assertions": []
        }

        for assertion in test_case.get('assertions', []):
            template['assertions'].append({
                "name": assertion.get('name'),
                "description": assertion.get('description'),
                "passed": None,  # To be filled
                "notes": ""
            })

        # Save template
        result_file = self.results_dir / f"test_{test_id}_{timestamp.replace(':', '-')}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(template, f, indent=2)

        print(f"\nResults template created: {result_file}")
        print("Edit this file to record test results.")

    def generate_report(self):
        """Generate a summary report from results."""
        result_files = list(self.results_dir.glob("test_*.json"))

        if not result_files:
            print("No test results found")
            return

        total_assertions = 0
        passed_assertions = 0

        print("\n" + "=" * 50)
        print("TEST RESULTS SUMMARY")
        print("=" * 50)

        for result_file in sorted(result_files):
            with open(result_file, 'r', encoding='utf-8') as f:
                result = json.load(f)

            print(f"\nTest: {result.get('test_name', 'Unknown')}")
            print(f"Timestamp: {result.get('timestamp', 'Unknown')}")

            test_passed = 0
            test_total = len(result.get('assertions', []))

            for assertion in result.get('assertions', []):
                total_assertions += 1
                status = assertion.get('passed')
                if status is True:
                    passed_assertions += 1
                    test_passed += 1
                    print(f"  ✅ {assertion.get('name')}")
                elif status is False:
                    print(f"  ❌ {assertion.get('name')}")
                else:
                    print(f"  ⏸ {assertion.get('name')} (not evaluated)")

            print(f"  Score: {test_passed}/{test_total}")

        print("\n" + "=" * 50)
        print(f"Overall: {passed_assertions}/{total_assertions} assertions passed")
        if total_assertions > 0:
            pass_rate = (passed_assertions / total_assertions) * 100
            print(f"Pass Rate: {pass_rate:.1f}%")
        print("=" * 50)


def main():
    """Main entry point."""
    import argparse

    script_dir = Path(__file__).parent
    skill_root = script_dir.parent

    runner = TestRunner(skill_root)

    parser = argparse.ArgumentParser(description='Run skill tests')
    parser.add_argument('--list', action='store_true', help='List all test cases')
    parser.add_argument('--run', type=int, metavar='ID', help='Run specific test by ID')
    parser.add_argument('--report', action='store_true', help='Generate test report')
    parser.add_argument('--template', type=int, metavar='ID', help='Create results template for test')

    args = parser.parse_args()

    if args.list:
        runner.print_test_summary()
    elif args.run:
        runner.run_test_manually(args.run)
    elif args.template:
        runner.create_test_results_template(args.template)
    elif args.report:
        runner.generate_report()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
