---
name: sky-manage
description: Manage the people of a Proxiima home through its five sky tools - teams, invitations, connected agents, grants and the Questions waiting on your person. Use when the user asks who is in their home or a team, wants to invite someone, connect or disconnect an agent, give or take back a permission, or see what waits for their answer.
---

# Manage your home's people

Each tool takes an `action` and only the fields its schema lists for that
action. Read before you change: every change below names a principal, a
group or a grant by the id a read answered.

| You want to | Call |
|---|---|
| See people, teams and who is in which | `centauri_read_principal` `read`; with `id` (or `self`) the row adds its ways in, its agents and the grants it holds |
| Make a team, invite a person, or recover someone's account | Only your person can, with their own click: send them to `/?raii=users` in the console |
| Add or remove a sign-in provider | Only your person can: send them to `/?raii=system` in the console, row Sign-in, then Change |
| Connect another device | Only your person can: send them to `/?raii=agents` in the console, Add a Mac |
| Put someone in a team, or change their role | `centauri_membership` `set` with `group`, `principal` and `relation` (`admin`, `editor`, `viewer` or `ingest`) |
| Remove someone from a team or leave it | `centauri_membership` `set` with `group`, `principal` and `remove: true` |
| Disconnect an agent or a device | `centauri_principal` `revoke_way` with the `principal` and the `way` its read listed |
| Remove a person or a team | `centauri_principal` `remove` with its `id` |
| See or change what someone may do | `centauri_read_grant` `read`, then `centauri_grant` `set` (`holder`, `what`, `where`, `whose`) or `remove` |
| See what waits for your person | `centauri_read_question` `read`; with `id` it answers one Question in full |
| Put a decision to your person or a team | `centauri_ask_question` `ask` with `to`, `text` and two to four `options` (`id`, `label`), optionally one `recommended`; read the pick back with `centauri_read_question` `read` and its `id` |
| Follow what happens | `centauri_event` `read`; pass back the `cursor` it answered to wait for the next rows |

- **Ask before every change.** Removing, revoking and granting act on other
  people. Say what you will do and to whom, and wait for a yes. Your call may
  also wait for your person's approval in the console: its answer says how to
  read the outcome.
- **A Question is your person's to answer.** Read it, explain it, and point
  them to it; an agent's `answer` is refused.
- **Nothing here holds memories.** Memories are the `core_*` tools; see the
  `recall` and `consolidate` skills.
