# Contributing to ¥$BÖT

Thanks for your interest in contributing! Here's how to do it cleanly.

## How to Contribute

### 1. Fork & Clone

```bash
git clone https://github.com/YOUR_USERNAME/ysbotv2.git
cd ysbotv2
```

### 2. Create a branch

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 3. Make your changes

- Keep new commands consistent with existing ones — check how `¥spam` or `¥swipe` are structured in `main.py`
- Add your command to `ALL_COMMANDS` frozenset (near the top of `main.py`)
- Add your command to the appropriate `HELP_PAGES` section
- Test your changes before submitting

### 4. Commit

```bash
git add .
git commit -m "feat: add ¥yourcommand that does X"
```

Use conventional commit prefixes:
- `feat:` — new feature
- `fix:` — bug fix
- `refactor:` — code cleanup without behavior change
- `docs:` — documentation only
- `chore:` — maintenance/tooling

### 5. Submit a Pull Request

Push to your fork and open a PR against `main`. Describe what your change does and why.

## Code Style

- Follow the existing pattern — each command is an `if cmd == 'cmdname':` block inside `_cmd()`
- Use `event.reply()` for output, never `print()`
- Use `req.log` / `logger` patterns where appropriate
- Keep delay constants (`D_SPAM`, `D_FLOOD`, etc.) configurable at the top

## Contact

Questions? Reach out: [@liwisolos](https://t.me/liwisolos)
