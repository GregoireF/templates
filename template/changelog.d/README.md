# Changelog fragments

A pull request that changes what users see adds one file here instead of editing
[CHANGELOG.md](../CHANGELOG.md), so that pull requests never conflict on it. Name it after the branch,
for example `changelog.d/feat-export.md`:

```markdown
### Added

- `export`: writes the result as JSON (#12).
```

- Sections are those of [Keep a Changelog](https://keepachangelog.com/en/1.1.0/): Added, Changed,
  Deprecated, Removed, Fixed, Security.
- One `- ` line per change, written for users, ending with the issue or pull request number.
- At release, the entries move into CHANGELOG.md under the new version and the fragments are removed.

Changes that users do not see (tests, CI, refactoring) need no fragment.
