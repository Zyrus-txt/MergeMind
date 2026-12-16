
## Development Status

MergeMind is currently under active development.

### Completed

- Project initialization and environment setup
- Modular FastAPI backend
- GitHub REST API integration
- Repository URL validation
- Repository metadata retrieval
- Programming language analysis
- Repository file tree retrieval
- GitHub API error and rate-limit handling
- Credential isolation
- Repository response validation
- Repository limitation warnings
- 59 automated test cases

### Upcoming

- Source code retrieval
- Static code analysis engine
- Security vulnerability detection
- Code complexity measurement
- Dependency analysis
- Risk scoring engine
- MongoDB integration
- React dashboard
- Full-stack integration and deployment

## Technical Documentation

- [GitHub Integration](docs/github-integration.md)

## Testing

From the backend directory:

    python -m pytest -q

## Code Quality

From the backend directory:

    python -m ruff check app tests
