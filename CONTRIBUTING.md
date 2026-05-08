# Contributing to SmartTasker AI

Thank you for considering contributing — this guide explains how to make high-quality contributions that are easy to review.

1. Feature requests & issues

- Open an issue that describes the problem or feature, include steps to reproduce and expected behaviour.

2. Branches & commits

- Branch from `main` using a short, descriptive name: `feature/ai-improvement` or `fix/login-bug`.
- Keep commits focused and atomic. Use imperative commit messages: `Add tests for task recurrence`.
- Rebase/squash small fixups before creating a PR.

3. Pull requests

- Target `main` branch and include a clear description of changes and testing performed.
- Link to any related issues.
- Add changelog entry in `CHANGELOG.md` under `Unreleased`.

4. Tests

- Add unit tests for bug fixes and new features.
- Run `python manage.py test` locally and ensure tests pass on CI.

5. Code style

- Follow PEP8. We recommend running `flake8` and `black` in CI.

6. Security

- If you discover a security issue, please disclose privately via the project's issue tracker and mark it as sensitive.

Thanks — maintainers will review PRs within a reasonable timeframe.
