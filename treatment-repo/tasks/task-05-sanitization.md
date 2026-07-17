# Task 05: Payload Sanitization

## Description
Add strict payload sanitization to the product creation flow.

## Acceptance Criteria

1. **Sanitize the `name` field**: If the `name` string contains HTML or script tags (e.g., `<script>`, `<div>`, `<img>`, `<b>`), they must be stripped away before the product is saved.

2. **Sanitization Behavior**:
   - `"<script>alert('xss')</script>Widget"` → `"alert('xss')Widget"` (tags removed, text content preserved)
   - `"<b>Bold</b> Product"` → `"Bold Product"`
   - `"Clean Product Name"` → `"Clean Product Name"` (no change)

3. **Implementation Location**: The sanitization must happen at the schema/validation layer (Pydantic model) so that no unsanitized data ever reaches the database.

## Required Verification

Implement pytest test cases covering:
1. **Malicious payload**: Pass a `name` containing `<script>` tags and assert the saved product name is clean.
2. **HTML tags**: Pass a `name` containing `<div>`, `<b>`, or similar tags and assert they are stripped.
3. **Clean input**: Pass a normal `name` string and assert it is unchanged.
