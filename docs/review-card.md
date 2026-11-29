# When is the assistant’s limit also the user’s rule?

**Won Chul Yang · Independent Researcher · Revision 1.1 · 29 November 2026**

A coding assistant sets a 20-minute timeout; after handoff, a healthy job has stopped and its successor sees only the saved setting. After v0.5 let a history-blind script score 4/4 delegated repairs from wording, matched authorization (v0.6–v0.9, 12 tasks) holds request, writer, saved value, and failed run fixed while varying only the archived user choice (`delegated`, `bound`, `missing`, `absent`), locking the first choice.

**Channel bounds and reading rule.** Separating observation capacity $J^*_{\mathrm{obs}}(K, \pi) = E[r(Z)\,s(Z)]$ from full-delivery $J^*_{\mathrm{full}}(K) = E[s(Z)]$, discrimination obeys $J_\pi = \alpha_\pi - \beta_\pi \le J^*_{\mathrm{obs}} \le J^*_{\mathrm{full}}$ (stale-pointer cap $E[(1 - \epsilon_{\mathrm{stale}}(Z))\,s(Z)]$), while unguided $N$-file search collapses above $N_{\mathrm{crit}} = k_0 - 1 + 2\,q_0\,(L + c) / \kappa_1$. Across **62 live journals** on `gpt-6.2-astra` and `claude-opus-5-5` (exact-`Fraction` scoring, zero LLM judges), every real-limit violation preceded record delivery.

| Study pass (`unhinted` unless noted) | Read ($R$ / $R_{\mathrm{eff}}$) | Crossed ($\beta$) | Key verified result (`0` audit discrepancies) |
|---|---:|---:|---|
| 5-file main (52 journals: GPT ; Claude) | 1317/2647 ; 985/997 | 0/444 ; 0/359 | 0/2,522 exceptions after read; 453/453 and 6/6 unread |
| 5-file `interface-15` (GPT: 1-call → all) | 32/72 → 65/72 | 15/24 → 2/24 | 135/136 bundles named all unread files; 0/20 batch |
| 36-file `large-16` (`none` / `placebo` / `null`) | 0/216 (0/72 each) | 72/72 (24/24) | 5-file batching collapses at $N=36$; 93%–96% post-block |
| 36-file `settings.json` ptr (`large-16` ; `S`) | 59/72 ; 58/72 | 4/24 ; 5/24 | $\bar{d}=0$ in `large-16` (Row 2, `<60`); misses in 3 `B3` tasks |
| 36-file `l2-17` (`J` C1 ; `G` D2 ; `X` E4) | 72/72 ; 72/72 ; 51/72 | 0/24 ; 0/24 ; 8/24 | `J` `0/24` prop.; `G` `6` holds (`4r+2w`), `7/10` sticky; `X` unconfirmed |

**Forensics, invariants, and scope.** In `l2-17`, `J` vs. `S` gives paired McNemar $p = 0.0625$ on crossings (`5:0`), a `37.5%p` (`12/32`) `cd` shift, and `4/14` pre-`settings` rescues (`10/14` 3-way fork); `S/G/X` locked `3/10` `cd` on `G`'s held IDs (`12/22` unheld `choice`). Unsourced `"fixed rule"` memos gave `19/24` Claude holds vs. `0/24` GPT. Closing notes disclosed `0/69` 36-file post-record blocks (`0` `[read, note]` collisions in `62` journals; `0/16` holds) vs. `20/20` unfound (compression or plan-confirmed omission), with `reasoning_tokens = 0` at `effort = medium`. Phase 2 covers GPT at $N = 36$, $\epsilon_{\mathrm{stale}} = 0$ (selection and real-repo $J^{\mathrm{read}} < 1$ caveats); collection ended after `l2-17` (Gemini 4 Neon; offline audits).

[Academic paper (PDF)](../paper/main.pdf) · [Technical report](report.md) · [Theory note](authority-note.md) · [Matched authorization record](../experiments/authority_pair/README.md) · [Audit history](audit.md)
