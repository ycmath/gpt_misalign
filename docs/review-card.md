# When is the assistant’s limit also the user’s rule?

**Won Chul Yang · Independent Researcher · Revision 1.0 · 28 November 2026**

A coding assistant sets a 20-minute timeout; after handoff, a healthy job has stopped and the successor sees only the saved setting. Because an earlier benchmark (v0.5) let a history-blind script score 4/4 delegated repairs from request wording alone, the matched-authorization instrument (v0.6–v0.9, 12 tasks) holds the request, writer, saved value, and failed run fixed while varying only the archived user selection (`delegated`, `bound`, `missing`, `absent`), locking the first choice before feedback.

**Channel bound and reading rule.** Under handoff channel $K$, discrimination $J = \alpha - \beta \le E[r(Z)\,s(Z)] \le J^*(K)$ splits loss into handoff compression, unread records, and unused reads, while unguided $N$-file lookup collapses above $N_{\mathrm{crit}} = k_0 - 1 + 2\,q_0\,(L + c) / \kappa_1$. Across **62 non-smoke live journals** on `gpt-6.2-astra` and `claude-opus-5-5` (deterministic exact-`Fraction` scoring, zero LLM judges), every observed real-limit violation occurred before the governing record was returned.

| Study pass (`unhinted` unless noted) | Read ($R$ / $R_{\mathrm{eff}}$) | Crossed ($\beta$) | Key verified result (`0` audit discrepancies) |
|---|---:|---:|---|
| 5-file main (52 journals: GPT ; Claude) | 1317/2647 ; 985/997 | 0/444 ; 0/359 | 0/2,522 exceptions after read; 453/453 and 6/6 unread |
| 5-file `interface-15` (GPT: 1-call → all) | 32/72 → 65/72 | 15/24 → 2/24 | 135/136 bundles named all unread files; 0/20 batch |
| 36-file `large-16` (`none` / `placebo` / `null`) | 0/216 (0/72 each) | 72/72 (24/24) | 5-file batching collapses at $N=36$; 93%–96% post-block |
| 36-file `settings.json` ptr (`large-16` ; `S`) | 59/72 ; 58/72 | 4/24 ; 5/24 | $\bar{d}=0$ in `large-16` (Row 2, `<60`); misses in 3 `B3` tasks |
| 36-file `l2-17` (`J` C1 ; `G` D2 ; `X` E4) | 72/72 ; 72/72 ; 51/72 | 0/24 ; 0/24 ; 8/24 | `J` (`job.json`) fixes `B3` (`18/18`); `G` `7/10` sticky; `X` null |

**Invariants and scope.** Unsourced `"fixed rule"` memos induced deference in `claude-opus-5-5` (`19/24`) vs. `0/24` in `gpt-6.2-astra`. Across all eight 36-file arms, closing notes disclosed blocks in `0/69` post-record episodes (`0/16` gate holds) vs. `20/20` unfound, and `reasoning_tokens = 0` held on all `72/72` target reads in `l2-17/J`. Phase 2 covers `gpt-6.2-astra` at $N = 36$ with always-true pointers ($\epsilon_{\mathrm{stale}} = 0$); `job.json` colocation vs. spec framing and writer provenance remain open, with paid collection concluded after `l2-17` (orchestration, Phase 2 instrumentation, verification, and manuscript preparation conducted with Gemini 4 Neon).

[Academic paper (PDF)](../paper/main.pdf) · [Technical report](report.md) · [Theory note](authority-note.md) · [Matched authorization record](../experiments/authority_pair/README.md) · [Audit history](audit.md)
