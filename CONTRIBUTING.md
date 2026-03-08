# Contributing to LB2Python

Thank you for your interest in contributing to LB2Python! This document provides guidelines for contributing to the project.

## Code of Conduct

Be respectful and constructive in all interactions. We're building this together!

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in the issues
2. If not, create a new issue with:
   - A clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - LB code sample that triggers the bug
   - Generated Python code (if applicable)
   - Python version and OS

### Suggesting Features

1. Check if the feature has already been suggested
2. Create a new issue with:
   - Clear description of the feature
   - Why it would be useful
   - Example LB code showing the feature
   - How it might be implemented (optional)

### Pull Requests

1. Fork the repository
2. Create a new branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass: `pytest`
6. Update documentation if needed
7. Commit with clear messages
8. Push to your fork
9. Create a pull request

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/lb2python.git
cd lb2python

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
flake8 lb2python/
black --check lb2python/

# Type checking
mypy lb2python/
```

## Coding Standards

### Python Code

- Follow PEP 8 style guide
- Use type hints where appropriate
- Write docstrings for public functions
- Keep functions focused and small
- Add tests for new functionality

### Grammar Changes

When modifying `grammar.lark`:
- Test with multiple LB code samples
- Consider edge cases
- Document any LB version-specific behavior
- Update the transformer accordingly

### Adding Built-in Functions

1. Add to `BUILTIN_FUNCTIONS` dict in `codegen.py`
2. If complex behavior needed, add to `runtime/basic_runtime.py`
3. Add test case in `tests/test_codegen.py` or `tests/test_runtime.py`
4. Document in README.md

### Adding GUI Features

1. Add to `runtime/gui_runtime.py`
2. Consider tkinter compatibility
3. Test on multiple platforms if possible
4. Add example in `examples/`

## Testing Guidelines

### Unit Tests

```python
def test_my_feature(self):
    """Test description"""
    code = 'LB code here'
    parser = LBParser()
    tree = parser.parse(code)
    # ... assertions
```

### Integration Tests

Test end-to-end transpilation:
1. Parse LB code
2. Transform to AST
3. Generate Python
4. (Optional) Execute Python and verify output

### Test Coverage

Aim for high coverage of:
- Parser (edge cases, errors)
- Code generator (all node types)
- Runtime functions

## Documentation

Update documentation when:
- Adding new features
- Changing behavior
- Fixing bugs that affect usage

Documentation locations:
- `README.md` - User-facing documentation
- Docstrings in code - API documentation
- `examples/` - Working examples

## Commit Messages

Use clear, descriptive commit messages:

```
feat: Add support for ON TIMER
fix: Correct array indexing in nested loops
docs: Update README with GUI examples
test: Add tests for string functions
refactor: Simplify expression parsing
```

## Questions?

- Open an issue for questions
- Check existing documentation
- Review closed issues for similar questions

Thank you for contributing!
