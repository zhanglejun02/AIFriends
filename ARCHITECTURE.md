# AIFriends architecture

This repository is a Django + Vue personal assistant. Login, conversation
storage, and memory persistence are wired. Model calls and tools are still
stubs.

## Modules

| Module | Django app | Responsibility |
| --- | --- | --- |
| Identity / persona | `backend/identity/` | Who the user is, and the companion's stable persona |
| Conversation | `backend/conversation/` | Sessions and turns for signed-in users |
| Memory | `backend/memory/` | Long-term recall, separate from the session window |
| Tools / permissions | `backend/tools/` | Capability registry and approval policy |
| Agent runtime | `backend/agent/` | Turn loop and model-provider seam |
| Web shell | `backend/web/` | SPA hosting and JWT token routes |
| UI shell | `frontend/src/` | Conversation-first workspace |

## Runtime loop

1. Read identity and persona.
2. If the user is signed in, load or create the conversation and save the turn.
3. Recall relevant memory, skipping forgotten items and search-blocked source turns.
4. Honor explicit remember / forget / list commands.
5. List tools allowed by the permission policy.
6. Call a model provider when one is configured.
7. Persist the assistant turn when a real reply exists.

Anonymous chat is allowed, but nothing is written. `agent.stubs.UnconfiguredModelProvider`
still refuses model calls. No vendor SDK or secret is present.

Deleting a memory blocks its source turns from search. Opening that chat still
shows the original text.

## Status APIs

- `GET /api/agent/status/`
- `GET /api/identity/status/`
- `POST /api/identity/register/`
- `GET /api/identity/me/`
- `GET /api/conversation/status/`
- `GET|POST /api/conversation/sessions/`
- `GET /api/memory/status/`
- `GET|POST /api/memory/`
- `GET /api/memory/export/`
- `GET /api/tools/status/`
- `POST /api/agent/turn/`
