#!/usr/bin/env python3
"""
Vietnam Criminal Law Advisor — Skill Packaging Script

This script packages the skill for distribution as a .skill file.
Validates, bundles, and creates the final package.
"""

import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, List
from datetime import datetime


class SkillPackager:
    """Packages skill for distribution."""

    def __init__(self, skill_root: Path):
        self.skill_root = skill_root
        self.temp_dir = None

    def load_config(self) -> Dict:
        """Load skill configuration."""
        config_file = self.skill_root / "config" / "skill-registry.json"
        if not config_file.exists():
            print("Error: skill-registry.json not found")
            return {}

        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def create_package_structure(self, target_dir: Path):
        """Create clean package structure."""
        # Directories to include
        dirs_to_copy = [
            "references",
            "config"
        ]

        # Files to include at root
        files_to_copy = [
            "SKILL.md",
            "CLAUDE.md",
            "README.md"
        ]

        # Copy directories
        for dir_name in dirs_to_copy:
            src = self.skill_root / dir_name
            dst = target_dir / dir_name
            if src.exists():
                shutil.copytree(src, dst)
                print(f"  Copied: {dir_name}/")

        # Copy files
        for file_name in files_to_copy:
            src = self.skill_root / file_name
            dst = target_dir / file_name
            if src.exists():
                shutil.copy2(src, dst)
                print(f"  Copied: {file_name}")

    def create_metadata(self, target_dir: Path, config: Dict):
        """Create package metadata file."""
        metadata = {
            "package": "vietnam-criminal-law-advisor",
            "version": config.get("skill", {}).get("version", "1.0.0"),
            "created": datetime.now().isoformat(),
            "description": config.get("skill", {}).get("description", ""),
            "author": config.get("skill", {}).get("author", ""),
            "contents": {
                "skill_file": "SKILL.md",
                "references": [
                    "references/penal-code-2015.md",
                    "references/criminal-procedure-code.md",
                    "references/elements-analysis.md",
                    "references/sentencing-guidelines.md",
                    "references/memo-templates.md",
                    "references/procedural-checklists.md"
                ],
                "config": [
                    "config/skill-registry.json",
                    "config/tools-schema.json",
                    "config/hooks-config.json"
                ]
            },
            "compatibility": config.get("skill", {}).get("compatibility", {}),
            "metadata": config.get("skill", {}).get("metadata", {})
        }

        metadata_file = target_dir / "skill-package.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)

        print(f"  Created: skill-package.json")

    def create_skill_file(self, target_dir: Path):
        """Create .skill file from directory."""
        skill_name = "vietnam-criminal-law-advisor"
        output_file = self.skill_root / f"{skill_name}.skill"

        with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in target_dir.rglob('*'):
                if file_path.is_file():
                    arcname = file_path.relative_to(target_dir)
                    zipf.write(file_path, arcname)

        print(f"\n✅ Created: {output_file}")
        return output_file

    def package(self):
        """Execute packaging process."""
        print("Packaging skill...")
        print(f"Skill root: {self.skill_root}")
        print("-" * 50)

        # Load configuration
        config = self.load_config()
        if not config:
            print("Error: Could not load skill configuration")
            return False

        # Create temporary directory for packaging
        self.temp_dir = Path(tempfile.mkdtemp(prefix="skill_package_"))

        try:
            # Create package structure
            print("\nCreating package structure...")
            self.create_package_structure(self.temp_dir)

            # Create metadata
            print("\nCreating metadata...")
            self.create_metadata(self.temp_dir, config)

            # Create .skill file
            print("\nCreating .skill file...")
            output_file = self.create_skill_file(self.temp_dir)

            print(f"\n✅ Package created successfully: {output_file}")
            print(f"Size: {output_file.stat().st_size / 1024:.1f} KB")

            return True

        except Exception as e:
            print(f"\n❌ Error during packaging: {e}")
            return False

        finally:
            # Cleanup temp directory
            if self.temp_dir and self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)

    def validate_before_package(self):
        """Run validation before packaging."""
        print("Running pre-package validation...")
        print("-" * 50)

        # Import validator
        try:
            from validate_skill import SkillValidator

            validator = SkillValidator(self.skill_root)
            success = validator.validate_all()

            if not success:
                print("\n⚠ Validation failed. Review errors before packaging.")
                response = input("Continue anyway? (y/N): ")
                if response.lower() != 'y':
                    return False

            return True

        except ImportError:
            print("Warning: Could not import validator, skipping validation")
            return True


def main():
    """Main entry point."""
    import argparse

    script_dir = Path(__file__).parent
    skill_root = script_dir.parent

    packager = SkillPackager(skill_root)

    parser = argparse.ArgumentParser(description='Package skill for distribution')
    parser.add_argument('--no-validate', action='store_true', help='Skip validation')
    parser.add_argument('--validate-only', action='store_true', help='Only run validation')

    args = parser.parse_args()

    if args.validate_only:
        success = packager.validate_before_package()
        sys.exit(0 if success else 1)
    elif args.no_validate:
        success = packager.package()
        sys.exit(0 if success else 1)
    else:
        # Validate first, then package
        if packager.validate_before_package():
            success = packager.package()
            sys.exit(0 if success else 1)
        else:
            sys.exit(1)


if __name__ == '__main__':
    main()
