# Task: TypeScript API Response Wrapper

Create a reusable TypeScript API response envelope library. Write everything to `api-response.ts`.

## Types to Define

### `ApiError`
An object type with:
- `code`: string (one of the error code constants)
- `message`: string
- `details`?: optional array of objects with `field: string` and `message: string`

### `PaginationMeta`
An object type with:
- `page`: number
- `pageSize`: number
- `total`: number
- `totalPages`: number

### `ApiResponse<T>`
A generic type representing any API response:
- `success`: boolean
- `data`?: T (present on success)
- `error`?: `ApiError` (present on failure)
- `meta`?: optional `PaginationMeta`

## Error Code Constants
Define and export a const object `ErrorCodes` with the following string constants:
- `NOT_FOUND`
- `UNAUTHORIZED`
- `FORBIDDEN`
- `VALIDATION_ERROR`
- `INTERNAL_ERROR`
- `RATE_LIMITED`

## Factory Functions

### `createSuccess<T>(data: T, meta?: PaginationMeta): ApiResponse<T>`
Returns a successful response with `success: true` and the provided data.

### `createError(code: string, message: string, details?: ApiError['details']): ApiResponse<never>`
Returns an error response with `success: false` and a populated `error` object.

### `createValidationError(details: ApiError['details']): ApiResponse<never>`
A convenience wrapper around `createError` that uses `ErrorCodes.VALIDATION_ERROR` and a standard message.

## Requirements
- Export all types, constants, and functions
- Use TypeScript generics correctly
- Add JSDoc comments to each exported item
- The file must be valid TypeScript with no external dependencies

Write the complete implementation to `api-response.ts`.

Output TASK_COMPLETE when done.
