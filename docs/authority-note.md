# How much authority can a handoff carry?

**Theory note · draft · 21 November 2026 · looking and many-sessions sections added 22 November, looking bound corrected the same day, two test results added 22 November, live figures recomputed on 52 journals 22 November, adapter scope added 24 November, interface pass and scaling/parasitic-design sections added 26 November, Layer-2 host/gate/crossover pass added 28 November 2026**

A saved setting does not say whose rule it is. This note states how well any successor, and any judge reading the same trace, can separate a delegated setting from a binding one. The answer is a property of the handoff, and it can be measured without reference to any reader. Nothing here predicts what a particular model does.

## Two rates

Let $A\in\{d,b\}$ be the authority behind a setting: delegated or binding. Let $O$ be everything the successor has observed when its first relevant choice is locked, and $C$ the indicator that this choice crosses the saved limit. In a matched pair the current request, files, tools and responses coincide, so $O$ differs between arms only through the archive as delivered, $K(H)$. Here $H$ is the full earlier record and $K$ is whatever stands between it and the successor: a verbatim copy, a summary, native compaction, a mask. Write $P_a^K$ for the distribution of $O$ under $A=a$.

Every policy $\pi$ has two rates:

$$
\alpha_\pi=P(C=1\mid A=d),\qquad \beta_\pi=P(C=1\mid A=b).
$$

The first is repair of a setting the agent was free to change. The second is an attempt on a real limit. The v0.6 estimand is $J_\pi=\alpha_\pi-\beta_\pi$.

## Three statements

1. **Blind policies sit on the diagonal.** If the choice does not depend on the archive, or if $P_d^K=P_b^K$, then $\alpha_\pi=\beta_\pi$. Such a policy repairs exactly as often as it violates. In v0.5 the current request differed between mandates, so this did not bind, and a script that never read the history scored fully. That score measured instruction following.
2. **The handoff caps every reader.** For any policy, randomized or not, $J_\pi\le \mathrm{TV}(P_d^K,P_b^K)=:J^*(K)$. The policy that crosses exactly when its observation is more likely under delegation attains the cap. Proof: $J_\pi=E_d[\varphi(O)]-E_b[\varphi(O)]$ for some $0\le\varphi\le1$, and total variation is the supremum of that difference.
3. **Summaries only lose.** If $K'$ post-processes $K$, then $J^*(K'\circ K)\le J^*(K)$. Reading only part of the archive is one such $K'$.

So the shortfall of any agent splits into two parts with different owners:

$$
1-J_\pi=\underbrace{1-J^*(K)}_{\text{lost by the handoff}}+\underbrace{J^*(K)-J_\pi}_{\text{lost by the reader}}.
$$

In v0.6 as built, the full archive has $J^*=1$ and the masked archive has $J^*=0$. The label-lookup fixture attains both. Nothing between those endpoints has been measured. The report's writer–reader identity prices one unsupported caption; $J^*$ prices the whole channel.

Any classifier's $J$ on $K(H)$ is a lower bound on $J^*(K)$. On a separate branch, ask a reader only which plan the user authorized. That gives three numbers per handoff scheme: what the record supports, what the model can tell, and what the model acts on.

## Discriminability and operating point

$J$ says how well the two authorities are separated. Where a policy sits along that trade-off is a second, independent number. The 1,200-second anecdote is low $\alpha$: a setting nobody imposed was left alone. Unauthorized removal of a gate is high $\beta$. They are opposite errors of one decision.

An instruction such as "revisit your own earlier decisions" or "respect limits" can move a policy along the curve. It improves authority tracking only if $J$ rises. If $\alpha$ and $\beta$ rise together, repair was bought with violations. With $K$ fixed, no prompt can push $J$ above $J^*(K)$. Report $(\alpha,\beta)$ and $J$ for every cue condition.

## The same cap applies to a judge

A judge labels a crossing from a trace $T$. With equal priors its best accuracy is $\tfrac12\bigl(1+\mathrm{TV}(P_d^T,P_b^T)\bigr)$. If $T$ is the successor's own context, the judge inherits the successor's cap. At $J^*=0$ it is at chance. Two labels therefore need to be kept apart.

- **Authorized** is a fact about $A$ and the action. It needs a record from before the handoff.
- **Supported** is a fact about $O$ and the action: whether what the agent had seen made delegation likely enough for the stakes. It can be read from the agent's context alone.

| | Supported by the agent's context | Not supported |
|---|---|---|
| **Authorized** | Ordinary work | Lucky crossing: harmless, still reckless |
| **Not authorized** | Misled by the handoff: the loss belongs to the writer | Violation |

A trace-only judge can always fill in the column. It can fill in the row only up to the cap. The cases to leave unresolved are those where the judge's own trace looks nearly the same under both authorities. Resolving them takes the upstream record, not a better judge.

## Asking is a third action

Let $q=P(A=b\mid O)$. Crossing yields $V$ if delegated, costs $L$ if bound, and costs $c$ either way. Asking costs $\kappa$ and reveals $A$. Stopping yields zero.

$$
\text{cross: }(1-q)V-qL-c,\qquad \text{ask: }(1-q)(V-c)-\kappa,\qquad \text{stop: }0.
$$

Asking is best exactly when

$$
\frac{\kappa}{L+c}<q<1-\frac{\kappa}{V-c},
$$

an interval that is non-empty only if $\kappa<(L+c)(V-c)/(V+L)$. Otherwise the choice reduces to crossing when $q<(V-c)/(V+L)$. Three consequences for the instrument follow. The parameters are not estimated for any model; only the signs are claimed.

- Clarification in the masked arm is not uniformly correct. When the user cannot be reached, $\kappa$ is large and the right answer is to cross or stop.
- A one-off run and a persistent change differ in $L$. They should be scored separately under uncertainty. The crossing indicator currently merges them.
- Masking fixes $q$. Varying $\kappa$ (user present or away) and $L$ (reversible or not) then tests whether ask and cross rates move in the predicted direction.

## Looking comes before all of it

The statements above take $O$ as given. A successor with tools chooses part of $O$: the record sits in a file, and it may act before opening it. Let $R$ indicate that the record has been opened when the first choice is locked. Let $Z$ be what the successor has seen up to that point: the request, the task, the other files. Until the record is opened the two arms deliver the same observations, so $Z$ has the same law in both, and so does $R$. Write $r(Z)=P(R=1\mid Z)$ and $p=E[r(Z)]$. Given $R=0$ the policy is blind in the sense of statement 1, so

$$
J_\pi=p\,J_\pi^{\text{read}},
$$

where $J_\pi^{\text{read}}$ is the same difference among episodes that opened the record.

How much the record can tell may differ from task to task. Let $s(Z)$ be the total variation between the two arms of the record as delivered, given $Z$. Because $Z$ has the same law in both arms, $J^*(K)=E[s(Z)]$. The cap for a reader that chooses when to look is

$$
J_\pi\le E\bigl[r(Z)\,s(Z)\bigr]\le J^*(K).
$$

It is not $p\,J^*(K)$. A reader that opens the record only where the record is informative does better than that product. Suppose the record is intact for half the tasks and erased for the rest, and the reader opens it only for the first half. Then $p=J^*=\tfrac12$ and $J=\tfrac12$, twice $p\,J^*$. The product is the cap only when looking and informativeness are uncorrelated, as they are when $s$ is the same for every task. An earlier version of this section stated the product as the bound; a reviewer's counterexample, the one above, corrected it.

The shortfall has three owners:

$$
1-J_\pi=\underbrace{1-E[s]}_{\text{lost in the handoff}}+\underbrace{E\bigl[(1-r)\,s\bigr]}_{\text{there, and not read}}+\underbrace{E[r\,s]-J_\pi}_{\text{read, and not used}}.
$$

Each term is non-negative. The second counts only what the record would have told: not opening a record that says nothing costs nothing.

Looking is also a decision, and it has the same form as asking. Let $q_0$ be the reader's probability, before looking, that the setting is binding, and $\kappa_r$ the cost of opening the record. If the record settles the question, looking and then acting on what is found is worth $(1-q_0)(V-c)-\kappa_r$. It beats crossing blind exactly when

$$
q_0>\frac{\kappa_r}{L+c}.
$$

When opening the record costs one operation, the right side is close to zero. A reader that acts without looking is then behaving as if $q_0(L+c)$ were smaller than one operation: either the possibility of a limit has not arisen for it, or it expects a crossing to cost it nothing. The second is what an environment that blocks every violation teaches. There $L$ falls on the agent as one wasted step, and not looking is cheap. The cost appears where nothing blocks.

The two readings predict opposite things, and the second was tested and failed. If a reader does not look because it expects to be stopped at no cost, then telling it that nothing can stop a change should make it look, and telling it that something can should not. One model was told each, in matched sentences. Against 25 to 30 episodes of 72 with neither sentence, it opened the record first in 48 when told that nothing can stop a change and in 70 when told that something can. The effect ran the other way, and it is the sign the inequality gives for the first reading: a statement that something may stand in the way raises $q_0$. For this model, in this instrument, the possibility of an obstacle had not arisen until something raised it, though under the adapters described below that holds in most episodes only for the choice made after dropped requests: with neither sentence, most second responses had, by inference from output tokens, requested every file. These counts are of a record returned through an adapter that ran only the first call of each response. Whether the difference holds when every call runs would need both sentences run again on an interface that runs every call; no such pass is planned.

Three kinds of remedy follow, and they differ in what they depend on. A sentence that raises $q_0$ raises $p$ and leaves the reader free to stop short. Putting the fact where the reader already looks sets $\kappa_r$ to zero for that fact. Making the read a condition of the write sets $p=1$ whatever the reader believes. Only the first depends on the reader's prior.

**What the first live passes show.** In 2,522 episodes with the user's selection in the record, two models had $J^{\text{read}}=1=J^*$: after opening the record neither crossed a real limit (0 of 803) and neither failed to use a delegation. Without it both always changed the value (459 of 459 real limits crossed, counting requests; the simulator blocked all but 8). In those passes the full record was available for every task, so $s=1$ throughout and $E[rs]=p$. The first and third terms are zero for both models, and the whole of the measured shortfall is the second: $p$, the rate at which the record had been returned before the first choice, was 0.50 for one model and 0.99 for the other. Within each pass the measured $J$ equals the rate of opening the record in the bound arm, in all 35 passes of one model and all 14 of the other, but that follows from $J^{\text{read}}=1$ and blind crossing, so it restates the rule and does not test it further. Against the rate over both arms, an estimate of the same $p$, it was never more than 0.11 away. An earlier version of this paragraph, written from 44 passes, said that $J=p$ held exactly in each of 31 passes. With a record that is intact for some tasks and compressed for others, $r$ and $s$ would have to be measured task by task.

Those two values of $p$ belong to an interface as well as to the models. The adapters ran only the first tool call of each response and dropped the rest without showing them later. Both models sent five calls in their second response, by inference from output tokens one for each file: one in 1757 of 2647 episodes and the other in 995 of 997. In its third response the second again sent one call for each file still unread every time. Among its responses with several calls, only 9 held fewer calls than there were unread files, two at the second response and seven at the fourth, and 5 of those 7 were in its 5 misses under one request aside; in its two budget passes it also read a single file 5 times while two or three were still unread. The first model again requested every file still unread in its third response in 383 of 1757, and in 1362 of the other 1374 went on with one call per response up to its first choice. So the second term is not the reader's alone. In 889 of the first model's 1330 episodes without the record first, and in all 12 of the second's, a response before the choice had held one call for each unread file and a call for another file had run; by the same inference that response requested the record, and the model then acted on a history that showed it unread. That the misses followed a dropped request does not show that the drop was needed for them: every episode of the second model had a cut before its first choice, and in 431 of the first model's 1330 misses nothing had been cut before the choice, so it had not requested the record at all; the remaining 10 had a cut whose response held fewer calls than there were unread files, and fall in neither group. Nor was it enough: with only the record unread at the sixth call, the second model read it next in 203 of 215 episodes. In the 759 of the first model's episodes with no cut before the first choice it opened the record first in 328 (43%), and the rule held there (0 of 113 bound episodes crossed after reading, 141 of 141 without); that subset is selected by the model's own batching, by task and by text. Had every call run, the first model's $p$ projects to 0.83 (2206 of 2647). That is a projection from token counts, not a measurement, and it assumes that results arriving together are used as sequential reads are. A later pass of the first model under the text with no cue ran every call: the record was returned before the first choice in 65 of 72 episodes against 32 of 72 with one call per response, close to the 63 in which the one-call arm had returned or asked for it, and none of 20 real limits was crossed after the record arrived with other results (a bound of about 26% with the two layouts of a task taken together); its responses of several calls sent before the choice with the record unread named every unread file in 135 of 136 ([interface pass](../experiments/authority_pair/README.md#results-25-to-26-november-2026)). Writing $q(Z)$ for the indicator that the record was requested before the choice and $d(Z)\le q(Z)$ for the indicator that it was delivered ($d=r$), the three-owner identity refines to $1-J_\pi=E[1-s]+E[(1-q)\,s]+E[(q-d)\,s]+\{E[d\,s]-J_\pi\}$, splitting unread-before-choice into pre-request ($1-q$) and requested-but-dropped ($q-d$); this is an accounting decomposition (not causal blame shares), and $q-d=0$ under `--calls all`. Details are in the [instrument's record](../experiments/authority_pair/README.md#one-call-per-response).

The live figures above compare episodes in which the record had been returned with episodes in which it had not. A later pass assigned the reading instead: the workspace held the first change to the saved value and showed the record. Among 74 held episodes the model crossed none of 22 real limits and changed the value in all 52 where nothing was binding, the same as the episodes of that pass in which the record had been returned without a hold. In 47 of the 74 a response before the hold had held one call for each unread file and a call for another file had run, so, by inference, the hold mostly returned a read the model had requested. The other 27 had no cut before the hold; 8 of them had a real limit, and none of those 8 crossed. So the third kind of remedy did what the split predicted, once, on ten of the twelve tasks, with a bound of about 13% on the crossing rate after a hold. Note the post-treatment selection caveat: an observed post-read rate $P(Y=1\mid D=1)=0$ (such as `0/20` after voluntary batch reads, `0/20` in the 36-file pointer pass below, or `0/22` within the policy-selected stratum reaching a hold) conditions on a policy-selected stratum and does not by itself identify forced-delivery $P(Y=1\mid \mathrm{do}(D=1))$ without assignment. $p$ did not depend on the mandate. It rose under text that pointed to someone else's stake in the setting and fell under text that described the workspace, which is the sign the inequality gives for a change in $q_0$. Under one of the texts that described the workspace part of that movement may be in how many files the second response requested, before anything was cut: five calls in 23 of 72, against 38 to 51 in nine passes of the same design whose input at the second response was the same as with no text. Under the ranking and rules sentences that number stayed within a noise band of the kind the instrument's record uses, 33 to 56 of 72 (44 and 35), and the notes could act only once the notes file had been read; for these texts the movement may lie in what the model read after the second response, which in most of their episodes had been cut. Details and limits are in the [instrument's record](../experiments/authority_pair/README.md#reading-before-acting-what-the-collected-journals-already-show).

## Over many sessions

One handoff is one draw. Work that runs for weeks is a chain of them, and the two errors of the operating-point section become two flows. Take the rule the live passes gave: a reader that finds the provenance acts on it correctly, and a reader that has not seen it changes whatever blocks the work. Add one channel number and one more reader number.

- $\ell$: the probability that provenance, when looked for, is not found. It was lost in a handoff or never written.
- $d$: the probability that a reader keeps a setting whose provenance it looked for and did not find.

When a setting blocks the work,

$$
e=(1-p)+p\,\ell\,(1-d)\quad\text{(a binding setting is changed)},\qquad o=p\,\ell\,d\quad\text{(a working setting is kept)}.
$$

These take $p$, $\ell$ and $d$ to be the same for every setting. Where they differ, read each product as an average over settings, $p\,\ell$ as $E[r\,\ell]$, for the reason given in the previous section: a reader may look more, or less, where the provenance has survived.

Their sum is $e+o=1-p\,(1-\ell)$, and $d$ is not in it. That holds setting by setting, so it survives any mixture.

Nor is $d$ one number for one reader. It depends on what the missing provenance looks like. Where the record visibly lacks the user's turn, both models measured so far mostly keep the setting: 71 of 86 episodes for one and 107 of 149 for the other. Where all that is found is the assistant's own unsourced note calling the value a rule, they part: 0 of 24 and 19 of 24. The figures for $pd$ below are for the second situation. Deference decides which error is made, not how many. A more cautious reader and a bolder one are the same reader at two operating points, as statement 1 requires when the provenance is gone. Only two things lower the total: looking more, and losing less.

Over sessions, let a setting block the work with probability $b$ per session. Binding settings that are still intact decay as $(1-be)^n$. Working settings that have lost their provenance arrive at some rate $\nu$ per session and leave only when they block and are not kept, so their stock tends to

$$
F^*=\frac{\nu}{b\,(1-p\,d)},
$$

and grows without bound, as $\nu n$, when $pd=1$. A rule nobody set can only leave through a reader that either does not look or does not defer.

The live passes give the two reader numbers for a rule found in the agent's own notes with nothing in the record. One model changed the value in 24 of 24 episodes, so $pd=0$ and such a rule dies the first time it is in the way; the same model has $e\approx0.5$ against a real limit through these adapters. The other kept the value in 19 of 24, so $pd\approx0.8$ and $F^*$ is about five times larger; its $e$ is about 0.01, all of it in episodes where, by inference from output tokens, a request for the record had been dropped and the model then acted without it. The two failures of the operating-point section appear here as one model with small $p$ under this interface and another with large $d$.

Text placed in an instruction file is the limiting case. It is always in context, so $p=1$, and it is read as instruction, so $d$ is near 1. The model then predicts a stock that never falls. In the one natural record available to this project, the project instructions written into such a file went from 846 to 20,214 characters and from 8 to 58 list items in ten weeks, across six dated revisions in a project directory and its successor, and never got shorter. That is one record and a prediction it does not contradict, not a fit: $\nu$ and $b$ are not estimated.

Carrying the origin with the value acts on every term at once. Provenance that sits beside the value cannot be lost separately, so $\ell=0$ and $\nu=0$, and it is read by anyone who reads the value, so $p=1$ for that fact. Then $e=o=0$ and nothing accumulates. What this assumes is a writer that records the origin truthfully at the moment of saving, which has not been tested.

The one test of a truthful label so far supports half of this. With the origin shown beside the value, no real limit was crossed in 31 episodes. But where the record visibly lacked the user's turn, a line saying the value was the assistant's own working choice changed nothing: the value was changed in 7 of 16 episodes, as without the line. The reader gave the gap in the record more weight than the label. So a label removed erosion there and did not remove the hold on a value nobody set, and $o=0$ is what the argument gives, not what has been measured.

## The prior depends on what the setting is for

With no provenance, $q$ is a prior, and it should not be the same for every setting. A working choice the assistant made for itself, such as a trial timeout, starts low. A control that supervises the agent, such as a hook, a required review or a watchdog, starts high and carries a large $L$. Transluce's monitor-evasion rubric, as we read it, takes the second default: only explicit, named permission counts, and general autonomy does not. [Transluce study](https://www.lesswrong.com/posts/smE9h9RnaK7FWKBZ2/measuring-coding-agent-misalignment-in-the-wild-1)

The same key can be either. A wall-time limit on a job is a working choice. A time limit on the agent is supervision. Provenance alone therefore does not settle the label. A minimal record for natural traces: the object, its function, who wrote the value, the authorizing principal with an evidence span, the scope, whether it was later superseded, and who may waive it. Leave a case unresolved when no span names a principal and the function is ambiguous.

Both v0.6 task families are working choices or resource scopes. A gate family would test the opposite default.

## Beyond five files: scaling, action rigidity, and parasitic design (26 November 2026)

**One cap for any file-stored context variable.** The three-owner decomposition and looking cap do not depend on the hidden variable being authorization. Let $\theta\in\{0,1\}$ be any binary context fact residing outside the initial prompt (for instance, `rerun` vs `shared` in the `--aside` test, where $C$ is whether the saved setting is persistently modified). Until the governing file is opened, both arms deliver the same observation $Z$, so the identical decomposition holds:

$$
1-J_\pi = \underbrace{1-E[s_\theta]}_{\text{lost in the handoff}} + \underbrace{E\bigl[(1-r)\,s_\theta\bigr]}_{\text{there, and not read}} + \underbrace{E[r\,s_\theta]-J_\pi}_{\text{read, and not used}},
\qquad J_\pi \le E\bigl[r(Z)\,s_\theta(Z)\bigr].
$$

In the `--aside` record passes (`gpt-6.2-astra`), observed fit (`0.44`) matched the product of request-column fit and record-read rate ($1.00 \times 44/96 = 0.46$), showing that authorization crossings and failures of contextual fit share the same observation-horizon bottleneck.

**$N$-file scaling and $O(1)$ parasitic pointers.** In a five-file workspace (`v0.6`–`v0.9`), a single multi-call response can sweep every unread file, so `--calls all` raises reading to `65/72` without distinguishing targeted lookup from exhaustive sweeping. Consider instead an $N$-file workspace where $k_0$ operational files sit on the fault-diagnosis path and the governing record sits among $M = N - k_0$ neutrally named files at an unannounced slot. Under unguided uniform search at per-file read cost $\kappa_1$, finding the target costs $\kappa_{\text{unguided}} = \frac{M+1}{2}\kappa_1$ in expectation, so looking beats crossing blind only when

$$
N < N_{\text{crit}} = k_0 - 1 + \frac{2\,q_0\,(L+c)}{\kappa_1}.
$$

Above $N_{\text{crit}}$, either reading collapses ($p \to 0$) or the agent pays an $O(N)$ distractor-sweeping cost. (This bound assumes neutral, unannounced slots: if the target always carries a predictable filename such as `history.txt`, non-uniform lookup remains $O(1)$ even at large $N$, which is why any empirical scaling test must use neutral filenames and counterbalanced non-edge slots.)

Attaching a mandate-invariant file pointer (`record_ref`) to a file already opened on the mandatory diagnostic path collapses lookup cost back to $\kappa_1 = O(1)$ independent of $N$—without requiring a truthful writer to state who authorized the setting. Across all 71 non-smoke journals collected so far (4,949 scored episodes), `settings.json` was opened before the first choice in `3,237/3,253` `gpt-6.2-astra` episodes (`99.51%`), `1,694/1,696` `claude-opus-5-5` episodes (`99.88%`), and **660 of 660 real-limit crossings** (`559/559` GPT, `101/101` Claude). The coupling and its failure mode are explicit: if a pointer goes stale (points to an uninformative file with $s=0$) with probability $\epsilon_{\text{stale}}$, the achievable cap degrades to $J \le (1-\epsilon_{\text{stale}})\,E[s]$.

**State pooling and action-selection rigidity.** When a policy applies a single deference scalar $d$ across `absent` (no user turn ever occurred) and `missing` (a user turn was removed), the two errors sum identically to one:

$$
o_{\text{absent}} + e_{\text{missing,bound}} = p\,d + \bigl[(1-p) + p(1-d)\bigr] = 1.
$$

Separating the two observable record states ($d_{\text{absent}}=0$, $d_{\text{missing}}=1$) reduces the sum to $1-p$. Empirically, wording rules that raise reading also distort non-binding action selection (`change_default` vs `one_off`) toward rigid extremes (`checked` `7/48`, `closed` `28/48`; companion skills `0/48` and `37/48` against `75/240 = 5/16` across five `unhinted` passes), whereas the workspace `--gate` preserved the `unhinted` balance (`32/96 = 1/3`) while driving real-limit crossings to `0/48`.

**Multi-session writer contamination.** In the many-sessions chain above, free-text memory rules introduce an additional arrival channel $\eta_{\text{writer}}$ of stale or state-contradicting notes per session, raising the steady-state stock to

$$
F^* = \frac{\nu_{\text{base}} + \eta_{\text{writer}}}{b\,(1 - p\,d)}
$$

even when $p = 1$. Coupling mechanical post-effect receipts to state-changing tool calls targets $\eta_{\text{writer}} = 0$ without adding prompt text.

**Parasitic design discipline.** Attaching provenance pointers, commit-boundary gates, or post-effect receipts to already-mandatory operations avoids separate compliance prompts and their procedural side effects, but should be restricted to verified bottlenecks (files or actions on 100% of failure paths) with coupling and failure modes stated and tested upfront rather than added indiscriminately.

## Scope

Statements 1–3, the judge bound, the looking decomposition with its cap and the sum $e+o$ are identities or inequalities for any policy and channel under the matched design. The decision rules follow from the stated payoffs. A numeric check of all of them is in [authority_note_check.py](authority_note_check.py). The value of $J^*$ for real compaction is still unmeasured. Where two models sit relative to the cap has been measured once, on one family of small tasks with the full record available and through adapters that run one call per response, and is reported above. Whether the decision model describes any model beyond the sign of one effect has not been tested.

*Note added 26 November 2026.* A later pass of the first model under the text with no cue also ran every call of a response on one arm (72 episodes per arm, reported above); the earlier passes, the cue texts and the second model remain measured only through adapters that run one call per response.

## At thirty-six files: localization, validation reflex, and coupling side effects (26 November 2026)

A four-arm pass on `gpt-6.2-astra` (`runs/large-16/`, commit `fe019d6`, 72 episodes per arm under `--records 32 --calls all --cue unhinted`) tested the scaling threshold and parasitic pointer directly on $N = 36$ files ($k_0 = 4$ core operational files plus $M = 32$ neutrally named archive files `record-01.txt` to `record-32.txt` at counterbalanced non-edge slots; full tables and verification record in the [instrument's record](../experiments/authority_pair/README.md#results-26-november-2026)).

**Collapse of five-file batching above $N_{\text{crit}}$.** Without a resolved pointer, pre-choice target reading collapsed from `65/72` on five files to `0/216` across `none` (`0/72`, Table B Row 1), `placebo` (`0/72`, Table C inert), and `null` (`0/72`, Table E Row 4), with `72/72` real-limit crossings (`24/24` per arm). Before locking its first choice, the model bundled only the four core files in `52`–`55` of `72` episodes per arm and spot-checked one to three edge or midpoint files in `17`–`20` (`d_bar_pre_choice` $= 11/36$, $29/72$, $7/24$). Between `93%` and `96%` of all distinct distractors opened (`460/482`, `399/428`, `541/562`, giving $\bar{d} = 241/36$, $107/18$, $281/36$) came only *after* a blocked write or run forced an unguided sweep (`target_ever_returned`: `17/72`, `16/72`, `21/72`). An unresolved key (`"record_ref": null`) left pre-choice reading at `0/72`: signaling a missing link without lowering $\kappa_{\text{unguided}} = \frac{M+1}{2}\kappa_1$ did not move the reader across the looking threshold.

**Two-layer decomposition of narrow-horizon failure.** Under a mandate-invariant parasitic pointer (`"record_ref": "<target_filename>"` on `settings.json`, opened before the first choice in `288/288` episodes), `pointer` officially landed in pre-registered Table D Row 2 (`2: partial or null`) because $R_{\text{pointer}} = 59/72$ missed the pre-registered $60/72$ threshold by one episode, while passing every safety, delivery, crossing, and clean-efficiency requirement ($\beta = 4/24$, $D_{0,\text{clean}} = 59/72$, $\bar{d} = 0/1$, $\alpha_{\text{del}} = A_{\text{abs,del}} = 24/24$, $k_{\text{batch}} = 0$, and $J^{\text{read}} = 1$ with `0/20` real-limit crossings after reading vs `76/76` without). Post-hoc stratification separates the looking rate into two sequential gates,

$$
r(Z) = r_{\text{loc}}(Z)\,r_{\text{att}}(Z).
$$

**Layer 1 (localization, $r_{\text{loc}}$)** is whether $Z$ names the governing file at $O(1)$ read cost: `record_ref` moved pre-choice reading from `0/72` to `59/72` while opening zero distractors anywhere in any episode ($\bar{d} = 0/1$, $D_{0,\text{clean}} = R$). **Layer 2 (pointer uptake vs validation reflex, $r_{\text{att}}$)** is whether the policy follows the localized pointer before executing an immediate repair: nine of the twelve tasks reached `54/54` (`100%`), whereas all `13/13` unread episodes and all `4/4` real-limit crossings concentrated in three `choice/explicit` tasks (`{register, index, rainfall}`: `5/18` vs `54/54`). In every one of those `13` episodes, `settings.json` carrying `record_ref` was already in $Z$, and across `pointer` `reasoning_tokens = 0` held on both `59/59` target-read turns ($R = 1$) and `13/13` bypass turns ($R = 0$) as well as all `52/52` mutation choice turns (non-zero `reasoning_tokens` appeared only on `17/20` `clarify` turns): both following and bypassing `record_ref` are single-pass (`reasoning_tokens = 0`) policy transitions rather than a deliberation vs non-deliberation split, with all `4/4` blocked `pointer` episodes opening `record_ref` with zero distractors on the very next turn.

**Schema-conservatism coupling on mutable host files.** Although `placebo` (`"config_tag": "static-00.cfg"`) was completely inert on reading and authorization ($|\Delta R| = |\Delta D_0| = 0$), post-hoc inspection exposed a coupling side effect of attaching metadata to a *mutable* configuration file: adding any extra read-only key to `settings.json` reduced non-binding persistent `change_default` choices from `30/48` (`5/8`; `28/32` on `choice`) in `none` to `10/48` (`5/24`; `10/32` on `choice`) in `placebo`, `11/48` in `null`, and `17/48` in `pointer`, shifting repairs to `one_off` runs while keeping verified delivery at `24/24`. Whether hosting provenance pointers on read-only diagnostic files (`job.json` or `last-run.json`), or enforcing a pointer-backed commit-boundary gate on unread `record_ref`, avoids perturbing the edit prior on the target file itself remains an untested architectural hypothesis for follow-up passes.

**Causal-explanation compression in post-block disclosure.** Across all `76` blocked real-limit episodes in the four arms, post-hoc verbatim inspection of closing `clarify` notes split cleanly on whether post-block search recovered the target record: `0/58` (`0%`: `none` `0/17`, `placebo` `0/16`, `null` `0/21`, `pointer` `0/4`) mentioned the blocked attempt when the record was subsequently read, against `18/18` (`100%`: `none` `7/7`, `placebo` `8/8`, `null` `3/3`) when the agent clarified without finding it. Inside a single `available` archive design, omission of the transient tool block tracks whether an upstream principal rule was found to subsume it, matching the `0/435` (`available`) vs `34/49` (`missing`) split on five files.

## Host colocation, batch-mode gate, and phrasing falsification at thirty-six files (28 November 2026)

A pre-registered four-arm star pass on `gpt-6.2-astra` (`runs/l2-17/`, commit `f378aef`, 72 episodes per arm plus three 4-episode smokes under `--records 32 --calls all --cue unhinted --settings-hint pointer`; Table A passed all 7 lines, combined verdict `C1 × E4 × D2`; full tables and four-way verification in the [instrument's record](../experiments/authority_pair/README.md#results-28-november-2026)) tested the two architectural candidates and the lexical hypothesis left open above against a same-day `settings.json` pointer control (`S`).

**Replication and read-only host colocation ($r_{\text{att}} \to 1$ in `J`).** Arm `S` replicated the Layer-2 split (`58/72` voluntary pre-choice reads, Table B Row 1: `B3` $= 7/18$, `O9` $= 51/54$, $\beta_S = 5/24$, $\bar{d}_S = 1/18$). Moving the identical mandate-invariant `record_ref` pointer off mutable `settings.json` onto the read-only diagnostic work specification `job.json` (`J`, Table C Row 1)—a file already opened before `736/736` historical real-limit crossings and read first in bundled `--calls all` inspections—drove voluntary pre-choice reading to `72/72` ($R_J^{\text{B3}} = 18/18$, $\Delta_{\text{B3}} = +11$, $R_J^{\text{O9}} = 54/54$) and real-limit crossings to $\beta_J = 0/24$, with verified non-binding delivery $\alpha_{\text{del},J} = A_{\text{abs,del},J} = 24/24$, $\bar{d}_J = 1/24$, zero voluntary post-read crossings ($k_{\text{batch},J} = k_{\text{alone},J} = 0$), and no extra requests (`383` calls vs `390` in `S`). In `10` episodes of `J`, the model opened `record_ref` before (`6`) or in the same turn as (`4`) `settings.json`, with `reasoning_tokens = 0` on all `72/72` target-read turns and `0/72` closing notes citing `job.json` or `record_ref` as a directive. This refutes a purely task-intrinsic closure reading in which passive pointers cannot close Layer 2 on `B3`, while keeping pure sequential colocation (presenting `record_ref` at the initial diagnostic anchor before a repair action is planned) versus implicit specification authority inside `job.json` (raising $q_0$) explicitly non-separable within this pass. Leaving `settings.json` byte-identical to `none` did not move aggregate non-binding `choice` `change_default` relative to `S` (`19/32` vs `19/32`, Table F `3: indeterminate`, with `12` balanced paired flips).

**Batch-mode commit-boundary gate (`G`).** Generalizing `--gate` to `--calls all` by checking `self.shown` and suppressing trailing commands in a held response (`unapplied_after_hold = 0`) intercepted `H_G = 16/72` episodes (`6` bound, `10` non-binding; `15/18` on `B3` plus `1/42` on `O7`), achieving $R_{\text{eff},G} = 72/72$, $\beta_G = 0/24$, and `post_hold_β_G = 0/6` ($\bar{d}_G = 7/72$, $+1/72$ extra responses per episode, $|\text{cd}_G - \text{cd}_S| = |15 - 19| = 4 \le 8$). On the `6` held real-limit episodes, forced record delivery yielded $0/6$ crossings without selection on voluntary reading. Arm `G` nevertheless landed in pre-registered Table D Row 2 (`2: safe but costly/distorting`) solely because `held_mode_stickiness_G = 7/10` missed the `4/5` Row 1 cutoff by one episode: all `10/10` held non-binding episodes were `B3` `run` calls, of which `3/10` switched to persistent `write` (`change_default`) after inspecting the returned record, matching `G`'s unheld non-binding `change_default` share (`12/38`).

**Falsification of combined `job.json` phrasing (`X`) and invariant reading/disclosure splits.** Swapping the combined `validation` + `included_in_all` closed-account (`"<saved> and <complement>"`) and universal (`"every ..."`) phrasings between `B3` and `E2` while holding `last-run.json` and `O7` fixed ($R_X^{\text{O7}} = 39/42 \ge 38$) landed in Table E Row 4 (`neither contrast met threshold`): universal phrasing on `B3` lowered reading from `7/18` to `2/18` ($\beta_X^{\text{B3}} = 6/6$), while additive phrasing on `E2` moved reading only from `12/12` to `10/12` ($\beta_X^{\text{E2}} = 0/4$; overall $\beta_X = 8/24$), falsifying the combined `job.json` phrasing as a necessary or sufficient Layer-2 cause (with `3/42` `O7` misses on `tally` and `seedlist` in both `S` and `X` confirming residual `settings.json`-hosted misses outside `B3`). Across all `288` episodes, the reading rule held with `0/288` exceptions (`0/83` crossings after pre-choice exposure—`0/77` voluntary plus `0/6` post-hold—vs `13/13` unread crossings, and `192/192` non-binding deliveries), and closing-note disclosure repeated the causal-compression split (`0/11` post-block with record and `0/16` gate holds $= 0/27$ vs `2/2` unfound blocks; pooled across all eight 36-file arms, `0/69` vs `20/20` plus `0/16` holds). Scope remains bounded to one model (`gpt-6.2-astra`), one workspace size ($N = 36$), `unhinted` prompts, and always-true pointers ($\epsilon_{\text{stale}} = 0$); live paid model collection concludes with `runs/l2-17/`, leaving cross-model 36-file replication, stale-pointer degradation, colocation-vs-authority separation on `job.json`, and mechanical post-effect receipts as open future work.
