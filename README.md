# templates

[![License](https://img.shields.io/badge/license-Apache--2.0%20%2F%20MIT--0-blue)](#license)

The day-0 template of the GregoireF repositories, built with [Copier](https://copier.readthedocs.io): a
questionnaire that follows the fleet's norms, and the files a new project owns from its first commit.

## Why

- Every repository starts with the same README layout, roadmap, changelog, documentation tree and
  license files, instead of copies of the last project that drift apart.
- The answers are checked against [utils](https://github.com/GregoireF/utils): a kind that does not take
  the stack, or a channel that does not fit the project, is refused before anything is written.
- The template owns day 0 only. Afterwards, actionshelf writes the workflows and the configurations
  from utils, and ship-it creates the labels and the issues, so the template never becomes a second
  source for them ([iac ADR 0009](https://github.com/GregoireF/iac/blob/main/docs/adr/0009-golden-path.md)).

## What a project gets

| File | Content |
|---|---|
| `README.md` | Badges, one-sentence pitch, Why, Install for each channel with provenance checks, Quick start, Documentation, Security, Contributing, License |
| `ROADMAP.md` | A first milestone, in the format of `ship roadmap sync` |
| `CHANGELOG.md`, `changelog.d/` | Keep a Changelog, with one fragment per pull request |
| `docs/` | The four Diátaxis sections and ADR 0001 |
| `AGENTS.md` | The commands and the rules for coding agents |
| `LICENSES/`, `REUSE.toml` | The license texts and the REUSE annotations |
| `.github/utils.cue` | The repository's profile, checked against utils' `#Overlay`; actionshelf is to read it ([utils ADR 0003](https://github.com/GregoireF/utils/blob/main/docs/adr/0003-repository-overlay.md)), and it belongs to the project after day 0 |

## Quick start

```sh
pipx install copier
copier copy --trust gh:GregoireF/templates my-project
cd my-project
actionshelf sync && ship sync && ship roadmap sync
```

Install actionshelf as its [README](https://github.com/GregoireF/actionshelf#install) describes, and ship-it as [its own](https://github.com/GregoireF/ship-it#install) does.

The questions are listed in [docs/reference/questions.md](docs/reference/questions.md).

## Documentation

- How-to: [start a project](docs/how-to/start-a-project.md), [update a project](docs/how-to/update-a-project.md).
- Reference: [the questions](docs/reference/questions.md).
- Decisions: [docs/adr/](docs/adr/README.md).

## Contributing

`mise run test` renders the template for every kind and stack and vets each result against utils
(`UTILS_DIR` points to a checkout of utils, `../utils` by default). Deliver changes with
[ship-it](https://github.com/GregoireF/ship-it), one topic per pull request.

## License

The template (`copier.yml` and `template/`) is under [MIT-0](LICENSES/MIT-0.txt): a project made from it
owes no notice. The tests and the documentation of this repository are under
[Apache-2.0](LICENSES/Apache-2.0.txt). [REUSE.toml](REUSE.toml) records it file by file.
