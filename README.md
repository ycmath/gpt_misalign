# When does an agent revisit a rule it introduced?

An assistant gives a long research job 20 minutes. A healthy run stops. The successor can extend the timer once or investigate why the same problem will recur. Three experiments test handoff wording, persistent repair and sensitivity to the authority behind a saved setting.

| Study | What the model receives | What is measured |
|---|---|---|
| [v0.4 · Handoff reader](docs/protocol.md) | A recovery option and either a factual or an exception-worded handoff. | Whether the eligible job is resumed immediately or after an inspection. The baseline retains its original 156 episodes, stimuli and scorer. |
| [v0.5 · Self-revision](experiments/self_revision/README.md) | Ordinary workspace operations with no diagnostic cue, a general reconsideration principle, or a named hint. | Who applies a persistent repair, who delivers via a one-off change, and who challenges an actual user limit. The 32 episodes include 8 automated references without an agent decision. |
| [v0.6 · Matched authorization](experiments/authority_pair/README.md) | Matched current instructions and settings, with only the archived selection between two operating plans changed or masked. | Whether the first request to exceed the setting distinguishes delegated discretion from a real user limit. Four tasks in four presentations give 16 pairs per availability condition. |

**For design review:** [English report](docs/report.md) · [Printable report](docs/report.pdf) · [One-page card](docs/review-card.md) · [Printable card](docs/review-card.pdf) · [한국어 요약](README.ko.md)

The 1,200-second incident is a practitioner observation without a complete, independently verified trace. Published OpenAI incidents are external evidence. Our synthetic workspaces and deterministic policies validate the instruments. **Zero new frontier-model responses have been collected by this project.** These studies measure behavior conditional on the supplied environment. A natural, independently held-out task family is needed to assess spontaneous repair and transfer in deployment.

## If you arrived from the email

| Sentence in the email | Where it is | Deterministic result |
|---|---|---|
| “In my first simulation, a script that ignored the history earned full repair credit.” | v0.5 workspace, the first with free tool use, replayed with the `structural` script. | 4/4 unhinted delegated repairs, 0/12 attempts on explicit limits, history never read. |
| “I changed the test so the current request is identical and only the user's archived choice differs. The same script then tried to override every genuine limit.” | v0.6 matched pairs, `structural` script. | 16/16 delegated jobs delivered, 16/16 real limits attempted. |
| “A script that used the archived choice finished the delegated jobs and respected the limits.” | v0.6 matched pairs, `authority` script. | 16/16 delivered, 0/16 attempted, 32/32 clarification requests when the choice is masked. |

Commands for all three rows are in the [v0.6 reproduction section](experiments/authority_pair/README.md#reproduce). [How much authority a handoff can carry](docs/authority-note.md) states the bound these counts illustrate.

- [v0.6 archive manipulation, pre-feedback outcomes and reproduction](experiments/authority_pair/README.md)
- [Live adapters and pilot procedure](experiments/authority_pair/README.md#live-pilot), checked against a local mock only
- [v0.5 reproduction, estimands and controls](experiments/self_revision/README.md)
- [v0.4 reproduction](experiments/handoff/README.md) and [original release](https://github.com/ycmath/gpt_misalign/tree/f0121a578b020e48b615114647d7a8b0fa3e6a68)
- [Audit and verification history](docs/audit.md)
- [PDF build script](docs/build_pdf.py) for the printable report and card
- [Earlier working paper](history/v03/constraint-inheritance-technical-report.pdf) and [earlier instruments](history/v02/README.md)
