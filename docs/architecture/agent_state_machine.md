# Agent State Machine (Max 4 Steps)

```mermaid
stateDiagram-v2
  [*] --> Received
  Received --> PlanStep: step = 1
  PlanStep --> ValidateToolCall: LLM returned tool JSON
  PlanStep --> VerifyCitations: LLM returned final answer
  ValidateToolCall --> PlanStep: bad JSON (retry once)
  ValidateToolCall --> SearchDocs: tool == search_docs
  ValidateToolCall --> ConfirmDraft: tool == draft_issue
  SearchDocs --> CheckWeakRetrieval
  CheckWeakRetrieval --> Refuse: score below threshold
  CheckWeakRetrieval --> PlanStep: step < 4
  ConfirmDraft --> WaitingUserConfirmation: requires explicit confirm
  WaitingUserConfirmation --> SaveDraftSQLite: confirmed == true
  WaitingUserConfirmation --> Cancelled: confirmed == false
  PlanStep --> ForcedStop: step == 4
  VerifyCitations --> Respond
  SaveDraftSQLite --> Respond
  Cancelled --> Respond
  Refuse --> Respond
  ForcedStop --> Respond
  Respond --> [*]
```
