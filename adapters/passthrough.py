"""
Passthrough adapter for Claude Code format.

Since commands and skills are stored in Claude Code format in projects,
this adapter simply copies them as-is to the Claude config directory.
"""

import shutil
from pathlib import Path
from typing import Optional


class PassthroughAdapter:
    """Adapter that copies Claude Code format files without modification."""

    def __init__(self, output_dir: str = "~/.claude"):
        """
        Initialize the passthrough adapter.

        Args:
            output_dir: Directory where Claude Code stores its configuration
        """
        self.output_dir = Path(output_dir).expanduser()
        self.commands_dir = self.output_dir / "commands"
        self.skills_dir = self.output_dir / "skills"

    def ensure_directories(self) -> None:
        """Ensure output directories exist."""
        self.commands_dir.mkdir(parents=True, exist_ok=True)
        self.skills_dir.mkdir(parents=True, exist_ok=True)

    def copy_command(self, source_file: Path, command_name: str) -> None:
        """
        Copy a command file to Claude config directory.

        Args:
            source_file: Path to the command markdown file
            command_name: Name of the command (used for the output filename)
        """
        dest_file = self.commands_dir / f"{command_name}.md"
        shutil.copy2(source_file, dest_file)
        print(f"  ✓ Copied command: {command_name} -> {dest_file}")

    def copy_skill(self, source_dir: Path, skill_name: str) -> None:
        """
        Copy a skill directory to Claude config directory.

        Args:
            source_dir: Path to the skill directory
            skill_name: Name of the skill (used for the output directory name)
        """
        dest_dir = self.skills_dir / skill_name

        # Remove existing skill directory if it exists
        if dest_dir.exists():
            shutil.rmtree(dest_dir)

        # Copy the entire skill directory
        shutil.copytree(source_dir, dest_dir)
        print(f"  ✓ Copied skill: {skill_name} -> {dest_dir}")

    def sync_project(
        self,
        project_path: Path,
        commands: list[dict],
        skills: list[dict]
    ) -> None:
        """
        Sync commands and skills from a project.

        Args:
            project_path: Path to the project directory
            commands: List of command definitions from .toolrc
            skills: List of skill definitions from .toolrc
        """
        self.ensure_directories()

        # Copy commands
        for cmd in commands:
            cmd_file = project_path / cmd["file"]
            if cmd_file.exists():
                self.copy_command(cmd_file, cmd["name"])
            else:
                print(f"  ✗ Command file not found: {cmd_file}")

        # Copy skills
        for skill in skills:
            skill_dir = project_path / skill["directory"]
            if skill_dir.exists():
                self.copy_skill(skill_dir, skill["name"])
            else:
                print(f"  ✗ Skill directory not found: {skill_dir}")
