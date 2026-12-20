# Verification · 2026-12-20 UTC

## Final regression · 074db34

[19/19 core tests](evidence/final/core.txt), [20/20 Codex App Server trials](evidence/final/codex.txt) and [5/5 Python SDK trials](evidence/final/mcp.txt) passed after separating the fixtures and checking push-only URL rewrites and missing repository metadata. No manual prompt transfers, repeated context explanations or manual repairs in the 25 scripted trials. Both rounds exercise the same scenarios. Do not pool them as independent evidence of model reliability.

## Initial run · ffce569

|Experiment|Observed|Boundary|
|---|---|---|
|[Core and startup](evidence/core.txt)|17/17 tests plus a Codex prompt inspection|The static guide loaded. No mutable task result in the guide. No inference.|
|[CLI → Codex App Server → fresh CLI](evidence/codex.txt)|20/20 scripted trials|New isolated home, Codex process, ephemeral thread and stdio MCP server each trial. Official tool calls, no model turn.|
|[CLI → MCP SDK → fresh CLI](evidence/mcp.txt)|5/5 scripted trials|Independent Python SDK process per trial. Also checked a new read-only server and stale-write rejection.|
|GitHub branch round trip|1/1 public fixture|Real push, clone, App Server receipt, push, connector read and sender fast-forward. Same cloud computer.|
|Independent model decisions, mobile-origin Cloud, physical local device|0 measured|Success rate undefined. No extrapolation to these platforms.|

The two scripted suites used separate temporary bare repositories. Each trial queued a unique task, claimed it, addressed a handoff, recovered the original goal, wrote a receipt and verified the final revision, result, evidence and next step. Log IDs refer to disposable commits. Reruns will create new IDs. The test harness supplied the operations. Manual prompt transfers, repeated background explanations and manual repairs during these 25 trials were all zero. This measures the protocol, not a ≥95% autonomous-agent SLA. No model API, hosted runner or paid service was started by these tests. Subscription usage and billing were not independently metered.

Reproduce against `ffce569` with `bash verify.sh`, then, with the optional SDK, `python3 verify_mcp.py --codex --samples 20` and `python3 verify_mcp.py --samples 5`. The harness accepts at most 50 trials and does not retry failed operations.

## Hosted receipt

The task ID is `recover`. For the archived snapshot run `python3 hub.py --store "$PWD/examples/weather" show --task recover`. The public project queue is separate. GitHub file retrieval matched the blob in each checkout. The receiver selected its task by recipient, checked the original objective and sample against the ledger, and recorded its result via the official Codex App Server MCP API. An independent read-only thread checked completion. Publication used reviewed Git operations on the feature branch.

|Step|Commit|events.jsonl blob|
|---|---|---|
|Sent|3bed7e8bcc263fb91ef65007063558e56f1414e9|1c4363db96fc1b0e813945cafd0f2fa4674aaf58|
|Received|cc6715b9c36db680727597aeaa2b168b665c47f3|1a12ff856d1235f4559f72b5f39467f7b443b60c|

Post-receipt local data revision was `521dccae56037104f373f41d59b5084cc93cb7a57c2546ebda95eb2ae1e08eb6`. The optional private GitHub driver rejected the public destination. Only the bare Git mode has a successful automated shared-store write test. No private GitHub deployment is implied.
