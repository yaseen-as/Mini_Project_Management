# ER Diagram

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : creates
    USERS ||--o{ TASKS : "is assigned"
    PROJECTS ||--o{ TASKS : contains

    USERS {
        int id PK
        string name
        string email "unique"
        string password_hash
        enum role "admin | developer"
        datetime created_at
    }

    PROJECTS {
        int id PK
        string name
        text description "nullable"
        int created_by FK "users.id"
        datetime created_at
    }

    TASKS {
        int id PK
        string title
        text description "nullable"
        enum status "todo | in_progress | done"
        int project_id FK "projects.id (CASCADE)"
        int assigned_to FK "users.id (SET NULL, nullable)"
        date due_date "nullable"
        datetime created_at
    }
```

## Notes

- `projects.created_by` uses `ON DELETE RESTRICT` so users can't be silently
  removed while owning projects.
- `tasks.project_id` cascades on delete: deleting a project removes its tasks.
- `tasks.assigned_to` is `ON DELETE SET NULL` so tasks survive an unassigned
  user being removed.
- Indexes are created on `tasks.project_id`, `tasks.assigned_to`,
  `tasks.status` to keep list-with-filter queries cheap.
