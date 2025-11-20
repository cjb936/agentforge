#!/usr/bin/env python3
"""
Development utility scripts for AgentForge
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path


def run_command(cmd, check=True):
    """Run a shell command"""
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, check=check)
    return result.returncode == 0


def setup_dev_environment():
    """Set up development environment"""
    print("Setting up development environment...")
    
    # Check if .env exists
    if not Path(".env").exists():
        print("Creating .env from .env.example...")
        if Path(".env.example").exists():
            run_command("cp .env.example .env")
        else:
            print("Warning: .env.example not found")
    
    # Install backend dependencies
    print("\nInstalling backend dependencies...")
    os.chdir("backend")
    run_command("pip install -r requirements.txt")
    os.chdir("..")
    
    # Install frontend dependencies
    print("\nInstalling frontend dependencies...")
    os.chdir("frontend")
    run_command("npm install")
    os.chdir("..")
    
    print("\n✅ Development environment setup complete!")


def run_tests(coverage=False):
    """Run test suite"""
    print("Running tests...")
    os.chdir("backend")
    
    cmd = "pytest"
    if coverage:
        cmd += " --cov=. --cov-report=html --cov-report=term"
    
    run_command(cmd)
    os.chdir("..")
    print("\n✅ Tests complete!")


def format_code():
    """Format code with black and ruff"""
    print("Formatting code...")
    os.chdir("backend")
    
    print("Running black...")
    run_command("black .")
    
    print("Running ruff...")
    run_command("ruff check --fix .")
    
    os.chdir("..")
    print("\n✅ Code formatted!")


def lint_code():
    """Lint code"""
    print("Linting code...")
    os.chdir("backend")
    
    print("Running ruff...")
    run_command("ruff check .")
    
    print("Running mypy...")
    run_command("mypy . --ignore-missing-imports")
    
    os.chdir("..")
    print("\n✅ Linting complete!")


def check_database():
    """Check database connection"""
    print("Checking database connection...")
    # This would require database connection logic
    print("✅ Database check (placeholder)")


def generate_migration(message):
    """Generate a new database migration"""
    print(f"Generating migration: {message}")
    os.chdir("backend")
    run_command(f'alembic revision --autogenerate -m "{message}"')
    os.chdir("..")
    print("\n✅ Migration generated!")


def apply_migrations():
    """Apply database migrations"""
    print("Applying migrations...")
    os.chdir("backend")
    run_command("alembic upgrade head")
    os.chdir("..")
    print("\n✅ Migrations applied!")


def main():
    parser = argparse.ArgumentParser(description="AgentForge development utilities")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Setup command
    subparsers.add_parser("setup", help="Set up development environment")
    
    # Test command
    test_parser = subparsers.add_parser("test", help="Run tests")
    test_parser.add_argument("--coverage", action="store_true", help="Generate coverage report")
    
    # Format command
    subparsers.add_parser("format", help="Format code")
    
    # Lint command
    subparsers.add_parser("lint", help="Lint code")
    
    # Database commands
    db_parser = subparsers.add_parser("db", help="Database operations")
    db_subparsers = db_parser.add_subparsers(dest="db_command")
    db_subparsers.add_parser("check", help="Check database connection")
    db_subparsers.add_parser("migrate", help="Apply migrations")
    migrate_parser = db_subparsers.add_parser("create-migration", help="Create new migration")
    migrate_parser.add_argument("message", help="Migration message")
    
    args = parser.parse_args()
    
    if args.command == "setup":
        setup_dev_environment()
    elif args.command == "test":
        run_tests(coverage=args.coverage)
    elif args.command == "format":
        format_code()
    elif args.command == "lint":
        lint_code()
    elif args.command == "db":
        if args.db_command == "check":
            check_database()
        elif args.db_command == "migrate":
            apply_migrations()
        elif args.db_command == "create-migration":
            generate_migration(args.message)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

