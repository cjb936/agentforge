"""
Setup file for AgentForge CLI
"""

from setuptools import setup, find_packages

setup(
    name="agentforge-cli",
    version="1.0.0",
    description="Command-line interface for AgentForge",
    author="AgentForge",
    py_modules=["agentforge_cli"],
    install_requires=[
        "click>=8.0.0",
        "requests>=2.28.0",
    ],
    entry_points={
        "console_scripts": [
            "agentforge=agentforge_cli:cli",
        ],
    },
)

