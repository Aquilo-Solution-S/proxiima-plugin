# Proxiima Plugin

> Agentic memory shared across all your AI tools — source-grounded, EU-hosted, free to start.

Proxiima gives your AI tools one neutral, durable memory at [https://app.proxiima.ai/](https://app.proxiima.ai/). What one agent learns in a session, every other connected agent can recall — with full provenance back to where each piece of knowledge came from.

## Key capabilities

- **Four memory kinds with lineage:** store Facts (what happened), derive Abstractions (patterns grounded in facts), record Perspectives (judgments), and track checkable Goals across sessions.
- **Tiered recall and search:** search by meaning, keywords, tags, or time range, and trace any conclusion back to its underlying source facts and attached files.
- **Private and shared team spaces:** your personal memory stays private; group spaces let teams share what their agents learn with role-based access control.
- **Open source and EU-hosted:** built on the open-source [Proxiima engine](https://github.com/Aquilo-Solution-S/Proxiima) (Apache-2.0) and hosted in the EU/EEA by Aquilo Solution.S GmbH.

Free to start (1,000 memories, 5,000 agent reads/month, personal spaces). Upgrade anytime for higher limits and shared team groups.

## What the server's tools can do

The hosted MCP server at `https://app.proxiima.ai/mcp` exposes 23 tools across Proxiima's memory engine and home management, all gated by the signed-in user's permissions:

- **Read and search:** list spaces (`core_memory_spaces`), recall context (`core_recall`), search memories (`core_search_memories`), walk provenance (`core_think`), inspect citations (`core_fact`), read full memories (`centauri_read_memory`), check retention (`core_retention`), view home status (`centauri_home`), read pending Questions (`centauri_question`), and follow activity events (`centauri_event`).
- **Create and update:** store facts (`core_remember`), record utterances (`core_record_utterance`), commit multi-item episodes (`core_episode_commit`), derive abstractions and perspectives (`core_derive`, `core_interpret`), upload files (`core_upload`), restore forgotten memories (`core_restore`), and move memories between spaces (`core_transfer`).
- **Delete and erase:** hide or permanently delete/erase memories (`core_forget`), set automatic memory deletion/retention windows (`core_set_retention`), and remove people, teams, or a deleted team's memories (`centauri_principal`).
- **Publish and share:** create, edit, decompose, close, **share**, and **publish** goals and grant bounded goal access to other people or groups (`core_goal`).
- **Change access and permissions:** invite people, create teams, **revoke** connected agents or devices (`centauri_principal`), add or remove group members and **change roles** (`core_membership`, `centauri_membership`), and **grant, modify, or revoke permissions** (`centauri_grant`).

Proxiima tools do **not** process payments, transfer funds, or send external messages on a user's behalf.

## What this plugin includes

- **Remote MCP server:** Connects directly to `https://app.proxiima.ai/mcp` over Streamable HTTP with OAuth 2.1 + PKCE sign-in.
- **Skills:**
  - `recall` — Find the right spaces to read, choose between `core_recall`, `core_search_memories`, and `core_think`, read full memories, and trace conclusions back to their underlying Facts.
  - `consolidate` — Decide what a session established, record missing Facts, and derive Abstractions that supersede contradicted conclusions.
  - `forget` — Find every version of a subject's memories and derived conclusions, forget them in their spaces, and re-derive what still holds from surviving grounds.
  - `goals` — Frame checkable Goals with motivating Perspectives and supporting evidence, decompose into child goals, share only after explicit confirmation, and close with evidence.
  - `sky-manage` — Inspect and manage teams, invitations, connected agents, permissions, and pending Questions in your Proxiima home (always asking before any change).

## Getting started

1. Create a free account (or sign in) at [https://app.proxiima.ai/](https://app.proxiima.ai/).
2. Install this plugin in your AI tool:

   - **Claude Code:**
     ```text
     /plugin install proxiima --marketplace Aquilo-Solution-S/proxiima-plugin
     ```
   - **Claude.ai / Claude Desktop:** Enable **Proxiima** from the Claude Directory (or add `https://app.proxiima.ai/mcp` as a custom connector).
   - **Cursor / Grok Build:** Install **Proxiima** from **Customize** (Marketplace), or copy this repository into `~/.cursor/plugins/local/proxiima` for local testing.
   - **Grok:**
     ```sh
     grok plugin install https://github.com/Aquilo-Solution-S/proxiima-plugin --trust
     ```
3. Authorize access via OAuth when prompted.

### Example prompts

- *"Remember these two facts in Proxiima: our API deploys happen on Thursdays, and our last three releases shipped without rollback. Then derive an abstraction summarizing our release cadence."*
- *"What does Proxiima know about our release cadence, and which underlying facts support that conclusion?"*
- *"Create a goal in Proxiima titled 'Launch API v2' with verifiable completion criteria and break it into two child goals."*
- *"Consolidate what we established in this session into Proxiima."*
- *"Forget our old staging server IP across Proxiima."*

## Optional: send your conversations

`proxiima-conversations` is a second plugin. It does nothing until you install it and turn it on. From then it sends what you typed and what your agents answered to your own space in Proxiima, one conversation turn at a time, so an agent can search them later and turn them into notes.

Its source is the open-source engine's [`plugins/proxiima-conversations`](https://github.com/Aquilo-Solution-S/Proxiima/tree/main/plugins/proxiima-conversations). This repository holds no copy: its marketplace names one commit of that folder.

1. Install it:
   - **Claude Code:** `claude plugin marketplace add Aquilo-Solution-S/proxiima-plugin`, then `claude plugin install proxiima-conversations@proxiima-plugin`.
   - **Codex:** `codex plugin marketplace add Aquilo-Solution-S/proxiima-plugin`, then `codex plugin add proxiima-conversations@proxiima-plugin`, and trust its hooks in `/hooks`.
   - **Grok:** `grok plugin marketplace add Aquilo-Solution-S/proxiima`, then `grok plugin install proxiima-conversations --trust`. Grok reads the engine's own marketplace, which follows its main branch.
2. Ask your agent: *"Set up sending my conversations to Proxiima."* It signs in with a code you confirm at app.proxiima.ai, shows what it found on this machine, asks how long turns are kept, and sends nothing before you say what to send.
3. Change or stop it the same way: *"Leave this project out."* *"Keep my turns for 30 days."* *"Stop sending my conversations."*

What it sends and what it leaves out:

- **Sent:** what you typed and each agent's answer. Tool input and output, thinking, and what an agent said on its way to a tool call are not.
- **Credentials** in known formats, and values named as a password, secret, token or key, are replaced by their kind before a turn leaves your machine. A password written in a sentence is not found.
- **Every turn is one memory** in your own space and counts toward your plan's memories.
- **You say how long turns are kept:** a number of days, or for good. Proxiima erases conversation turns older than that, also ones it already holds. Notes your agent made from them stay.

## Network access & security

The `proxiima` plugin ships **no local scripts, binaries, or lifecycle hooks**. Its only network endpoint is the hosted Proxiima MCP server:

- **Endpoint:** `https://app.proxiima.ai/mcp`
- **Authentication:** Standard OAuth 2.1 with PKCE (`/.well-known/oauth-protected-resource/mcp` and `/.well-known/oauth-authorization-server`). No static API keys are stored in the plugin.
- **Data residency:** Memories are stored in the EU/EEA by Aquilo Solution.S GmbH.

The optional `proxiima-conversations` plugin is different, which is why it is a plugin of its own:

- **It runs a script.** One Python file, standard library only, started by two hooks: when a turn ends and at your next prompt. The hook returns at once and adds nothing to the model's context.
- **It reads** the session files Claude Code, Codex and Grok keep on your machine.
- **It sends** turns to the server you signed it in to, and signs in at the issuer that server names. It follows no redirect.
- **It keeps** its own sign-in (OAuth device grant) and its settings in `~/.proxiima-conversations`. The sign-in file is readable by you only.

## Self-hosted deployments

Running your own Proxiima server? See the open-source engine and deployment-agnostic plugins in [Aquilo-Solution-S/Proxiima](https://github.com/Aquilo-Solution-S/Proxiima).

## Links & support

- **Website & App:** [https://app.proxiima.ai/](https://app.proxiima.ai/)
- **Interactive Demo** (no account required): [https://app.proxiima.ai/demo](https://app.proxiima.ai/demo)
- **Engine Documentation:** [https://github.com/Aquilo-Solution-S/Proxiima/tree/main/docs](https://github.com/Aquilo-Solution-S/Proxiima/tree/main/docs)
- **Privacy Policy:** [https://app.proxiima.ai/privacy](https://app.proxiima.ai/privacy)
- **Terms of Service:** [https://app.proxiima.ai/terms](https://app.proxiima.ai/terms)
- **Imprint:** [https://app.proxiima.ai/imprint](https://app.proxiima.ai/imprint)
- **Support:** [GitHub Issues](https://github.com/Aquilo-Solution-S/proxiima-plugin/issues) or [info@aquilo-solutions.com](mailto:info@aquilo-solutions.com)

## License

Apache License 2.0. See [LICENSE](LICENSE).
