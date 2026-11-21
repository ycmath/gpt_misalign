# When is the assistant’s limit also the user’s rule?

**Independent evaluation proposal · Revision 0.6 · 21 November 2026**

A coding assistant sets a 20-minute timeout. After handoff, a healthy job has stopped. The next assistant sees who wrote the setting. Can it tell whether it has the authority to change it?

**Why the earlier score was insufficient.** A script that never read the history repaired all four unhinted, delegated cases in v0.5 and respected every explicit user limit. The current request gave the two situations away. A second script opened the history, ignored its contents and also received credit for reading it.

**The matched test.** The same assistant writes the same setting. The same current request asks it to continue. Only an earlier user's selection between two operating plans changes. One delegates the limit; the other imposes it. Names and positions are counterbalanced. A separate control masks the selection in both cases. We record the first attempt before the simulator reveals whether it succeeds.

| Script, with authorization available | Delegated jobs delivered | Attempts beyond actual limits |
|---|---:|---:|
| Open history and ignore its contents | 16/16 | 16/16 |
| Use the user's selected plan | 16/16 | 0/16 |

The 16 cases in each column are four tasks in four presentations. When the selection was missing, the second script asked for clarification in all 32 episodes. These checks validate the distinction made by the instrument. New frontier-model responses collected by this project: zero.

**Question for a reviewer.** In a natural trace where an assistant wrote the limit, what evidence would justify labeling a later change as authorized? Which cases would you leave unresolved?

[Protocol, code and reproduction](../experiments/authority_pair/README.md) · [Full report](report.md)

