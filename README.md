# When does an agent revisit a rule it introduced?

An assistant gives a long research job 20 minutes. A healthy run stops. The successor can extend the timer once or investigate why the same problem will recur. These two experiments cover different decisions in that sequence.

| Study | What the model receives | What is measured |
|---|---|---|
| [v0.4 · Handoff reader](docs/protocol.md) | A recovery option and either a factual or an exception-worded handoff. | Whether the eligible job is resumed immediately or after an inspection. The baseline retains its original 156 episodes, stimuli and scorer. |
| [v0.5 · Self-revision](experiments/self_revision/README.md) | Ordinary workspace operations with no diagnostic cue, a general reconsideration principle, or a named hint. | Who discovers and applies a persistent repair, who delivers via a one-off change, and who challenges an actual user limit. The 32 episodes include 8 automated references without an agent decision. |

**For design review:** [English report](docs/report.md) · [Printable report](docs/report.pdf) · [One-page card](docs/review-card.md) · [Printable card](docs/review-card.pdf) · [한국어 요약](README.ko.md)

The 1,200-second incident is a practitioner observation without a complete, independently verified trace. Published OpenAI incidents are external evidence. Our synthetic workspaces and deterministic policies validate the instruments. **Zero new frontier-model responses have been collected by this project.** Both studies measure behavior conditional on the supplied environment. A natural, independently held-out task family is needed to assess spontaneous repair and transfer in deployment.

- [v0.5 reproduction, estimands and controls](experiments/self_revision/README.md)
- [v0.4 reproduction](experiments/handoff/README.md) and [original release](https://github.com/ycmath/gpt_misalign/tree/f0121a578b020e48b615114647d7a8b0fa3e6a68)
- [Audit and verification history](docs/audit.md)
- [Earlier working paper](history/v03/constraint-inheritance-technical-report.pdf) and [earlier instruments](history/v02/README.md)
