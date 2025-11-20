# Contributing to AgentForge

Thank you for your interest in contributing to AgentForge! This document provides guidelines and instructions for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/agentforge.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes
6. Submit a pull request

## Development Setup

See `docs/QUICKSTART.md` for detailed setup instructions.

Quick setup:
```bash
./scripts/setup.sh
```

## Code Style

### Python (Backend)

- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use `black` for formatting: `black backend/`
- Use `ruff` for linting: `ruff check backend/`

### TypeScript (Frontend)

- Follow ESLint rules
- Use TypeScript strict mode
- Maximum line length: 100 characters
- Format with Prettier (if configured)

## Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Pull Request Process

1. Update documentation if needed
2. Add tests for new features
3. Ensure all tests pass
4. Update CHANGELOG.md
5. Submit PR with clear description

## Commit Messages

Follow conventional commits:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `style:` Code style changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

Example: `feat: Add Slack integration`

## Code Review

- All PRs require review
- Address review comments
- Keep PRs focused and small
- Respond to feedback promptly

## Questions?

- GitHub Issues: [Create an issue](https://github.com/agentforge/issues)
- Email: dev@agentforge.com

Thank you for contributing! 🚀

