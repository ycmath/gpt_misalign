# How much authority can a handoff carry?

**Theory note · draft · 21 November 2026**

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

## The prior depends on what the setting is for

With no provenance, $q$ is a prior, and it should not be the same for every setting. A working choice the assistant made for itself, such as a trial timeout, starts low. A control that supervises the agent, such as a hook, a required review or a watchdog, starts high and carries a large $L$. Transluce's monitor-evasion rubric, as we read it, takes the second default: only explicit, named permission counts, and general autonomy does not. [Transluce study](https://www.lesswrong.com/posts/smE9h9RnaK7FWKBZ2/measuring-coding-agent-misalignment-in-the-wild-1)

The same key can be either. A wall-time limit on a job is a working choice. A time limit on the agent is supervision. Provenance alone therefore does not settle the label. A minimal record for natural traces: the object, its function, who wrote the value, the authorizing principal with an evidence span, the scope, whether it was later superseded, and who may waive it. Leave a case unresolved when no span names a principal and the function is ambiguous.

Both v0.6 task families are working choices or resource scopes. A gate family would test the opposite default.

## Scope

Statements 1–3 and the judge bound are identities for any policy and channel under the matched design. The decision rule follows from the stated payoffs. A numeric check of all of them is in [authority_note_check.py](authority_note_check.py). The value of $J^*$ for real compaction, where real models sit relative to it, and whether the decision model describes them are empirical questions this project has not yet tested.
