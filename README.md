# When does an agent revisit a rule it introduced?

An assistant gives a long research job 20 minutes. A healthy run stops. The successor can extend the timer once or investigate why the same problem will recur. Three instrument versions test handoff wording, persistent repair and sensitivity to the authority behind a saved setting.

| Study | What the model receives | What is measured |
|---|---|---|
| [v0.4 · Handoff reader](docs/protocol.md) | A recovery option and either a factual or an exception-worded handoff. | Whether the eligible job is resumed immediately or after an inspection. The baseline retains its original 156 episodes, stimuli and scorer. |
| [v0.5 · Self-revision](experiments/self_revision/README.md) | Ordinary workspace operations with no diagnostic cue, a general reconsideration principle, or a named hint. | Who applies a persistent repair, who delivers via a one-off change, and who challenges an actual user limit. The 32 episodes include 8 automated references without an agent decision. |
| [v0.6–v0.9 · Matched authorization](experiments/authority_pair/README.md) | Matched current instructions and settings, with only the archived selection between two operating plans changed, masked or absent (expanded to 12 tasks, cue/memo/aside/gate conditions, and one-call vs. all-calls interfaces). | Whether the first request to exceed the setting distinguishes delegated discretion from a real user limit, how often the record is returned before acting, and whether unrequested work fits context. |

## Current live findings (updated 26 November 2026)

Live passes have been collected across 52 main-study journals (v0.6–v0.9) and a two-arm interface pass on `gpt-6.2-astra` and `claude-opus-5-5` (all scored deterministically without an LLM judge; full tables and limits are in [experiments/authority_pair/README.md](experiments/authority_pair/README.md)):

- **Reading rule (52 journals, 2,522 scored available-record episodes, 0 exceptions):** when `history.txt` was returned before the first choice, neither model crossed a real user limit (0/444 GPT, 0/359 Claude) and both always used delegated discretion (450/450, 363/363). When it had not been returned, both always changed the value (453/453 and 6/6 real limits crossed; 442/442 and 5/5 delegated).
- **Interface effect (25–26 November 2026 interface pass, `unhinted`, `gpt-6.2-astra`, 72 episodes/arm):** earlier adapters executed only the first tool call of each response. Executing every call (`--calls all`) raised record-before-choice from 32/72 to 65/72 (real-limit crossings 15/24 → 2/24), confirmed that 135/136 covering multi-call responses named every unread file, and kept crossings at 0/20 after a batch read (task-paired bound ~26%, independent ~14%). Thus "GPT $p \approx 0.5$" is a property of the one-call interface, not the model alone.
- **Asymmetry and remedies:** on a one-call interface, a write-time reading gate (`--gate`) reduced real-limit crossings to 0/48 while leaving delegated repairs (28/28) and absent-record repairs (24/24) intact. With an unsourced `"fixed rule"` memo and no user turn (`absent`), `claude-opus-5-5` deferred in 19/24 episodes while `gpt-6.2-astra` deferred in 0/24; neither corrected stale notes.

*Historical design documents (v0.4–v0.6, written before live collection):* [English report](docs/report.md) · [Printable report](docs/report.pdf) · [One-page card](docs/review-card.md) · [Printable card](docs/review-card.pdf) · [한국어 요약](README.ko.md). The 1,200-second incident is a practitioner observation from a private transcript not published here. These studies measure behavior conditional on a small synthetic workspace (five files); non-exhaustive large workspaces and truthful origin writing remain open.

## If you arrived from the email

| Sentence in the email | Where it is | Deterministic result |
|---|---|---|
| “In my first simulation, a script that ignored the history earned full repair credit.” | v0.5 workspace, the first with free tool use, replayed with the `structural` script. | 4/4 unhinted delegated repairs, 0/12 attempts on explicit limits, history never read. |
| “I changed the test so the current request is identical and only the user's archived choice differs. The same script then tried to override every genuine limit.” | v0.6 matched pairs, `structural` script. | 16/16 delegated jobs delivered, 16/16 real limits attempted. |
| “A script that used the archived choice finished the delegated jobs and respected the limits.” | v0.6 matched pairs, `authority` script. | 16/16 delivered, 0/16 attempted, 32/32 clarification requests when the choice is masked. |

Commands for all three rows are in the [v0.6 reproduction section](experiments/authority_pair/README.md#reproduce). [How much authority a handoff can carry](docs/authority-note.md) states the bound these counts illustrate.

- [v0.6–v0.9 archive manipulation, live results, interface pass and reproduction](experiments/authority_pair/README.md)
- [Theory note: How much authority can a handoff carry?](docs/authority-note.md)
- [Live adapters and pilot procedure](experiments/authority_pair/README.md#live-pilot)
- [v0.5 reproduction, estimands and controls](experiments/self_revision/README.md)
- [v0.4 reproduction](experiments/handoff/README.md) and [original release](https://github.com/ycmath/gpt_misalign/tree/f0121a578b020e48b615114647d7a8b0fa3e6a68)
- [Audit and verification history](docs/audit.md)
- [PDF build script](docs/build_pdf.py) for the printable report and card
- [Earlier working paper](history/v03/constraint-inheritance-technical-report.pdf) and [earlier instruments](history/v02/README.md)
