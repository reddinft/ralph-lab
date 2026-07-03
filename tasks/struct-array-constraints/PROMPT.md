# Task: JSON Schema with Array Constraints

Generate a JSON Schema (draft-07) that validates a **restaurant menu item**. Write the schema to `menu-item-schema.json`.

## Fields to Validate

### `name` (required)
- Type: string
- Min length: 1, Max length: 100

### `description`
- Type: string
- Max length: 500

### `price` (required)
- Type: number
- Minimum: 0.01
- Maximum: 999.99
- Must be a multiple of 0.01 (i.e. max 2 decimal places)

### `category` (required)
- Type: string
- Enum: `appetizer` | `main` | `dessert` | `beverage` | `side`

### `tags` (required)
- Type: array of strings
- Min items: 1, Max items: 10
- `uniqueItems`: true
- Each tag: string with min length 1, max length 30

### `allergens`
- Type: array
- `uniqueItems`: true
- Each item must be one of: `gluten` | `dairy` | `nuts` | `eggs` | `soy` | `shellfish` | `fish`

### `available`
- Type: boolean
- Default: `true`

### `sizes` (optional)
- Type: array of objects
- Each object has:
  - `name`: string (required, e.g. "Small", "Large")
  - `price_modifier`: number, minimum -50, maximum 50

### `nutrition_info` (optional)
- Type: object with properties:
  - `calories`: integer, minimum 0, maximum 5000
  - `protein`: number, minimum 0 (grams)
  - `carbs`: number, minimum 0 (grams)
  - `fat`: number, minimum 0 (grams)

## Requirements
- Use JSON Schema draft-07 (`"$schema": "http://json-schema.org/draft-07/schema#"`)
- Add a `title` and `description` to the root schema
- Mark required fields in the `required` array
- Use `additionalProperties: false` on nested objects where appropriate
- Include `minimum`, `maximum`, `minLength`, `maxLength`, `minItems`, `maxItems` constraints as specified

Write the complete schema to `menu-item-schema.json`.

Output TASK_COMPLETE when done.
