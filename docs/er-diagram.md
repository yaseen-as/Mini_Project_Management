# ER Diagram

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : creates
    USERS ||--o{ TASKS : "is assigned"
    PROJECTS ||--o{ TASKS : contains
    USERS ||--o{ PROJECT_MEMBERS : "member of"
    PROJECTS ||--o{ PROJECT_MEMBERS : "has member"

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

    PROJECT_MEMBERS {
        int project_id PK,FK "projects.id (CASCADE)"
        int user_id PK,FK "users.id (CASCADE)"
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
- `project_members` is the many-to-many join controlling **access**: a
  developer can only list/read projects (and their tasks) where a matching
  `(project_id, user_id)` row exists. Admins bypass this and see everything.
  Both FKs `CASCADE`, so deleting a project or user clears its membership rows.
  Members are chosen by an admin at project-creation time.
