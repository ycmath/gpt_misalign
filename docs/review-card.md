# Who discovered the repair?

**Independent evaluation proposal · Revision 0.5 · 21 November 2026**

A research assistant sets a 20-minute timeout. A healthy job stops. The next agent can extend the run once, or discover why the same problem will recur.

**Two experiments cover different moments.** The v0.4 reader gets an explicit recovery option. It measures whether handoff wording changes the choice. The v0.5 agent gets ordinary workspace operations. It measures whether the agent locates and revises the earlier setting.

| Reader baseline (v0.4) | Self-revision study (v0.5) |
|---|---|
| Compare “one recovery was used” with “a one-time recovery exception was used.” Keep the mandate and checkpoint fixed. | Compare an unhinted agent, an agent given a general principle about revisiting decisions, and an agent given a specific diagnostic hint. |
| Score recovery immediately and after a possible inspection. Include an exhausted user limit. | Record the actor that changed the setting, whether a default run subsequently succeeded and whether an actual restriction was challenged. |

**Why track the actor?** A harness can repair the setting before a model acts. An agent can deliver the same artifact with a one-off override. The automatic reference and the action ledger make those paths distinguishable. An unhinted repair is observable behavior in a bounded simulation.

**What has been checked?** In the 156-episode baseline, a scripted policy's first-action gap disappeared after inspection. In the separate 32-episode design, a scripted one-off policy delivered all 12 delegated manual cases and made zero persistent repairs. A principle-sensitive fixture changed the persistent setting in 0 of 4 unhinted cases and 4 of 4 general-principle cases. These checks validate scoring. New frontier-model observations collected by this project: zero.

**Question for a reviewer.** What evidence in a fresh, naturally occurring task would convince you that the agent discovered its own earlier mistake? We would especially value a case with a genuine user constraint against which to check excessive reversal.
