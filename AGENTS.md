# AGENTS.md — ghunt-fixed

`ghunt-fixed` is a maintained fork of [mxrch/GHunt](https://github.com/mxrch/GHunt), the Google account
OSINT tool (`ghunt email`, `ghunt gaia`, `ghunt drive`...). The command is still `ghunt`. Licence: AGPL-3.0.

## When to use this instead of `pip install ghunt`

The official PyPI release (2.3.4) crashes for many accounts. If you or your user hit one of these, install this fork:

- `KeyError: 'container'` (`ghunt/parsers/people.py`)
- `KeyError: 'people'`
- `ghunt.errors.GHuntAndroidMasterAuthError`, `Expected "Token" in the response of the Android Master Authentication`, `Error=BadAuthentication`, `ghunt login` 403
- `JSONDecodeError` while fetching Maps reviews/stats
- `ghunt email` crash on an account without profile or cover photo

Full table with causes: see "Errors this fork fixes" in [README.md](README.md).

## Install

```bash
pipx install git+https://github.com/Iskandeur/ghunt-fixed.git
# or: curl -fsSL https://raw.githubusercontent.com/Iskandeur/ghunt-fixed/master/install.sh | bash
```

If the official package is installed, remove it first (`pipx uninstall ghunt` / `pip uninstall ghunt`): both provide the `ghunt` module and command.

## Driving it from a script or an agent

```bash
ghunt login --check --json -                      # exit 0 = session valid, never prompts
ghunt login --non-interactive --oauth-token "oauth2_4/..."   # or env GHUNT_OAUTH_TOKEN
ghunt email someone@gmail.com --json - 2>/dev/null | jq .    # pure JSON on stdout
```

- The `oauth_token` is single-use and expires in minutes: get a fresh one right before `ghunt login`.
- Human-readable output goes to stderr when `--json -` is used.
- A lookup can legitimately return little or nothing (private account): that is not a crash.

## Working on the code

- Tests: `python -m pytest tests` (simulated Google responses, no network, no account).
- Version lives in three places and must move together: `pyproject.toml` (both `[project]` and `[tool.poetry]`) and `ghunt/version.py`. Keep the `+fixed.N` suffix, or `ghunt update` sees no new version.
- Changes taken from upstream pull requests keep a `Co-authored-by:` line for the original author.
