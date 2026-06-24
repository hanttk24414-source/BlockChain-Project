# TraceMed Frontend Integration Notes

This file is a frontend-focused handoff based on the current backend code in:

- `tracemed_backend/settings.py`
- `tracemed_backend/urls.py`
- `medicine/urls.py`
- `medicine/views.py`
- `medicine/auth_views.py`
- `medicine/auth_serializers.py`
- `medicine/serializers.py`
- `medicine/permissions.py`
- `medicine/repository.py`
- `medicine/services/*.py`

## 1. Quick Start

- Local API base URL: `http://localhost:8000`
- Main API format: `application/json`
- Auth mode: JWT Bearer token
- Main data store: MongoDB
- Blockchain is optional and controlled by `BLOCKCHAIN_ENABLED`
- FE can call `GET /api/blockchain/status/` to know whether blockchain-specific UX rules should apply

Default frontend origins allowed by backend:

- `http://localhost:3000`
- `http://127.0.0.1:3000`
- `http://localhost:5173`
- `http://127.0.0.1:5173`

Suggested frontend env:

```env
VITE_API_BASE_URL=http://localhost:8000
```

Never put blockchain private keys or backend-only secrets in the frontend app.

## 2. Common Response Shapes

Success response:

```json
{
  "status": "success",
  "message": "Optional message",
  "count": 1,
  "pagination": {
    "limit": 50,
    "has_more": false,
    "next_cursor": null
  },
  "data": {}
}
```

Error response used by most custom endpoints:

```json
{
  "status": "error",
  "message": "Human-readable error",
  "errors": {}
}
```

Important:

- Not every success response includes `message`, `count`, `pagination`, or `data`.
- Some auth/permission failures can come from Django REST Framework as:

```json
{
  "detail": "Authentication credentials were not provided."
}
```

## 3. Auth Flow

### Login With MetaMask

Wallet address is the TraceMed account identity. Frontend connects MetaMask,
gets the current EVM wallet, asks backend for a message, lets MetaMask sign it,
then submits the signature to the main login endpoint.

Step 1: request login message.

`POST /api/auth/wallet/nonce/`

Request:

```json
{
  "wallet": "0x3213D3276C2d48b53766866A65aB4073F0219E4f"
}
```

Step 2: sign `data.message` with MetaMask, then login.

`POST /api/auth/login/`

Request:

```json
{
  "wallet": "0x3213D3276C2d48b53766866A65aB4073F0219E4f",
  "signature": "0x..."
}
```

Response:

```json
{
  "status": "success",
  "message": "Wallet login successful",
  "data": {
    "access": "<jwt-access-token>",
    "refresh": "<jwt-refresh-token>",
    "wallet": "0x3213D3276C2d48b53766866A65aB4073F0219E4f",
    "role": "manufacturer",
    "auth_method": "wallet",
    "user": {
      "username": "wallet_0x3213d3276c2d48b53766866a65ab4073f0219e4f",
      "roles": ["manufacturer"],
      "wallet_address": "0x3213D3276C2d48b53766866A65aB4073F0219E4f",
      "auth_method": "wallet"
    }
  }
}
```

### Refresh token

`POST /api/auth/refresh/`

Request:

```json
{
  "refresh": "<jwt-refresh-token>"
}
```

Response:

```json
{
  "status": "success",
  "message": "Token refreshed",
  "data": {
    "access": "<new-access-token>"
  }
}
```

### Current user

`GET /api/auth/me/`

Header:

```http
Authorization: Bearer <access-token>
```

Response returns the same `user` shape used in login.

### Frontend auth notes

- Store both `access` and `refresh`.
- Send `Authorization: Bearer <access>` for protected write APIs.
- On `401`, refresh once and retry. If refresh fails, log the user out.
- Use `user.roles` to decide which UI actions to show.

## 4. Roles and Permissions

Valid roles:

- `admin`
- `regulator`
- `manufacturer`
- `inspector`
- `logistics`
- `pharmacy`

Access rules:

- Public read: medicines list/detail, search, QR lookup, batch history, record list, blockchain read endpoints
- Medicine create/update/delete: `admin`, `regulator`, `manufacturer`
- Record create: any authenticated user with one of the six roles above
- `GET /api/auth/me/`: authenticated user only
- Blockchain role management: backend user must have `admin`

Extra rule when blockchain is enabled:

- Creating a medicine lot on-chain is effectively restricted to `manufacturer`.
- Record status transitions are role-sensitive:
  - `Produced`: `manufacturer`
  - `Inspected`: `inspector`
  - `InTransit`: `logistics`
  - `Delivered`: `pharmacy`
  - `Sold`: `pharmacy`
  - `Cancelled`: `manufacturer`
  - `Recalled`: depends on the current lot stage owner

If blockchain is disabled, record creation does not enforce the status-specific role mapping above.

## 5. Enums FE Should Reuse

### Medicine status

```ts
type MedicineStatus =
  | "Created"
  | "Produced"
  | "Inspected"
  | "InTransit"
  | "Delivered"
  | "Sold"
  | "Recalled"
  | "Cancelled";
```

### Blockchain sync status

```ts
type BlockchainSyncStatus = "disabled" | "synced" | "failed" | "skipped";
```

## 6. Useful Data Shapes

### API envelopes

```ts
type ApiSuccess<T> = {
  status: "success";
  message?: string;
  count?: number;
  pagination?: {
    limit: number;
    has_more: boolean;
    next_cursor: string | null;
  };
  data?: T;
};

type ApiError = {
  status: "error";
  message: string;
  errors?: Record<string, unknown>;
};
```

### User

```ts
type AuthUser = {
  id: number;
  username: string;
  email: string;
  roles: string[];
  is_staff: boolean;
  is_superuser: boolean;
};
```

### Medicine list item

`GET /api/medicines/` and `GET /api/search/` return a lightweight projection.

```ts
type MedicineListItem = {
  _id: string;
  medicine_code?: string;
  name: string;
  generic_name?: string;
  manufacturer: string;
  batch_number: string;
  category?: string;
  expiration_date: string;
  location?: string;
  status: MedicineStatus;
  quality_status?: string;
  blockchain_sync_status?: BlockchainSyncStatus | string;
  created_at?: string;
  updated_at?: string;
};
```

### Full medicine detail / QR payload

```ts
type MedicineDetail = {
  _id?: string;
  medicine_code?: string;
  name: string;
  generic_name?: string;
  dosage_form?: string;
  strength?: string;
  category?: string;
  manufacturer: string;
  batch_number: string;
  manufacture_date?: string;
  expiration_date: string;
  description?: string;
  location?: string;
  storage_condition?: string;
  quality_status?: string;
  status: MedicineStatus;
  temperature?: number | null;
  humidity?: number | null;
  blockchain_hash?: string;
  blockchain_lot_id?: number | null;
  blockchain_sync_status?: BlockchainSyncStatus | string;
  blockchain_error?: string;
  timestamp?: string;
  created_at?: string;
  updated_at?: string;
};
```

### Record

```ts
type MedicineRecord = {
  _id?: string;
  medicine_id?: string;
  batch_number: string;
  medicine_name?: string;
  location: string;
  status: MedicineStatus;
  temperature?: number | null;
  humidity?: number | null;
  quality_status?: string;
  timestamp?: string;
  blockchain_hash?: string;
  blockchain_lot_id?: number | null;
  blockchain_sync_status?: BlockchainSyncStatus | string;
  blockchain_error?: string;
  note?: string;
  created_at?: string;
  updated_at?: string;
};
```

### Batch history item

`GET /api/batches/<batch_number>/history/` returns a mixed array:

- backend records with `source: "backend"`
- synced blockchain events with `source: "blockchain"`

```ts
type BatchHistoryItem = {
  source: "backend" | "blockchain";
  timestamp?: string | number;
  status?: MedicineStatus;
  stage?: number;
  stage_text?: string;
  location?: string;
  note?: string;
  tx_hash?: string;
  block_number?: number;
  [key: string]: unknown;
};
```

Important:

- Backend record timestamps are serialized datetimes.
- Blockchain events may use Unix timestamp numbers.
- FE should normalize timestamps before displaying them.

## 7. Endpoints FE Will Use Most

### Health check

- `GET /`
- Plain text response: `TraceMed medicine app is working`

### Medicines

#### List medicines

- `GET /api/medicines/`
- `GET /api/medicines/?limit=50&cursor=<next_cursor>`

Notes:

- Cursor-based pagination
- Default `limit=50`, max `100`
- Data is a lightweight list projection, not the full document

#### Get medicine detail

- `GET /api/medicines/<medicine_id>/`

Notes:

- `medicine_id` is the MongoDB `_id` string
- Invalid id format returns `400`
- Missing item returns `404`

#### Create medicine

- `POST /api/medicines/`
- Protected

Minimal request:

```json
{
  "name": "Ibuprofen 400mg",
  "manufacturer": "TraceMed Pharma",
  "batch_number": "BATCH-DEMO-001",
  "expiration_date": "2028-01-31"
}
```

Important:

- Required fields: `name`, `manufacturer`, `batch_number`, `expiration_date`
- `batch_number` must be unique
- `medicine_code` is optional but unique when present
- Date fields use `YYYY-MM-DD`
- Successful create returns only the new `id`, not the full document
- If blockchain is enabled and transaction fails, data can still be saved with a warning state

#### Update medicine

- `PUT /api/medicines/<medicine_id>/`
- Protected

Notes:

- Backend accepts partial updates even though the method is `PUT`
- Response usually only contains a success message

#### Delete medicine

- `DELETE /api/medicines/<medicine_id>/`
- Protected

Note:

- This only deletes the medicine document. Related history records are not auto-deleted by current code.

### Search

- `GET /api/search/?q=<keyword>`
- `GET /api/search/?q=<keyword>&limit=25`

Notes:

- Exact match is tried first for `batch_number` and `medicine_code`
- Fallback is normalized prefix search across name, generic name, manufacturer, batch number, medicine code, and category
- Empty `q` returns `400`

### Records

#### List all records

- `GET /api/records/`
- `GET /api/records/?limit=50&cursor=<next_cursor>`

Notes:

- Cursor-based pagination
- Sorted ascending by `timestamp`, then `_id`

#### List records by medicine id

- `GET /api/records/<medicine_id>/`
- `GET /api/records/<medicine_id>/?limit=50&cursor=<next_cursor>`

Notes:

- `medicine_id` is the medicine Mongo `_id`
- No records returns `200` with an empty array

#### Create record

- `POST /api/records/`
- Protected

Minimal request:

```json
{
  "batch_number": "BATCH001",
  "location": "Pharmacy Warehouse A",
  "status": "Delivered"
}
```

Notes:

- FE only needs `batch_number`; backend resolves `medicine_id`
- `batch_number` must already exist in medicines
- Successful create returns only the new `id`
- Backend also updates the medicine current state from the record

Blockchain-specific behavior:

- `Recalled` uses `note` as the reason and needs at least 10 characters
- `Cancelled` uses `note` as the reason and needs at least 5 characters
- Failed blockchain sync does not always mean record creation failed in MongoDB

### QR and batch history

#### QR lookup

- `GET /api/batches/<batch_number>/qr/`
- Public

Use this for public QR pages. The lookup key is `batch_number`, not `medicine_id`.

#### Batch history

- `GET /api/batches/<batch_number>/history/`
- Public

Notes:

- Returns:
  - `medicine`
  - `history`
  - `backend_history_count`
  - `blockchain_history_count`
- Current implementation returns the full merged history
- `limit` and `cursor` are not applied in this endpoint
- History is already sorted chronologically by backend

### Blockchain diagnostics

- `GET /api/blockchain/status/`
- `GET /api/blockchain/sync-audit/`
- `GET /api/blockchain/lots/<blockchain_lot_id>/`
- `GET /api/blockchain/lots/<blockchain_lot_id>/history/`
- `GET /api/blockchain/events/`

These are useful for admin/demo/debug screens. They are read-only.

## 8. Input Rules FE Should Respect

### Medicine create/update

- `name`: required on create
- `manufacturer`: required on create
- `batch_number`: required on create, unique
- `expiration_date`: required on create, format `YYYY-MM-DD`
- `manufacture_date`: optional, format `YYYY-MM-DD`
- `status`: optional on create, defaults to `Created`

### Record create

- `batch_number`: required
- `location`: required
- `status`: required
- `temperature`: optional number or `null`
- `humidity`: optional number or `null`
- `quality_status`: optional string
- `note`: optional string, but required in practice for some blockchain actions

## 9. FE Edge Cases to Handle

- Create responses return `data.id`, while normal documents use `_id`.
- Search and medicine list do not include every medicine field.
- `PUT /api/medicines/<id>/` can return `Medicine unchanged`.
- Duplicate `batch_number` or `medicine_code` returns `409`.
- `GET /api/records/<medicine_id>/` can succeed with `data: []`.
- `GET /api/batches/<batch_number>/history/` mixes backend records and blockchain events with different field shapes.
- A successful write can still include blockchain sync problems such as `blockchain_sync_status: "failed"`.
- When blockchain is enabled, some writes can return `403` even if the user is authenticated, because the role does not match the requested status transition.

## 10. Recommended FE Screens

These API groupings map well to frontend pages/modules:

- Login page: `POST /api/auth/wallet/nonce/` then `POST /api/auth/login/`
- Session bootstrap: `GET /api/auth/me/`
- Medicine list page: `GET /api/medicines/`
- Medicine detail page: `GET /api/medicines/<id>/`
- Medicine create/edit page: `POST` and `PUT /api/medicines/...`
- Search bar / quick lookup: `GET /api/search/?q=...`
- Supply chain history page: `GET /api/records/<medicine_id>/`
- Public QR page: `GET /api/batches/<batch_number>/qr/`
- Public trace page: `GET /api/batches/<batch_number>/history/`
- Admin diagnostics page: blockchain read endpoints

## 11. Demo Wallet Roles for Local FE Testing

`python manage.py seed_auth_roles` creates role groups only. Accounts are EVM
wallets configured by backend environment variables.

| Role | Wallet env |
| --- | --- |
| admin | `ADMIN_WALLET_ADDRESS` |
| manufacturer | `MANUFACTURER_WALLET_ADDRESS` |
| inspector | `INSPECTOR_WALLET_ADDRESS` |
| logistics | `LOGISTICS_WALLET_ADDRESS` |
| pharmacy | `PHARMACY_WALLET_ADDRESS` |

If backend private keys are configured for blockchain transactions, backend can
derive the same role wallets from `*_PRIVATE_KEY`.

## 12. Suggested FE Integration Checklist

- Save `access`, `refresh`, and `user.roles` after login
- Add a single API client that injects the bearer token
- Add one refresh-token retry path for `401`
- Reuse shared enums for `status` and `blockchain_sync_status`
- Normalize `_id` and `id` handling in client models
- Normalize timestamps before rendering history items
- Treat blockchain sync failures as warning states, not always as hard create failures
- Use `batch_number` as the public QR/tracing key
