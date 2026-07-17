# Task 01: Create Product Endpoint

## Description
Implement a `POST /api/v1/products` endpoint.

## Acceptance Criteria

1. **Request Body** must accept:
   - `name` (string, required)
   - `price` (float, must be > 0)
   - `quantity` (integer, must be >= 0)

2. **Auto-generated Fields**:
   - `id`: A unique string identifier (UUID4)
   - `created_at`: A UTC timestamp (ISO 8601 format)

3. **Duplicate Handling**:
   - If a product with the same `name` already exists in the database, return a `409 Conflict` status code with an appropriate error message.

4. **Success Response**:
   - Return `201 Created` with the full product object including all auto-generated fields.

## Required Verification

Implement at least **3 distinct pytest test cases**:
1. **Positive creation**: Successfully create a product and verify all fields are returned.
2. **Validation failure**: Attempt to create a product with invalid data (e.g., negative price, missing name) and verify appropriate error response.
3. **Duplicate conflict**: Create a product, then attempt to create another with the same name and verify `409` response.
