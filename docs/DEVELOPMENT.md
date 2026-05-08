<!-- generated-by: gsd-doc-writer -->

# Development

## Local Setup

1. Fork and clone the repository:
```bash
git clone <your-fork-url>
cd windsurf-project-2
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install Playwright browser:
```bash
playwright install chromium
```

5. Copy environment template:
```bash
cp .env.example .env
# Edit .env with your test credentials
```

## Build Commands

No build commands are required for this project. The script runs directly with Python.

## Code Style

This project does not currently use any linting or formatting tools. No code style enforcement is configured.

## Branch Conventions

No branch conventions are documented. Use standard Git branching practices.

## PR Process

No PR process is documented. Follow standard Git workflow:
1. Create a feature branch
2. Make your changes
3. Commit with descriptive messages
4. Push to your fork
5. Open a pull request
