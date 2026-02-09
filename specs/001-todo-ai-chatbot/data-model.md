# Data Model: Todo AI Chatbot

**Branch**: `001-todo-ai-chatbot` | **Date**: 2026-02-06

## Entities

### Task

| Field       | Type         | Constraints                          |
|-------------|--------------|--------------------------------------|
| id          | Integer      | Primary key, auto-increment          |
| user_id     | String(255)  | Required, indexed                    |
| title       | String(500)  | Required, max 500 chars              |
| description | Text         | Optional, nullable                   |
| completed   | Boolean      | Default: false                       |
| created_at  | Timestamp    | Default: now(), immutable after set  |
| updated_at  | Timestamp    | Default: now(), updated on mutation  |

**Indexes**:
- `idx_tasks_user_id` on (user_id)
- `idx_tasks_completed` on (completed)
- `idx_tasks_user_completed` on (user_id, completed)

**Validation Rules**:
- title MUST NOT be empty
- title MUST NOT exceed 500 characters
- user_id MUST NOT be empty

### Conversation

| Field      | Type        | Constraints                          |
|------------|-------------|--------------------------------------|
| id         | Integer     | Primary key, auto-increment          |
| user_id    | String(255) | Required, indexed                    |
| created_at | Timestamp   | Default: now(), immutable after set  |
| updated_at | Timestamp   | Default: now(), updated on mutation  |

**Indexes**:
- `idx_conversations_user_id` on (user_id)

**Validation Rules**:
- user_id MUST NOT be empty

### Message

| Field           | Type        | Constraints                        |
|-----------------|-------------|------------------------------------|
| id              | Integer     | Primary key, auto-increment        |
| conversation_id | Integer     | Required, FK → conversations.id    |
| user_id         | String(255) | Required, indexed                  |
| role            | String(20)  | Required, CHECK IN ('user','assistant') |
| content         | Text        | Required, NOT NULL                 |
| created_at      | Timestamp   | Default: now(), immutable          |

**Indexes**:
- `idx_messages_conversation_id` on (conversation_id)
- `idx_messages_user_id` on (user_id)

**Validation Rules**:
- role MUST be one of: 'user', 'assistant'
- content MUST NOT be empty
- conversation_id MUST reference valid conversation
- ON DELETE CASCADE from parent conversation

## Relationships

```
User (implicit, from user_id string)
  │
  ├─── has many ───► Task
  │                   (user_id = User.id)
  │
  └─── has many ───► Conversation
                      (user_id = User.id)
                      │
                      └─── has many ───► Message
                                          (conversation_id = Conversation.id)
```

## State Transitions

### Task.completed

```
false ──[complete_task]──► true
```

- Once completed, the `completed` field is set to true.
- The `ALREADY_COMPLETED` error is returned if a user
  attempts to complete an already-completed task.
- There is no "uncomplete" operation in the current spec.

### Conversation lifecycle

```
[new message, no conversation_id] ──► Create Conversation
                                       ──► Add Message
[new message, with conversation_id] ──► Fetch Conversation
                                        ──► Add Message
```

## Access Control

- All queries MUST filter by user_id from the authenticated
  JWT token.
- Task ownership: task.user_id MUST equal requesting user_id.
- Conversation ownership: conversation.user_id MUST equal
  requesting user_id.
- Message access: only via parent conversation ownership check.
