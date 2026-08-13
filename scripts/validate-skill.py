#!/usr/bin/env python3
"""
Vietnam Criminal Law Advisor — Skill Validation Script

This script validates the skill structure and content against production standards.
Run before packaging or after making changes to ensure quality.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Any
import re

class SkillValidator:
    """Validates skill structure and content quality."""

    def __init__(self, skill_root: Path):
        self.skill_root = skill_root
        self.errors = []
        self.warnings = []
        self.passed_checks = 0

    def validate_all(self) -> bool:
        """Run all validation checks."""
        print("Starting skill validation...")
        print(f"Skill root: {self.skill_root}")
        print("-" * 50)

        # Structure validation
        self.validate_structure()

        # Content validation
        self.validate_skill_md()
        self.validate_references()
        self.validate_config()
        self.validate_evals()

        # Report results
        self.print_results()

        return len(self.errors) == 0

    def validate_structure(self):
        """Validate required directory structure."""
        print("\n[1/5] Validating directory structure...")

        required_dirs = [
            "config",
            "references",
            "scripts",
            "assets",
            "evals"
        ]

        required_files = [
            "SKILL.md",
            "CLAUDE.md",
            "README.md",
            "PROJECT-detail.md",
            "config/skill-registry.json",
            "config/tools-schema.json",
            "config/hooks-config.json",
            "evals/evals.json"
        ]

        for dir_path in required_dirs:
            full_path = self.skill_root / dir_path
            if full_path.exists() and full_path.is_dir():
                self.passed_checks += 1
            else:
                self.errors.append(f"Missing required directory: {dir_path}")

        for file_path in required_files:
            full_path = self.skill_root / file_path
            if full_path.exists() and full_path.is_file():
                self.passed_checks += 1
            else:
                self.errors.append(f"Missing required file: {file_path}")

        # Check reference files exist
        required_refs = [
            "references/penal-code-2015.md",
            "references/criminal-procedure-code.md",
            "references/elements-analysis.md",
            "references/sentencing-guidelines.md",
            "references/memo-templates.md",
            "references/procedural-checklists.md"
        ]

        for ref_path in required_refs:
            full_path = self.skill_root / ref_path
            if full_path.exists():
                self.passed_checks += 1
            else:
                self.errors.append(f"Missing reference file: {ref_path}")

        print(f"  Structure check: {self.passed_checks} items passed")

    def validate_skill_md(self):
        """Validate SKILL.md content."""
        print("\n[2/5] Validating SKILL.md content...")

        skill_md = self.skill_root / "SKILL.md"
        if not skill_md.exists():
            self.errors.append("SKILL.md not found")
            return

        content = skill_md.read_text(encoding='utf-8')

        # Check for frontmatter
        if not content.startswith('---'):
            self.errors.append("SKILL.md missing frontmatter (---)")
        else:
            self.passed_checks += 1

        # Check required frontmatter fields
        required_fields = ['name:', 'description:', 'compatibility:']
        for field in required_fields:
            if field in content[:500]:  # Check in frontmatter area
                self.passed_checks += 1
            else:
                self.errors.append(f"SKILL.md missing frontmatter field: {field}")

        # Check for disclaimer requirement
        if 'disclaimer' in content.lower() or 'standing disclaimer' in content.lower():
            self.passed_checks += 1
        else:
            self.warnings.append("SKILL.md should explicitly mention disclaimer requirement")

        # Check for key content sections
        required_sections = [
            '## Scope',
            '## Core Methodologies',
            '## Output Formats'
        ]

        for section in required_sections:
            if section in content:
                self.passed_checks += 1
            else:
                self.warnings.append(f"SKILL.md may be missing section: {section}")

        # Check length (should be substantive)
        word_count = len(content.split())
        if word_count > 500:
            self.passed_checks += 1
        else:
            self.warnings.append(f"SKILL.md seems short ({word_count} words)")

        print(f"  SKILL.md check: {self.passed_checks} items passed")

    def validate_references(self):
        """Validate reference files have required content."""
        print("\n[3/5] Validating reference files...")

        ref_files = {
            "references/penal-code-2015.md": ["Article 1", "Article 123", "Chapter"],
            "references/criminal-procedure-code.md": ["Article 1", "Article 6", "investigation"],
            "references/elements-analysis.md": ["subjective element", "objective element", "four-element"],
            "references/sentencing-guidelines.md": ["Article 53", "aggravating", "mitigating"],
            "references/memo-templates.md": ["IRAC", "Issue", "Rule", "Analysis", "Conclusion"],
            "references/procedural-checklists.md": ["CPC", "investigation", "trial", "compliance"]
        }

        for ref_file, required_terms in ref_files.items():
            full_path = self.skill_root / ref_file
            if not full_path.exists():
                continue

            content = full_path.read_text(encoding='utf-8').lower()

            terms_found = sum(1 for term in required_terms if term.lower() in content)
            if terms_found >= len(required_terms) * 0.5:  # At least half required terms
                self.passed_checks += 1
            else:
                self.warnings.append(f"{ref_file} may be missing key content")

        print(f"  References check: {self.passed_checks} items passed")

    def validate_config(self):
        """Validate configuration files."""
        print("\n[4/5] Validating configuration files...")

        config_files = {
            "config/skill-registry.json": ["skill", "name", "version", "sub_skills"],
            "config/tools-schema.json": ["tools", "analyze_elements", "input", "output"],
            "config/hooks-config.json": ["hooks", "pre_analysis", "post_analysis"]
        }

        for config_file, required_keys in config_files.items():
            full_path = self.skill_root / config_file
            if not full_path.exists():
                continue

            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                keys_found = sum(1 for key in required_keys if key in str(data).lower())
                if keys_found >= len(required_keys) * 0.5:
                    self.passed_checks += 1
                else:
                    self.warnings.append(f"{config_file} may be missing required keys")

            except json.JSONDecodeError as e:
                self.errors.append(f"{config_file} has JSON error: {e}")

        print(f"  Configuration check: {self.passed_checks} items passed")

    def validate_evals(self):
        """Validate test cases."""
        print("\n[5/5] Validating test cases...")

        evals_file = self.skill_root / "evals/evals.json"
        if not evals_file.exists():
            self.errors.append("evals/evals.json not found")
            return

        try:
            with open(evals_file, 'r', encoding='utf-8') as f:
                evals_data = json.load(f)

            # Check structure
            if 'evals' in evals_data and isinstance(evals_data['evals'], list):
                self.passed_checks += 1
            else:
                self.errors.append("evals.json missing 'evals' array")

            # Check minimum test count
            eval_count = len(evals_data.get('evals', []))
            if eval_count >= 3:
                self.passed_checks += 1
            else:
                self.warnings.append(f"Only {eval_count} test cases; recommend at least 5")

            # Check test case structure
            for i, eval_case in enumerate(evals_data.get('evals', [])):
                required_fields = ['id', 'name', 'prompt', 'expected_output', 'assertions']
                missing_fields = [f for f in required_fields if f not in eval_case]
                if missing_fields:
                    self.warnings.append(f"Test case {i+1} missing fields: {missing_fields}")

            print(f"  Test cases: {eval_count} found")

        except json.JSONDecodeError as e:
            self.errors.append(f"evals.json has JSON error: {e}")

    def print_results(self):
        """Print validation results."""
        print("\n" + "=" * 50)
        print("VALIDATION RESULTS")
        print("=" * 50)

        print(f"\nPassed checks: {self.passed_checks}")
        print(f"Warnings: {len(self.warnings)}")
        print(f"Errors: {len(self.errors)}")

        if self.warnings:
            print("\n⚠ WARNINGS:")
            for warning in self.warnings:
                print(f"  - {warning}")

        if self.errors:
            print("\n❌ ERRORS:")
            for error in self.errors:
                print(f"  - {error}")
        else:
            print("\n✅ No critical errors found!")

        if len(self.errors) == 0:
            print("\n✅ Skill validation PASSED")
            return 0
        else:
            print("\n❌ Skill validation FAILED")
            return 1


def main():
    """Main entry point."""
    # Get script directory
    script_dir = Path(__file__).parent
    skill_root = script_dir.parent

    validator = SkillValidator(skill_root)
    success = validator.validate_all()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
