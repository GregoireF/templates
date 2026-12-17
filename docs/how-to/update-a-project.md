# Update a project

A project made from the template records its answers in `.copier-answers.yml`. To take a newer version of
the template:

```sh
copier update --trust --defaults
git status --short | grep '^UU' && echo "conflicts to resolve"
```

Copier merges the template's changes into the project's own edits. A conflict leaves markers and still
exits 0, so check `git status` for `UU` before you commit ([utils ADR 0019](https://github.com/GregoireF/utils/blob/main/docs/adr/0019-templates-and-copier.md)).

`.github/utils.cue` is never rewritten: it belongs to the project after day 0.