# 0001. One template, checked against utils

- Status: accepted
- Date: 2026-12-14

## Context

iac's ADR 0009 puts the fleet's day-0 templates here, built with Copier, and utils' ADR 0019 confirms
Copier by measurement. The questions must not drift from utils' `#Repository`, and a template must not
become a second source for the files utils and actionshelf own.

## Decision

- One `copier.yml` and one `template/` folder: the common base every project gets. Stack and kind
  skeletons come later as conditional paths, so a project never starts from a copy of another template.
- No `_tasks`: rendering writes files and runs nothing. `actionshelf sync`, `ship sync` and
  `ship roadmap sync` run after it, by hand or in the creation workflow.
- The choices of `copier.yml` repeat utils' enums and kind-stack rules so that a wrong answer is refused
  at the prompt. `tests/test_render.py` compares them with utils, renders every kind and stack, and vets
  each overlay with `cue vet` against `#Overlay`.
- What Copier copies is under MIT-0, so a project made from it owes no notice.

## Consequences

- A change in utils' kinds or channels fails this repository's tests until `copier.yml` follows.
- The overlay is listed in `_skip_if_exists`: `copier update` never rewrites a project's profile.