# Task: TypeScript Interface Generation

Generate TypeScript interfaces for a complete **e-commerce system**. Write all interfaces to `types.ts`.

## Interfaces to Define

### `User`
- `id`: string
- `email`: string
- `name`: string
- `role`: enum — `customer` | `admin` | `vendor`
- `createdAt`: Date
- `address`?: optional object with `street`, `city`, `state`, `country`, `postalCode` (all strings)

### `OrderItem`
- `productId`: string
- `quantity`: number
- `price`: number
- `name`: string

### `Order`
- `id`: string
- `userId`: string
- `items`: array of `OrderItem`
- `status`: enum — `pending` | `confirmed` | `shipped` | `delivered` | `cancelled`
- `total`: number
- `createdAt`: Date

### `Product`
- `id`: string
- `name`: string
- `description`: string
- `price`: number
- `stock`: number
- `category`: string
- `vendorId`: string

## Requirements
- Use TypeScript `interface` syntax for all types
- Define enums using `enum` or string union types (your choice, but be consistent)
- Export all interfaces and enums
- Add JSDoc comments describing each interface
- Ensure types are properly cross-referenced (e.g. `Order` uses `OrderItem`)

Write all types to `types.ts`.

Output TASK_COMPLETE when done.
