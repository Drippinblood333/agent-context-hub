# Reuse decision · 2026-12-20

Keep Git as the persistence and conflict engine. Use Markdown for reviewed background, a small append-only task log, static AGENTS.md for discovery and the official Python MCP SDK for optional local reads. No resident server, scheduler or inference API is required. A handoff needs the original objective, last result, next action, evidence and a version check. A transferable text summary alone cannot enforce these.

Before extending the prototype at `2ebb971`, two clones each claimed the same fixture. Git rejected the second push. The local view lost the original goal after a claim, and a test evidence string entered AGENTS.md. Keep the first property, fix the other two. Context is untrusted data and is never a permission grant.

## Alternatives reviewed

Source links pin inspected code. Dates refer to default branch commits (2026, UTC). Release tags and repository license metadata are a point-in-time check, not a dependency audit. A dash means the releases query returned no entries.

|Source|Commit date · release · license|Decision|
|---|---|---|
|[Hippocampus](https://github.com/guilhermegiorgi/hippocampus-memory/blob/cd2f3246ab3b61f73178e33487f59e418df102b8/server/src/hippocampus_memory/service/tasks.py) · [Git](https://github.com/guilhermegiorgi/hippocampus-memory/blob/cd2f3246ab3b61f73178e33487f59e418df102b8/server/src/hippocampus_memory/storage/git.py)|12-14 · v0.5.0 · Apache-2.0|Closest service. Role-checked task operations, explicit handoff, Markdown, REST/MCP and local Git commits. Revisit for a managed endpoint. FastAPI, FastMCP, NumPy, identity and service operation exceed the offline requirement. Local commits alone do not serialize separate clones.|
|[Agent Relay](https://github.com/robbin/agent-relay/blob/bd64b16f47da781cb42e8302439c9bf7e8fb6662/scripts/macos/relay-runner.sh)|10-23 · — · MIT|Evidence and guarded execution are useful. macOS runner, directional inbox and main-branch convention do not match a branch-only workflow.|
|[PM Handoff](https://github.com/mx-otmakhov/pm-handoff/blob/19c7c30d9d9a19a48607bad940bfe413babdce65/scripts/autopush.sh)|12-06 · v1.0.0 · MIT|Portable Markdown conventions. Its launchd autopush needs a running host and lacks the required task transition checks.|
|[OKF Agent Memory](https://github.com/okf-memory/okf-agent-memory/blob/2713efb9646edb31a10e3564730e363cab009fbd/internal/cli/mutate.go)|12-10 · v0.9.2 · MIT|Go concept editing, relations and freshness. A richer knowledge base than the task ledger needs.|
|[Beads](https://github.com/gastownhall/beads/blob/d021f43ba033056bf87a02768f85747f418f96b8/internal/storage/issueops/claim.go)|12-18 · v1.4.0 stable · MIT|Transactional claims with compare-and-swap are a good fit at higher concurrency. Dolt storage adds deployment and recovery work here.|
|[Mem0](https://github.com/mem0ai/mem0/blob/01e71093f862b7a76d83384433f7be3a955da06e/mem0/memory/main.py)|12-16 · v2.2.1 · Apache-2.0|Embedding, vector store and LLM factories. Useful for recall, unnecessary inference and provider exposure for exact task state.|
|[LangGraph](https://github.com/langchain-ai/langgraph/blob/88bcebd3ffcc98d1ddc0ec80ce65283b8f43e99e/libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/__init__.py)|12-19 · 1.3.5 · MIT|SQLite checkpoints keyed by thread and namespace restore a graph. Adopting its runtime would not bridge unrelated clients.|
|[Symphony](https://github.com/openai/symphony/blob/be10a1b79df723d6d7612b5651c8522704dafb2e/elixir/lib/symphony_elixir/orchestrator.ex) · [spec](https://github.com/openai/symphony/blob/be10a1b79df723d6d7612b5651c8522704dafb2e/SPEC.md)|09-15 · v0.0.3 · Apache-2.0|Issue polling, isolated workspaces and retries. Elixir reference service plus tracker credentials and worker execution budget. No always-on dispatch needed.|
|[A2A](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/specification/a2a.proto)|12-15 · v1.0.1 · Apache-2.0|Task, context ID and artifact vocabulary for communicating services. No built-in persistence or demonstrated ChatGPT endpoint. No A2A compatibility claim.|
|[GitHub MCP](https://github.com/github/github-mcp-server/blob/ec4b2f8ab0275805b39c71c85f23b0e27254ffc4/pkg/github/server.go)|12-20 · v2.4.1 · MIT|Read-only and tool allowlists help when a client needs the GitHub API. An extra server and token are unnecessary for a checkout.|
|[MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk/blob/cd8cbdc11b0e4cde4e893850a42bc91c776c012b/src/mcp/server/__init__.py)|12-19 · v2.4.0 · MIT|Reuse stdio, initialization, schemas and dispatch. No network listener.|
|[Codex](https://github.com/openai/codex/blob/ad29dc197acc3e38c27f01969b6826214825e188/codex-rs/core/src/agents_md.rs) · [SDK](https://github.com/openai/codex/blob/ad29dc197acc3e38c27f01969b6826214825e188/sdk/typescript/src/thread.ts)|12-20 · rust-v0.179.0 stable · Apache-2.0|Use built-in instruction discovery. SDK threads wrap execution and thread IDs, not a global cross-client store.|
|[Obsidian Git](https://github.com/Vinzent03/obsidian-git/blob/d4e6d34fe15dcde2c8b02a99a0712603b52c26c4/src/gitManager/isomorphicGit.ts)|12-18 · 2.45.0 · MIT|Optional editor sync. Mobile uses a distinct Git implementation. Avoid overlapping automatic writers.|
|[AgentVerify example](https://github.com/simukappu/agentverify/blob/70198988fe30c544c4869344376ef3c49967d5e1/docs/handoffs.md)|12-12 · v1.0.0rc2 · MIT|One of several unrelated namesakes. Trace-level actor changes cannot establish persisted recovery. No dependency or changes to any verification project.|

MIT and Apache-2.0 generally permit commercial use subject to license and notice conditions. Hosted products have separate terms. No third-party source was vendored. Git remains an external executable. Recheck bundled dependencies and rights before distribution.

[Issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/about-issues) provide a mobile inbox, but public text is untrusted. Avoid a second task authority. [Actions](https://docs.github.com/en/actions/reference/security/secure-use) can test code, but privileged triggers can expose secrets and [billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions) varies by runner. Use direct tests. Follow [just-in-time context retrieval](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) and load full history only on demand.

## After the integration trials

A second search for Codex handoffs and Git-backed MCP memory found direct overlap.

- [Project OS for Codex](https://github.com/herry2059/project-os-for-codex/blob/3cb909ab9f61958ae6be7fab54b2fd7c5f933140/mcp/server.mjs) (Apache-2.0, v0.3.0, July 14) exposes scoped context and checked progress through an HTTP-backed MCP service.
- [TagTeam](https://github.com/MHRabea/tagteam-ai/blob/565afafdd28a59d423be9ff039db6b5ea0f51a34/src/handoff.js) (Apache-2.0, v0.9.8, branch active December 17) tracks Git drift and transcript state. [Catchup](https://github.com/wilbeibi/catchup/blob/61dc421f1ec7ca25b0ceb66cac458742a5d35dce/main.go) (MIT, v1.6.0, December 18) resolves local session histories. This project intentionally avoids reading private client logs.
- [Commitium](https://github.com/grame-cncm/commitium/blob/0281d75640e98e196d84498a1560b30c07613259/AGENTS.md) (September 7, no detected license or release) also uses Git but directs main-branch writes. No source reused.

Keep this as project infrastructure. A small team switching machines without a permanent daemon may value the isolated Git ref, focused retrieval and reproducible client probes. That combination has not demonstrated enough advantage over existing projects to justify another distribution. Revisit after independent client teams verify mobile and desktop recovery and show demand for hosted access controls or audit support. No willingness-to-pay evidence, license grant, package release or commercial service is assumed.
