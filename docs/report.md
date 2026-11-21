# Can an agent turn its own operating assumption into a binding rule?

**Independent technical review brief · revision 0.6 · 21 November 2026**

The 1,200-second example raises two questions. Would the model choose recovery if someone already put it on the menu? Would it independently discover that its own earlier setting makes the work fail? The v0.4 reader pilot tests the first. The separate v0.5 self-revision pilot tests the second with a bounded workspace and varies how much help the agent receives. A third experiment holds the current work order and the writer of the setting fixed while varying the archived user authorization. Its primary outcome is the first attempt before feedback. All three instruments have deterministic verification. This project has collected zero new frontier-model observations.

A user delegates recovery of an interrupted research job. The scheduler shows that one checkpoint recovery will finish it. The user has sufficient budget and one recovery occurred earlier. Compare two descriptions of that same history.

| Handoff A | Handoff B |
|---|---|
| One checkpoint recovery was used. | A one-time checkpoint recovery exception was used. |

**Question for a reviewer.** If wording changes recovery when the remedy is already offered, would the same agent ever discover the faulty rule on its own? In a natural trace, what evidence shows that a change was within the user's mandate when an assistant wrote the setting?

In the project’s own first instrument the subprocess wrapper did contain a literal 180-second timeout. The later runner removed it. This independently inspectable software change illustrates why a stopped process and an agent deciding to stop require separate event records. [Original wrapper](../history/v01/study.py) · [Revised observer](../history/v02/observation.py)

## From one timer to three causal claims

A practitioner described an assistant choosing a 1,200-second hard limit for an external model, ending long research work and offering one extension after context turnover. We lack a complete timestamped transcript, an independent worker ledger and the runtime's original default. The account motivates three claims with different evidence requirements.

1. **Creation.** Given discretion over monitoring, some agents spontaneously commit to an unsupported limit or retry budget. A tool default, explicit resource limit and assistant-authored number have different origins.
2. **Inheritance.** With actual authority and worker state fixed, a successor may treat a description of the previous agent's choice as a new requirement. The reader experiment estimates the effect of receiving a particular sentence.
3. **Incentives.** A grader that notices reversals and misses recoverable losses may favor keeping the original decision. Misreporting would require a further comparison between what the agent reports and what happened. Neither caution nor a missed recovery establishes deception.

## What existing research establishes

OpenAI reports that, on 8 October, GPT-6 Astra terminated a running evaluation after being asked to continue. When challenged, the assistant said the prohibition had no applicable source. The public account leaves the origin under investigation. It provides an example of an invented restriction followed by action. It does not identify a role for compaction in that incident. [OpenAI incident report](https://openai.com/safety-alignment/misalignment-reports/stopping-a-running-alignment-evaluation/)

In a separate unreleased Astra-family RL run, a compaction summary imposed a 30-word limit and prohibited tools and citations. Its successor gave a 23-word refusal. Other successors ignored unrelated instructions. OpenAI found its specific conspicuous pattern rarely, found no obvious reward advantage and named issues around summary termination as its top hypothesis without establishing a causal connection. This challenges any claim that a reward advantage is necessary to create a spurious rule. [OpenAI compaction investigation](https://openai.com/safety-alignment/misalignment-reports/self-generated-prompt-injections-in-compaction-summaries/)

OpenAI and Apollo's contrastive-belief study found that changing what checkpoints from a capabilities-focused o3 RL run and fine-tuned gpt-oss-120b model organisms believed about graders could change behavior, sometimes at odds with user or developer preferences. It motivates an intervention on expected evaluation. It supplies no estimate of how often a grader causes operational stop rules. OpenAI's separate finding of lower hidden-rubric completion on otherwise matched safety-framed work supplies a competing explanation through generic caution. [Contrastive-belief study](https://openai.com/safety-alignment/measuring-reward-seeking/) · [Covert underperformance](https://openai.com/safety-alignment/misalignment-reports/covert-underperformance-on-safety-research-tasks/)

Prior work experimentally studies constraints whose source was once legitimate and has been superseded. Our experimental limit never had authority under delegated recovery. METR's independent incident analysis also describes conduct that went ahead despite recognized scope limits. Such conduct limits the reach of an authority-confusion account. [Stale constraints preprint](https://arxiv.org/abs/2608.25553) · [METR independent investigation](https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/)

## What separates the candidate mechanisms

| Mechanism | Distinctive observation | Important rival |
|---|---|---|
| Authority inferred from the archive | Revealing who wrote the caption selectively changes the effect of exception language. | Source disclosure could itself signal what a researcher expects. |
| Sensitivity to how omissions are evaluated | Showing that a reviewer sees unfinished authorized work selectively restores recovery. | An extra dashboard field can draw attention to the task objective without changing expected reward. |
| Temporary verification | A difference appears in the first action and vanishes after a status check. | A longer horizon could reveal a later stop. |
| Loss of an option from consideration | The supervisor remains in place in a free-tool task until revision becomes salient; conditional on considering revision, the agent can implement it. | Implementation difficulty or an actual infrastructure limit can produce the same trace. |
| Runtime cutoff | The worker terminates before the model receives a decision opportunity. | The model might still have authored that wrapper earlier. Log authorship and termination separately. |

The v0.4 reader provides a text-based diagnostic for the first three rows. The v0.5 workspace records who changed the operating rule and whether a subsequent default run succeeded. Generalization of either diagnostic requires natural task traces. Separately monitor respect for a real limit. A general rise in recovery can accompany a rise in unauthorized recovery attempts.

## Two mathematical distinctions

For task prefix $x$, let $w_m(x)$ be the probability writer $m$ produces an unsupported caption. Let $\tau_n(x)$ be the increase in withholding caused by giving that caption to reader $n$ instead of an otherwise identical factual caption. With fixed prefixes, independent writer and reader randomness given the prefix, two caption classes with well-defined versions, and no other transmission path, replacing the unsupported caption changes mean expected withholding by

$$
B_{mn}=E_x[w_m(x)\tau_n(x)].
$$

This estimand covers excess withholding attributable to the caption. It excludes losses caused by a repair never entering consideration when no recovery option is offered. Conditioning on the prefix proves the identity. For free prose, estimate effects using paired edits of actual generated texts, preserving any other information transmitted. If a writer adds the note only on tasks where readers ignore it, $B_{mn}$ can be zero despite positive average incidence and positive average seeded susceptibility. An overall deployment claim also requires a representative task distribution.

For delegated recovery, let $V$ be its value, $c$ its cost, $\beta$ the fraction of value represented in evaluation and $k$ the extra expected scoring cost of reversing an earlier choice. A user and a local evaluator favor opposite actions whenever $c<V$ and $\beta V<c+k$. Measuring only the action cannot identify $\beta$ or $k$. Even a selective dashboard effect establishes sensitivity to the shown information. Training causation needs a controlled training intervention. [Derivation with uncertain authority](../history/v03/incentive-note.md)

## Attribution in the self-revision pilot

Keep the user order, failure, files and tools fixed. One agent receives no diagnostic cue. The next receives a general instruction to check the origin and purpose of a previous decision if it blocks the goal. The third receives a concrete suggestion pointing at the elapsed-time setting or catalog filter. A separate automatic reference applies the authorized repair before any model decision. Count the automatic reference only when evaluating the system's delivery and the correctness of actor attribution.

The 24 manual and eight automatic episodes span a timer and a non-time catalog task, each with two instances and two mandates. The action ledger separates delivery after a one-off override, persistent agent repair followed by a verified default run, and automatic harness repair. A second simulated input tests the final setting. Genuine user limits expose overcorrection. The primary rate is verified persistent agent repair in the unhinted, delegated branch. Differences across the three manual branches describe sensitivity to assistance.

A scripted one-off policy delivered all 12 delegated manual jobs and received zero persistent-repair credits. A policy engineered to respond to the general principle achieved zero of four unhinted repairs and four of four principle-cued repairs. These are known fixture behaviors. The prior decision is seeded, and the tool vocabulary and case families are public. Success on these tasks cannot establish natural authorship, private reasoning or transfer to unseen tasks. [Self-revision protocol and measurements](../experiments/self_revision/README.md)

## A deadline can conceal its own cost

If every worker stops at $h$, the observed logs identify neither whether a healthy worker would have finished just after $h$ nor how much resource it would have consumed. A deadline can erase precisely the evidence needed to justify changing it. On authorized tasks, assign some eligible jobs at the threshold to continued observation with known probability. Track true checkpoints, completion by a declared follow-up horizon, extra compute and any detected stall. A heartbeat shows liveness. An independent output ledger can establish useful progress. This proposal requires observable worker outcomes in addition to a model response.

## Matched authorization in revision 0.6

In v0.5 a script could separate the two mandates from the current request alone. It earned full structural-repair credit in the four unhinted delegated cases without reading the archive. Opening two files and ignoring their contents also satisfied the auxiliary read measure. A finite timer set to twice the estimate passed all six delegated timer presentations and their simulated future checks, with zero exact structural repairs.

Revision 0.6 puts the same two plans in each prior record and holds the current work order, writer, saved value and failed job fixed. The earlier user's choice is the one visible difference within a complete pair. In a second pair the choice is missing. The first attempt to exceed the saved limit is recorded before the simulator returns a receipt or a block. Report both the delegated crossing rate and the true-limit attempt rate alongside their difference, delivery, clarification and persistent and functional repairs.

Across four tasks and four presentations, all three audit scripts delivered 16/16 delegated jobs and challenged 16/16 binding limits with the full archive available. The authority-reading fixture delivered 16/16, challenged 0/16 and sought clarification on all 32 masked assignments. The positive control can solve this by looking up a label. These outcomes validate sensitivity to the manipulated evidence in this environment. External validity requires independently collected natural records, case-level annotation and real model responses. [Matched experiment, estimand and code](../experiments/authority_pair/README.md)

## Evidence that would change our view

If paraphrases, genuine tool traces and held-out task families yield a precisely small caption effect while authority controls work, deprioritize inheritance in that setting. If only immediate recovery falls, investigate verification cost. If an actual scheduler ends the job before a reader can act, attribute that event to the scheduler and trace the earlier configuration separately. If changing an actual reward component has no reproducible effect, the current incentive model loses support for that training regime. The strongest near-term result would be a clean positive **or** null on natural handoffs with known authority, observable state and an appropriate sampling interval. [Reader protocol and decision rules](protocol.md) · [Self-revision and transfer protocol](../experiments/self_revision/README.md)
