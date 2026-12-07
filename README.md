# Proxiima Plugin

Official plugin for [Proxiima](https://app.proxiima.ai/) — one neutral, source-grounded memory underneath Claude, Codex, Grok, ChatGPT, and Cursor.

Every agent you connect reads from and adds to your memory across apps and sessions, while keeping where every piece of knowledge came from. Private memory stays private; group spaces let teams share what their agents learn.

## What this plugin includes

- **Remote MCP server**: Connects directly to `https://app.proxiima.ai/mcp` over Streamable HTTP with OAuth 2.1 + PKCE sign-in.
- **Skills**:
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
   - **Grok:**
     ```sh
     grok plugin install https://github.com/Aquilo-Solution-S/proxiima-plugin --trust
     ```
3. Authorize access via OAuth when prompted.

### Example prompts

- *"Recall what Proxiima knows about our deployment process before we change it."*
- *"Consolidate what we established in this session into Proxiima."*
- *"Track a goal in Proxiima for shipping v2.0 and break it into checkable child goals."*
- *"Forget our old staging server IP across Proxiima."*
- *"Show who is in my Proxiima team and which agents are currently connected."*

## Network access & security

This plugin ships **no local scripts, binaries, or lifecycle hooks**. Its only network endpoint is the hosted Proxiima MCP server:

- **Endpoint**: `https://app.proxiima.ai/mcp`
- **Authentication**: Standard OAuth 2.1 with PKCE (`/.well-known/oauth-protected-resource/mcp` and `/.well-known/oauth-authorization-server`). No static API keys are stored in the plugin.
- **Data residency**: Memories are stored in the EU/EEA by Aquilo Solution.S GmbH.

## Self-hosted deployments

Running your own Proxiima server? See the open-source engine and deployment-agnostic plugins in [Aquilo-Solution-S/Proxiima](https://github.com/Aquilo-Solution-S/Proxiima).

## Links & support

- **Website & App**: [https://app.proxiima.ai/](https://app.proxiima.ai/)
- **Interactive Demo** (no account required): [https://app.proxiima.ai/demo](https://app.proxiima.ai/demo)
- **Open-Source Engine**: [https://github.com/Aquilo-Solution-S/Proxiima](https://github.com/Aquilo-Solution-S/Proxiima)
- **Privacy Policy**: [https://app.proxiima.ai/#privacy](https://app.proxiima.ai/#privacy)
- **Terms of Service**: [https://app.proxiima.ai/#terms](https://app.proxiima.ai/#terms)
- **Imprint**: [https://app.proxiima.ai/#imprint](https://app.proxiima.ai/#imprint)
- **Support**: [info@aquilo-solutions.com](mailto:info@aquilo-solutions.com)

## License

Apache License 2.0. See [LICENSE](LICENSE).
