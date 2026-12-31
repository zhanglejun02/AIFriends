# AIFriends architecture

This repository is a Django + Vue personal assistant. The current pass only
puts module boundaries in place. Memory, tools, and model calls are stubs.

## Modules

| Module | Django app | Responsibility |
| --- | --- | --- |
| Identity / persona | `backend/identity/` | Who the user is, and the companion's stable persona |
| Conversation | `backend/conversation/` | Sessions and turns |
| Memory | `backend/memory/` | Curated long-term recall, separate from the session window |
| Tools / permissions | `backend/tools/` | Capability registry and approval policy |
| Agent runtime | `backend/agent/` | Turn loop and model-provider seam |
| Web shell | `backend/web/` | SPA hosting and JWT token routes |
| UI shell | `frontend/src/` | Conversation-first workspace |

## Runtime loop (not wired)

1. Read identity and persona.
2. Load the conversation window.
3. Recall relevant memory.
4. List tools allowed by the permission policy.
5. Call a model provider.
6. Execute approved tools and persist the turn.

`agent.stubs.UnconfiguredModelProvider` refuses every call. No vendor SDK or
secret is present.

## Status APIs

- `GET /api/agent/status/`
- `GET /api/identity/status/`
- `GET /api/conversation/status/`
- `GET /api/memory/status/`
- `GET /api/tools/status/`
- `POST /api/agent/turn/` returns 503 with an empty reply
