#!/usr/bin/env python3
"""
Sync commands and skills from projects to agent config directories.

This script reads imports.json, loads .toolrc from each project,
and uses the appropriate adapter to copy commands/skills to agent
configuration directories.
"""

import json
import sys
from pathlib import Path
from typing import Any

# Add parent directory to path to import adapters
sys.path.insert(0, str(Path(__file__).parent.parent))

from adapters.passthrough import PassthroughAdapter


def load_imports(imports_file: Path) -> dict[str, Any]:
    """Load the imports.json configuration file."""
    with open(imports_file) as f:
        return json.load(f)


def load_toolrc(project_path: Path) -> dict[str, Any]:
    """Load a project's .toolrc file."""
    toolrc_file = project_path / ".toolrc"
    if not toolrc_file.exists():
        return {}

    with open(toolrc_file) as f:
        return json.load(f)


def sync_project(project: dict[str, Any], adapter: PassthroughAdapter) -> None:
    """
    Sync a single project's commands and skills.

    Args:
        project: Project definition from imports.json
        adapter: Adapter to use for copying files
    """
    project_path = Path(project["path"]).expanduser()

    if not project_path.exists():
        print(f"✗ Project path not found: {project_path}")
        return

    # Load .toolrc
    toolrc = load_toolrc(project_path)
    if not toolrc:
        print(f"✗ No .toolrc found in: {project_path}")
        return

    print(f"\n📦 Syncing: {project['name']}")
    print(f"   Path: {project_path}")

    # Get commands and skills from .toolrc
    commands = toolrc.get("commands", [])
    skills = toolrc.get("skills", [])

    if not commands and not skills:
        print("   (no commands or skills to sync)")
        return

    # Sync using adapter
    adapter.sync_project(project_path, commands, skills)


def main() -> None:
    """Main entry point for the sync script."""
    # Determine script location
    script_dir = Path(__file__).parent
    context_dir = script_dir.parent

    # Load imports.json
    imports_file = context_dir / "imports.json"
    if not imports_file.exists():
        print(f"✗ imports.json not found: {imports_file}")
        sys.exit(1)

    imports = load_imports(imports_file)

    # Get adapter configuration
    adapter_config = imports.get("adapters", {}).get("claude-code", {})
    output_dir = adapter_config.get("output_dir", "~/.claude")

    # Create adapter
    adapter = PassthroughAdapter(output_dir)

    print("=" * 60)
    print("Agent Context Sync - Claude Code")
    print("=" * 60)
    print(f"Output directory: {adapter.output_dir}")

    # Sync each enabled project
    for project in imports.get("projects", []):
        if not project.get("enabled", True):
            print(f"\n⊘ Skipping disabled project: {project['name']}")
            continue

        try:
            sync_project(project, adapter)
        except Exception as e:
            print(f"✗ Error syncing {project['name']}: {e}")

    print("\n" + "=" * 60)
    print("✓ Sync complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
