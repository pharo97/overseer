# System

## Components

```mermaid
flowchart LR
  user([User]) --> web[Web app]
  web --> api[API]
  api --> db[(Database)]
  api --> queue[[Job queue]]
  queue --> worker[Worker]
  worker --> ext[(External API)]
```

## Main flows

### <Flow name>

```mermaid
sequenceDiagram
  actor U as User
  participant W as Web
  participant A as API
  participant D as DB
  U->>W: <action>
  W->>A: <request>
  A->>D: <query>
  D-->>A: <rows>
  A-->>W: <response>
  alt <failure>
    A-->>W: <error shape>
  end
```

## Failure table

| Dependency | When it is down or slow | User sees | Recovery |
| --- | --- | --- | --- |
| <Database> | <…> | <…> | <…> |

## Security and secrets

Where each secret lives, who can read it, how it rotates.
