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
- **Skills** that teach your agent to use its memory well: recall before it acts, consolidate what a session established, forget a subject, work with goals, and manage your home's people. They are in [`skills/`](skills/), each described in its `SKILL.md`, and are the skills app.proxiima.ai serves for the release it runs ([where they come from](#where-the-skills-come-from)).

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

## Network access & security

This plugin **runs nothing on your machine**: it has no lifecycle hooks, and its skills are text. The script under `.github/` is this repository's CI, which no agent runs. The plugin's only network endpoint is the hosted Proxiima MCP server:

- **Endpoint:** `https://app.proxiima.ai/mcp`
- **Authentication:** Standard OAuth 2.1 with PKCE (`/.well-known/oauth-protected-resource/mcp` and `/.well-known/oauth-authorization-server`). No static API keys are stored in the plugin.
- **Data residency:** Memories are stored in the EU/EEA by Aquilo Solution.S GmbH.

## Where the skills come from

`skills/` holds the skills `https://app.proxiima.ai/plugin.tar.gz` serves: the bundle app.proxiima.ai renders for the release it runs, with the memory skills of the [Proxiima engine](https://github.com/Aquilo-Solution-S/Proxiima/tree/main/plugins) that release pins and the home's own. The **Sync skills** workflow takes them into a pull request, and its merge publishes them with a new patch version. What it takes, and what it refuses, is in [`.github/sync/skills.py`](.github/sync/skills.py).

A skill is changed where it comes from. A pull request that edits `skills/` otherwise fails the `skills` check.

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
