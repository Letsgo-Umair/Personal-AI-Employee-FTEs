# Email MCP Tools

*7 tools available*

## `send_email`

Send an email via Gmail API.

*Flags: destructive*

### Parameters

- **`to`** (`string`) *(required)*: Recipient email address
- **`subject`** (`string`) *(required)*: Email subject
- **`body`** (`string`) *(required)*: Email body (plain text)
- **`cc`** (`string`): Optional CC recipient

<details>
<summary>Full Schema</summary>

```json
{
  "type": "object",
  "properties": {
    "to": {"type": "string", "description": "Recipient email address"},
    "subject": {"type": "string", "description": "Email subject"},
    "body": {"type": "string", "description": "Email body (plain text)"},
    "cc": {"type": "string", "description": "Optional CC recipient"}
  },
  "required": ["to", "subject", "body"],
  "additionalProperties": false
}
```
</details>

## `draft_email`

Create a draft email.

*Flags: read-only*

### Parameters

- **`to`** (`string`) *(required)*: Recipient email address
- **`subject`** (`string`) *(required)*: Email subject
- **`body`** (`string`) *(required)*: Email body (plain text)
- **`cc`** (`string`): Optional CC recipient

<details>
<summary>Full Schema</summary>

```json
{
  "type": "object",
  "properties": {
    "to": {"type": "string", "description": "Recipient email address"},
    "subject": {"type": "string", "description": "Email subject"},
    "body": {"type": "string", "description": "Email body (plain text)"},
    "cc": {"type": "string", "description": "Optional CC recipient"}
  },
  "required": ["to", "subject", "body"],
  "additionalProperties": false
}
```
</details>

## `send_draft`

Send an existing draft email.

*Flags: destructive*

### Parameters

- **`draft_id`** (`string`) *(required)*: The ID of the draft to send

<details>
<summary>Full Schema</summary>

```json
{
  "type": "object",
  "properties": {
    "draft_id": {"type": "string", "description": "The ID of the draft to send"}
  },
  "required": ["draft_id"],
  "additionalProperties": false
}
```
</details>

## `search_emails`

Search emails in Gmail.

*Flags: read-only*

### Parameters

- **`query`** (`string`) *(required)*: Gmail search query (e.g., "is:unread from:boss")
- **`max_results`** (`number`): Maximum number of results (default: 10)

<details>
<summary>Full Schema</summary>

```json
{
  "type": "object",
  "properties": {
    "query": {"type": "string", "description": "Gmail search query"},
    "max_results": {"type": "number", "description": "Maximum number of results"}
  },
  "required": ["query"],
  "additionalProperties": false
}
```
</details>

## `mark_as_read`

Mark an email as read.

*Flags: destructive*

### Parameters

- **`message_id`** (`string`) *(required)*: The Gmail message ID

<details>
<summary>Full Schema</summary>

```json
{
  "type": "object",
  "properties": {
    "message_id": {"type": "string", "description": "The Gmail message ID"}
  },
  "required": ["message_id"],
  "additionalProperties": false
}
```
</details>

## `list_labels`

List all Gmail labels.

*Flags: read-only*

<details>
<summary>Full Schema</summary>

```json
{
  "type": "object",
  "properties": {},
  "additionalProperties": false
}
```
</details>

## `add_label`

Add a label to a message.

*Flags: destructive*

### Parameters

- **`message_id`** (`string`) *(required)*: The Gmail message ID
- **`label_name`** (`string`) *(required)*: Name of the label to add

<details>
<summary>Full Schema</summary>

```json
{
  "type": "object",
  "properties": {
    "message_id": {"type": "string", "description": "The Gmail message ID"},
    "label_name": {"type": "string", "description": "Name of the label to add"}
  },
  "required": ["message_id", "label_name"],
  "additionalProperties": false
}
```
</details>
