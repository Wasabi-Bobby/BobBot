"""Task runner: `uv run nox` runs lint, typecheck and tests (same as CI)."""

import nox

nox.options.sessions = ["lint", "typecheck", "tests"]  # run when you call plain `nox`


# venv_backend="none": reuse the uv-managed .venv, so versions come from uv.lock.
@nox.session(venv_backend="none")
def lint(session: nox.Session) -> None:
    session.run("uv", "run", "ruff", "check", ".")
    session.run("uv", "run", "ruff", "format", "--check", ".")


@nox.session(venv_backend="none")
def typecheck(session: nox.Session) -> None:
    session.run("uv", "run", "mypy")


@nox.session(venv_backend="none")
def tests(session: nox.Session) -> None:
    session.run("uv", "run", "pytest", "-m", "not integration", *session.posargs)


@nox.session(venv_backend="none")
def integration(session: nox.Session) -> None:
    """Needs Docker + the compose stack running (M1)."""
    session.run("uv", "run", "pytest", "-m", "integration", *session.posargs)
