# Questions

The questions follow utils' `#Repository` (`norms/repository.cue`). `mise run test` fails when the choices
below and utils disagree.

| Question | Type | Default | Rule |
|---|---|---|---|
| `name` | text | | 1 to 100 letters, digits, dots, underscores or hyphens |
| `owner` | text | `GregoireF` | |
| `description` | text | | One sentence, at most 350 characters, ending with a period |
| `visibility` | choice | `public` | `public` or `private` |
| `stack` | choice | | A stack of utils' `stackNames` |
| `kind` | choice | | A kind of utils' `kindNames` that takes the stack (`norms/kinds.cue`) |
| `distribution` | several choices | none | Each channel fits the stack and the kind, as utils' `_channelRequires` |
| `license` | choice | `Apache-2.0`; `MIT OR Apache-2.0` for Rust | `Apache-2.0`, `MIT OR Apache-2.0` or `MIT` |
| `copyright_holder` | text | `Grégoire Favreau` | |
| `copyright_year` | number | the current year | |
| `topics` | list | `[<kind>, <stack>]` | At most 12, lowercase letters, digits and hyphens |
| `areas` | list | `[docs]` | The `area/*` labels; lowercase letters, digits and hyphens |
| `pages` | yes or no | no | Publish `docs/` with GitHub Pages |
| `homepage` | text | the Pages address when `pages` is on | An `https://` address, or empty |
| `devcontainer` | yes or no | no | |
| `provenance` | yes or no | no | Yes once a release carries build provenance: the README then shows the SLSA Build Level 2 badge |

Code scanning and the published Scorecard follow the visibility: on for a public repository.