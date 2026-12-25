# ADR 0004: Store GitHub Issue Drafts Locally in SQLite

- **Status:** Accepted
- **Context:** Version 1 explicitly excludes posting to real GitHub repositories and aims for minimal infrastructure.
- **Decision:** Persist issue drafts locally in SQLite (`data/storage/sqlite/docsbot.db`) via repository classes and versioned SQL migrations.
- **Consequences:** Zero external database server, safe local review/export, easy migration to Postgres if scaled later.
