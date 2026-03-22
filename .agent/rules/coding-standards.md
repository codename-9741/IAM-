# IAM Detection Project Coding Standards

- Always use absolute file paths in all configurations and references where required.
- **Never** hardcode credentials. Always read from environment variables via `python-dotenv`.
- Use **Conventional Commits** for all git messages (e.g., `feat(models): add isolation forest`, `fix(api): payload format`).
- Every Python function must have a docstring with `Args`, `Returns`, and `Raises`.
- All API responses must include `Content-Type: application/json`.
- Never write to `/tmp` or outside the workspace directory (`C:\Capstone Project\iam-detection`).
- Run `pytest tests/` after each phase and ensure tests pass and coverage is >= 80%.
- Log all model training runs to MLflow before saving model artifacts.
