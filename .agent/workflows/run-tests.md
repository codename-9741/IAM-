---
description: Run the pytest suite with coverage against the IAM Detection system
---
Run the full test suite and display coverage:
```bash
pytest tests/ -v --cov=. --cov-report=term
```
If coverage is < 80%, identify which modules need more tests and add them.
