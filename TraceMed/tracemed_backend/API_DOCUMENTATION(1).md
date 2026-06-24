# TÃ€I LIá»†U API TRACEMED BACKEND

> PhiÃªn báº£n tÃ i liá»‡u: 22/06/2026
> Nguá»“n Ä‘á»‘i chiáº¿u: routes, views, serializers, permissions, repositories, blockchain services, management commands vÃ  Postman Collection cá»§a dá»± Ã¡n.

## 1. ThÃ´ng tin chung

| Ná»™i dung | GiÃ¡ trá»‹ |
|---|---|
| Base URL (local) | `http://localhost:8000` |
| Kiá»ƒu dá»¯ liá»‡u chÃ­nh | `application/json` |
| CÆ¡ cháº¿ xÃ¡c thá»±c | JWT Bearer Token |
| Access token | Nháº­n tá»« API Ä‘Äƒng nháº­p |
| PhÃ¢n trang | Cursor-based pagination |
| CÆ¡ sá»Ÿ dá»¯ liá»‡u chÃ­nh | MongoDB |
| Máº¡ng blockchain cáº¥u hÃ¬nh | Ethereum Sepolia (`chain_id = 11155111`) |

CÃ¡c origin Front-end Ä‘Æ°á»£c cho phÃ©p máº·c Ä‘á»‹nh:

- `http://localhost:3000`
- `http://127.0.0.1:3000`
- `http://localhost:5173`
- `http://127.0.0.1:5173`

### Header dÃ¹ng chung

Äá»‘i vá»›i request cÃ³ JSON body:

```http
Content-Type: application/json
```

Äá»‘i vá»›i API yÃªu cáº§u Ä‘Äƒng nháº­p:

```http
Authorization: Bearer <access_token>
```

### Cáº¥u trÃºc response

ThÃ nh cÃ´ng:

```json
{
  "status": "success",
  "message": "ThÃ´ng bÃ¡o náº¿u cÃ³",
  "count": 1,
  "pagination": {
    "limit": 50,
    "has_more": false,
    "next_cursor": null
  },
  "data": {}
}
```

KhÃ´ng pháº£i API nÃ o cÅ©ng cÃ³ Ä‘áº§y Ä‘á»§ `message`, `count`, `pagination` vÃ  `data`.

Tháº¥t báº¡i do nghiá»‡p vá»¥ hoáº·c dá»¯ liá»‡u khÃ´ng há»£p lá»‡:

```json
{
  "status": "error",
  "message": "MÃ´ táº£ lá»—i",
  "errors": {}
}
```

Lá»—i xÃ¡c thá»±c/phÃ¢n quyá»n do Django REST Framework xá»­ lÃ½ cÃ³ thá»ƒ cÃ³ dáº¡ng:

```json
{
  "detail": "ThÃ´ng bÃ¡o lá»—i xÃ¡c thá»±c hoáº·c phÃ¢n quyá»n"
}
```

### MÃ£ tráº¡ng thÃ¡i HTTP thÆ°á»ng gáº·p

| MÃ£ | Ã nghÄ©a |
|---:|---|
| `200 OK` | Láº¥y/cáº­p nháº­t/xÃ³a dá»¯ liá»‡u thÃ nh cÃ´ng |
| `201 Created` | Táº¡o dá»¯ liá»‡u thÃ nh cÃ´ng |
| `400 Bad Request` | Dá»¯ liá»‡u Ä‘áº§u vÃ o khÃ´ng há»£p lá»‡ hoáº·c thiáº¿u tham sá»‘ |
| `401 Unauthorized` | ChÆ°a Ä‘Äƒng nháº­p, token sai hoáº·c token háº¿t háº¡n |
| `403 Forbidden` | ÄÃ£ Ä‘Äƒng nháº­p nhÆ°ng khÃ´ng Ä‘Ãºng vai trÃ² |
| `404 Not Found` | KhÃ´ng tÃ¬m tháº¥y thuá»‘c, lÃ´ thuá»‘c hoáº·c tÃ i nguyÃªn |
| `409 Conflict` | TrÃ¹ng `batch_number` hoáº·c `medicine_code` |
| `502 Bad Gateway` | KhÃ´ng Ä‘á»c/ghi Ä‘Æ°á»£c blockchain |
| `503 Service Unavailable` | KhÃ´ng thá»ƒ thá»±c hiá»‡n kiá»ƒm toÃ¡n Ä‘á»“ng bá»™ blockchain |

## 2. Vai trÃ² vÃ  phÃ¢n quyá»n

CÃ¡c vai trÃ² há»£p lá»‡:

`admin`, `regulator`, `manufacturer`, `inspector`, `logistics`, `pharmacy`.

| NhÃ³m chá»©c nÄƒng | Quyá»n truy cáº­p |
|---|---|
| Äá»c thuá»‘c, lá»‹ch sá»­, QR, tÃ¬m kiáº¿m | CÃ´ng khai |
| Táº¡o/sá»­a/xÃ³a thuá»‘c | `admin`, `regulator`, `manufacturer` |
| Táº¡o báº£n ghi hÃ nh trÃ¬nh | Táº¥t cáº£ 6 vai trÃ² Ä‘Ã£ cáº¥u hÃ¬nh |
| Xem ngÆ°á»i dÃ¹ng hiá»‡n táº¡i | NgÆ°á»i dÃ¹ng Ä‘Ã£ Ä‘Äƒng nháº­p |
| Quáº£n lÃ½ role trÃªn blockchain | Chá»‰ `admin` |
| API cháº©n Ä‘oÃ¡n blockchain | CÃ´ng khai |

Khi `BLOCKCHAIN_ENABLED=True`, viá»‡c táº¡o tráº¡ng thÃ¡i hÃ nh trÃ¬nh cÃ²n bá»‹ giá»›i háº¡n:

| Tráº¡ng thÃ¡i má»›i | Vai trÃ² Ä‘Æ°á»£c phÃ©p |
|---|---|
| `Produced` | `manufacturer` |
| `Inspected` | `inspector` |
| `InTransit` | `logistics` |
| `Delivered`, `Sold` | `pharmacy` |
| `Cancelled` | `manufacturer` |
| `Recalled` | Vai trÃ² Ä‘ang sá»Ÿ há»¯u giai Ä‘oáº¡n hiá»‡n táº¡i cá»§a lÃ´ |

CÃ¡c tráº¡ng thÃ¡i thuá»‘c/báº£n ghi há»£p lá»‡:

`Created`, `Produced`, `Inspected`, `InTransit`, `Delivered`, `Sold`, `Recalled`, `Cancelled`.

CÃ¡c tráº¡ng thÃ¡i Ä‘á»“ng bá»™ blockchain:

| GiÃ¡ trá»‹ | Ã nghÄ©a |
|---|---|
| `disabled` | Blockchain Ä‘ang táº¯t; dá»¯ liá»‡u chá»‰ lÆ°u MongoDB |
| `synced` | ÄÃ£ lÆ°u MongoDB vÃ  giao dá»‹ch blockchain thÃ nh cÃ´ng |
| `failed` | ÄÃ£ lÆ°u MongoDB nhÆ°ng giao dá»‹ch blockchain tháº¥t báº¡i |
| `skipped` | Tráº¡ng thÃ¡i khÃ´ng cÃ³ hÃ nh Ä‘á»™ng tÆ°Æ¡ng á»©ng trÃªn smart contract |

## 3. Danh sÃ¡ch nhanh API

| # | Method | Endpoint | XÃ¡c thá»±c | Chá»©c nÄƒng |
|---:|---|---|---|---|
| 1 | `GET` | `/` | KhÃ´ng | Kiá»ƒm tra server |
| 2 | `POST` | `/api/auth/login/` | KhÃ´ng | ÄÄƒng nháº­p |
| 3 | `POST` | `/api/auth/refresh/` | KhÃ´ng | LÃ m má»›i access token |
| 4 | `GET` | `/api/auth/me/` | JWT | Láº¥y ngÆ°á»i dÃ¹ng hiá»‡n táº¡i |
| 5 | `GET` | `/api/medicines/` | KhÃ´ng | Danh sÃ¡ch thuá»‘c |
| 6 | `POST` | `/api/medicines/` | JWT + role | Táº¡o thuá»‘c |
| 7 | `GET` | `/api/medicines/{medicine_id}/` | KhÃ´ng | Chi tiáº¿t thuá»‘c |
| 8 | `PUT` | `/api/medicines/{medicine_id}/` | JWT + role | Cáº­p nháº­t thuá»‘c |
| 9 | `DELETE` | `/api/medicines/{medicine_id}/` | JWT + role | XÃ³a thuá»‘c |
| 10 | `GET` | `/api/search/` | KhÃ´ng | TÃ¬m thuá»‘c |
| 11 | `GET` | `/api/batches/{batch_number}/qr/` | KhÃ´ng | Tra cá»©u báº±ng QR |
| 12 | `GET` | `/api/batches/{batch_number}/history/` | KhÃ´ng | Lá»‹ch sá»­ theo lÃ´ |
| 13 | `GET` | `/api/records/` | KhÃ´ng | Danh sÃ¡ch báº£n ghi |
| 14 | `POST` | `/api/records/` | JWT + role | Táº¡o báº£n ghi hÃ nh trÃ¬nh |
| 15 | `GET` | `/api/records/{medicine_id}/` | KhÃ´ng | Báº£n ghi theo thuá»‘c |
| 16 | `GET` | `/api/blockchain/status/` | KhÃ´ng | Tráº¡ng thÃ¡i blockchain |
| 17 | `GET` | `/api/blockchain/sync-audit/` | KhÃ´ng | Kiá»ƒm toÃ¡n Ä‘á»“ng bá»™ |
| 18 | `GET` | `/api/blockchain/lots/{lot_id}/` | KhÃ´ng | Chi tiáº¿t lÃ´ on-chain |
| 19 | `GET` | `/api/blockchain/lots/{lot_id}/history/` | KhÃ´ng | Sá»± kiá»‡n Ä‘Ã£ Ä‘á»“ng bá»™ theo lÃ´ on-chain |
| 20 | `GET` | `/api/blockchain/events/` | KhÃ´ng | Danh sÃ¡ch sá»± kiá»‡n blockchain Ä‘Ã£ Ä‘á»“ng bá»™ |
| 21 | `POST` | `/api/blockchain/roles/add/` | JWT admin | ThÃªm vÃ­ vÃ o role |
| 22 | `POST` | `/api/blockchain/roles/revoke/` | JWT admin | Thu há»“i role |
| 23 | `POST` | `/api/blockchain/roles/activate/` | JWT admin | KÃ­ch hoáº¡t láº¡i role |

## 4. Health Check

### 4.1 Kiá»ƒm tra server

```http
GET /
```

Response `200 OK` lÃ  chuá»—i vÄƒn báº£n, khÃ´ng pháº£i JSON:

```text
TraceMed medicine app is working
```

## 5. Authentication API

### 5.1 ÄÄƒng nháº­p
### 5.1 Login bang vi MetaMask

Buoc 1: lay message de ky.

```http
POST /api/auth/wallet/nonce/
Content-Type: application/json
```

Body:

```json
{
  "wallet": "0x3213D3276C2d48b53766866A65aB4073F0219E4f"
}
```

Buoc 2: frontend dung MetaMask ky `data.message`, sau do gui chu ky ve endpoint login chinh.

```http
POST /api/auth/login/
Content-Type: application/json
```

Body:

```json
{
  "wallet": "0x3213D3276C2d48b53766866A65aB4073F0219E4f",
  "signature": "0x..."
}
```

| Truong | Kieu | Bat buoc | Mo ta |
|---|---|:---:|---|
| `wallet` | string | Co | Dia chi vi EVM |
| `signature` | string | Co | Chu ky MetaMask cua login message |

Response `200 OK`:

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
      "id": 1,
      "username": "wallet_0x3213d3276c2d48b53766866a65ab4073f0219e4f",
      "roles": ["manufacturer"],
      "wallet_address": "0x3213D3276C2d48b53766866A65aB4073F0219E4f",
      "auth_method": "wallet",
      "is_staff": false,
      "is_superuser": false
    }
  }
}
```

Vi chua duoc cau hinh role hoac chu ky sai tra ve `400 Bad Request`.
### 5.2 LÃ m má»›i access token

```http
POST /api/auth/refresh/
Content-Type: application/json
```

Body:

```json
{
  "refresh": "<jwt-refresh-token>"
}
```

Response `200 OK`:

```json
{
  "status": "success",
  "message": "Token refreshed",
  "data": {
    "access": "<new-jwt-access-token>"
  }
}
```

Refresh token sai/háº¿t háº¡n tráº£ vá» `401 Unauthorized`.

### 5.3 Láº¥y ngÆ°á»i dÃ¹ng hiá»‡n táº¡i

```http
GET /api/auth/me/
Authorization: Bearer <access_token>
```

Response `200 OK`:

```json
{
  "status": "success",
  "data": {
    "id": 1,
    "username": "manufacturer",
    "email": "manufacturer@tracemed.local",
    "roles": ["manufacturer"],
    "is_staff": false,
    "is_superuser": false
  }
}
```

## 6. Medicine API

### 6.1 Danh sÃ¡ch thuá»‘c

```http
GET /api/medicines/
GET /api/medicines/?limit=20&cursor=<next_cursor>
```

Query params:

| Tham sá»‘ | Báº¯t buá»™c | Máº·c Ä‘á»‹nh | MÃ´ táº£ |
|---|:---:|---:|---|
| `limit` | KhÃ´ng | `50` | Sá»‘ pháº§n tá»­ má»—i trang, tá»‘i Ä‘a `100` |
| `cursor` | KhÃ´ng | â€” | Cursor nháº­n tá»« `pagination.next_cursor` |

Response `200 OK`:

```json
{
  "status": "success",
  "count": 1,
  "pagination": {
    "limit": 20,
    "has_more": false,
    "next_cursor": null
  },
  "data": [
    {
      "_id": "6a27d84bdb9d502b56be3b4e",
      "medicine_code": "MED001",
      "name": "Paracetamol 500mg",
      "generic_name": "Paracetamol",
      "category": "Pain reliever",
      "manufacturer": "DHG Pharma",
      "batch_number": "BATCH001",
      "expiration_date": "2028-01-15",
      "location": "Pharmacy Warehouse A",
      "quality_status": "Passed",
      "status": "Delivered",
      "temperature": 24.0,
      "humidity": 56.0,
      "blockchain_lot_id": null,
      "blockchain_sync_status": "disabled"
    }
  ]
}
```

### 6.2 Táº¡o thuá»‘c/lÃ´ thuá»‘c

YÃªu cáº§u má»™t trong cÃ¡c role: `admin`, `regulator`, `manufacturer`.

```http
POST /api/medicines/
Authorization: Bearer <access_token>
Content-Type: application/json
```

Body tá»‘i thiá»ƒu:

```json
{
  "name": "Ibuprofen 400mg",
  "manufacturer": "TraceMed Pharma",
  "batch_number": "BATCH-DEMO-001",
  "expiration_date": "2028-01-31"
}
```

Body Ä‘áº§y Ä‘á»§ máº«u:

```json
{
  "medicine_code": "MED-DEMO-001",
  "name": "Ibuprofen 400mg",
  "generic_name": "Ibuprofen",
  "dosage_form": "Tablet",
  "strength": "400mg",
  "category": "Anti-inflammatory",
  "manufacturer": "TraceMed Pharma",
  "batch_number": "BATCH-DEMO-001",
  "manufacture_date": "2026-06-20",
  "expiration_date": "2028-01-31",
  "description": "Demo medicine",
  "location": "Factory C",
  "storage_condition": "Store below 30C",
  "quality_status": "Passed",
  "status": "Created",
  "temperature": 24.0,
  "humidity": 60.0
}
```

CÃ¡c trÆ°á»ng Ä‘áº§u vÃ o:

| TrÆ°á»ng | Kiá»ƒu | Báº¯t buá»™c | Ghi chÃº |
|---|---|:---:|---|
| `name` | string | CÃ³ | Tá»‘i Ä‘a 255 kÃ½ tá»± |
| `manufacturer` | string | CÃ³ | Tá»‘i Ä‘a 255 kÃ½ tá»± |
| `batch_number` | string | CÃ³ | Tá»‘i Ä‘a 100 kÃ½ tá»±, duy nháº¥t |
| `expiration_date` | date | CÃ³ | Äá»‹nh dáº¡ng `YYYY-MM-DD` |
| `medicine_code` | string | KhÃ´ng | Duy nháº¥t khi cÃ³ giÃ¡ trá»‹ |
| `manufacture_date` | date | KhÃ´ng | Äá»‹nh dáº¡ng `YYYY-MM-DD` |
| `status` | enum | KhÃ´ng | Máº·c Ä‘á»‹nh `Created` |
| `temperature`, `humidity` | number/null | KhÃ´ng | Äiá»u kiá»‡n báº£o quáº£n |
| CÃ¡c trÆ°á»ng mÃ´ táº£ cÃ²n láº¡i | string | KhÃ´ng | Cho phÃ©p chuá»—i rá»—ng |

Response `201 Created`:

```json
{
  "status": "success",
  "message": "Medicine added successfully",
  "data": {
    "id": "<new-medicine-object-id>"
  }
}
```

Náº¿u blockchain báº­t nhÆ°ng giao dá»‹ch tháº¥t báº¡i, báº£n ghi MongoDB váº«n Ä‘Æ°á»£c táº¡o; response váº«n lÃ  `201` vÃ  cÃ³ thÃªm `blockchain_sync_status: "failed"`, `blockchain_error`.

Lá»—i thÆ°á»ng gáº·p:

- `400`: thiáº¿u/sai trÆ°á»ng hoáº·c ngÃ y khÃ´ng há»£p lá»‡.
- `403`: khÃ´ng Ä‘Ãºng role; khi blockchain báº­t, chá»‰ `manufacturer` Ä‘Æ°á»£c táº¡o lÃ´ on-chain.
- `409`: trÃ¹ng `batch_number` hoáº·c `medicine_code`.

### 6.3 Chi tiáº¿t thuá»‘c

```http
GET /api/medicines/{medicine_id}/
```

VÃ­ dá»¥: `GET /api/medicines/6a27d84bdb9d502b56be3b4e/`

Response `200 OK`:

```json
{
  "status": "success",
  "data": {
    "_id": "6a27d84bdb9d502b56be3b4e",
    "medicine_code": "MED001",
    "name": "Paracetamol 500mg",
    "manufacturer": "DHG Pharma",
    "batch_number": "BATCH001",
    "expiration_date": "2028-01-15",
    "status": "Delivered"
  }
}
```

`medicine_id` sai Ä‘á»‹nh dáº¡ng tráº£ `400`; khÃ´ng tá»“n táº¡i tráº£ `404`.

### 6.4 Cáº­p nháº­t thuá»‘c

YÃªu cáº§u role `admin`, `regulator` hoáº·c `manufacturer`. API dÃ¹ng `PUT` nhÆ°ng cháº¥p nháº­n cáº­p nháº­t má»™t pháº§n, khÃ´ng cáº§n gá»­i láº¡i toÃ n bá»™ document.

```http
PUT /api/medicines/{medicine_id}/
Authorization: Bearer <access_token>
Content-Type: application/json
```

Body máº«u:

```json
{
  "location": "Warehouse B",
  "temperature": 23.5,
  "humidity": 58.0
}
```

Response `200 OK`:

```json
{
  "status": "success",
  "message": "Medicine updated successfully"
}
```

Náº¿u dá»¯ liá»‡u má»›i giá»‘ng dá»¯ liá»‡u cÅ©, message lÃ  `Medicine unchanged`.

### 6.5 XÃ³a thuá»‘c

YÃªu cáº§u role `admin`, `regulator` hoáº·c `manufacturer`.

```http
DELETE /api/medicines/{medicine_id}/
Authorization: Bearer <access_token>
```

Response `200 OK`:

```json
{
  "status": "success",
  "message": "Medicine deleted successfully"
}
```

API chá»‰ xÃ³a document thuá»‘c; code hiá»‡n táº¡i khÃ´ng tá»± xÃ³a cÃ¡c record lá»‹ch sá»­ liÃªn quan.

### 6.6 TÃ¬m kiáº¿m thuá»‘c

```http
GET /api/search/?q=MED001&limit=25
```

| Tham sá»‘ | Báº¯t buá»™c | MÃ´ táº£ |
|---|:---:|---|
| `q` | CÃ³ | Tá»« khÃ³a tÃ¬m kiáº¿m |
| `limit` | KhÃ´ng | Máº·c Ä‘á»‹nh `50`, tá»‘i Ä‘a `100` |

TÃ¬m chÃ­nh xÃ¡c theo `batch_number`, `medicine_code`; náº¿u khÃ´ng cÃ³ thÃ¬ tÃ¬m theo tiá»n tá»‘ cá»§a tÃªn, tÃªn hoáº¡t cháº¥t, nhÃ  sáº£n xuáº¥t, mÃ£ lÃ´, mÃ£ thuá»‘c vÃ  danh má»¥c. Thiáº¿u/rá»—ng `q` tráº£ `400`.

Response `200 OK`:

```json
{
  "status": "success",
  "count": 1,
  "data": [
    {
      "_id": "6a27d84bdb9d502b56be3b4e",
      "medicine_code": "MED001",
      "name": "Paracetamol 500mg",
      "manufacturer": "DHG Pharma",
      "batch_number": "BATCH001",
      "status": "Delivered"
    }
  ]
}
```

## 7. QR vÃ  lá»‹ch sá»­ lÃ´ thuá»‘c

### 7.1 Tra cá»©u QR theo mÃ£ lÃ´

```http
GET /api/batches/{batch_number}/qr/
```

VÃ­ dá»¥: `GET /api/batches/BATCH001/qr/`

Response `200 OK`:

```json
{
  "status": "success",
  "data": {
    "medicine_code": "MED001",
    "batch_number": "BATCH001",
    "name": "Paracetamol 500mg",
    "generic_name": "Paracetamol",
    "dosage_form": "Tablet",
    "strength": "500mg",
    "category": "Pain reliever",
    "manufacturer": "DHG Pharma",
    "manufacture_date": "2026-01-15",
    "expiration_date": "2028-01-15",
    "storage_condition": "Store below 30C",
    "quality_status": "Passed",
    "status": "Delivered",
    "location": "Pharmacy Warehouse A",
    "temperature": 24.0,
    "humidity": 56.0,
    "blockchain_hash": "",
    "blockchain_lot_id": null,
    "blockchain_sync_status": "disabled"
  }
}
```

KhÃ´ng tÃ¬m tháº¥y mÃ£ lÃ´ tráº£ `404 Batch not found`.

### 7.2 Lá»‹ch sá»­ theo mÃ£ lÃ´

```http
GET /api/batches/{batch_number}/history/
```

API ghÃ©p hai nguá»“n lá»‹ch sá»­ Ä‘Ã£ lÆ°u trong MongoDB:

- Báº£n ghi hÃ nh trÃ¬nh trong `medicine_records`, cÃ³ `source: "backend"`.
- Sá»± kiá»‡n smart contract trong `blockchain_hashes`, cÃ³ `source: "blockchain"`.

Káº¿t quáº£ Ä‘Æ°á»£c sáº¯p tÄƒng dáº§n theo `timestamp`; náº¿u khÃ´ng cÃ³ timestamp há»£p lá»‡ thÃ¬ dÃ¹ng `block_number`. PhiÃªn báº£n hiá»‡n táº¡i tráº£ toÃ n bá»™ lá»‹ch sá»­ cá»§a lÃ´ vÃ  **khÃ´ng phÃ¢n trang**; query `limit` hoáº·c `cursor` khÃ´ng Ä‘Æ°á»£c xá»­ lÃ½ táº¡i endpoint nÃ y.

Response `200 OK`:

```json
{
  "status": "success",
  "count": 3,
  "data": {
    "medicine": {
      "_id": "6a27d84bdb9d502b56be3b4e",
      "name": "Paracetamol 500mg",
      "batch_number": "BATCH001",
      "status": "Produced"
    },
    "history": [
      {
        "_id": "<record-id-1>",
        "medicine_id": "6a27d84bdb9d502b56be3b4e",
        "batch_number": "BATCH001",
        "location": "Factory A",
        "status": "Created",
        "timestamp": "2026-06-13T07:27:00.216000",
        "source": "backend"
      },
      {
        "_id": "<record-id-2>",
        "medicine_id": "6a27d84bdb9d502b56be3b4e",
        "batch_number": "BATCH001",
        "location": "Factory A",
        "status": "Produced",
        "timestamp": "2026-06-13T08:00:00.000000",
        "source": "backend"
      },
      {
        "event_name": "CapNhatTrangThai",
        "event_uid": "0xabc:2",
        "lot_id": 1,
        "blockchain_lot_id": 1,
        "batch_number": "BATCH001",
        "stage": 2,
        "stage_text": "Produced",
        "tx_hash": "0xabc",
        "block_number": 10974810,
        "log_index": 2,
        "timestamp": 1781312400,
        "source": "blockchain"
      }
    ],
    "backend_history_count": 2,
    "blockchain_history_count": 1
  }
}
```

Sá»± kiá»‡n blockchain chá»‰ xuáº¥t hiá»‡n trong lá»‹ch sá»­ lÃ´ sau khi Ä‘Æ°á»£c Ä‘á»“ng bá»™ vÃ o MongoDB vÃ  liÃªn káº¿t Ä‘Æ°á»£c vá»›i `batch_number`. KhÃ´ng tÃ¬m tháº¥y lÃ´ thuá»‘c tráº£ `404 Batch not found`.

## 8. Supply Chain Record API

### 8.1 Danh sÃ¡ch táº¥t cáº£ báº£n ghi

```http
GET /api/records/?limit=50&cursor=<next_cursor>
```

Response sá»­ dá»¥ng cáº¥u trÃºc phÃ¢n trang chung; `data` lÃ  máº£ng record vÃ  Ä‘Æ°á»£c sáº¯p tÄƒng dáº§n theo thá»i gian.

### 8.2 Danh sÃ¡ch báº£n ghi theo thuá»‘c

```http
GET /api/records/{medicine_id}/?limit=50&cursor=<next_cursor>
```

API lá»c theo `medicine_id`. Náº¿u khÃ´ng cÃ³ record phÃ¹ há»£p, tráº£ `200` vá»›i `data: []`, khÃ´ng tráº£ `404`.

### 8.3 Táº¡o báº£n ghi hÃ nh trÃ¬nh

YÃªu cáº§u Ä‘Äƒng nháº­p báº±ng má»™t trong 6 role há»‡ thá»‘ng.

```http
POST /api/records/
Authorization: Bearer <access_token>
Content-Type: application/json
```

Body tá»‘i thiá»ƒu:

```json
{
  "batch_number": "BATCH001",
  "location": "Pharmacy Warehouse A",
  "status": "Delivered"
}
```

Body Ä‘áº§y Ä‘á»§ máº«u:

```json
{
  "batch_number": "BATCH001",
  "location": "Pharmacy Warehouse A",
  "status": "Delivered",
  "temperature": 24.0,
  "humidity": 56.0,
  "quality_status": "Passed",
  "note": "Received by pharmacy warehouse"
}
```

| TrÆ°á»ng | Kiá»ƒu | Báº¯t buá»™c | Ghi chÃº |
|---|---|:---:|---|
| `batch_number` | string | CÃ³ | Pháº£i tá»“n táº¡i trong collection thuá»‘c |
| `location` | string | CÃ³ | Tá»‘i Ä‘a 255 kÃ½ tá»± |
| `status` | enum | CÃ³ | Má»™t trong 8 tráº¡ng thÃ¡i há»£p lá»‡ |
| `temperature`, `humidity` | number/null | KhÃ´ng | Äiá»u kiá»‡n váº­n chuyá»ƒn/báº£o quáº£n |
| `quality_status` | string | KhÃ´ng | VÃ­ dá»¥ `Passed`, `Failed` |
| `note` | string | KhÃ´ng | Ghi chÃº nghiá»‡p vá»¥ |
| `medicine_id` | string | KhÃ´ng | Backend tá»± xÃ¡c Ä‘á»‹nh láº¡i tá»« `batch_number` |
| `timestamp` | datetime | KhÃ´ng | Backend ghi Ä‘Ã¨ báº±ng thá»i Ä‘iá»ƒm hiá»‡n táº¡i |

Response `201 Created`:

```json
{
  "status": "success",
  "message": "Record added successfully",
  "data": {
    "id": "<new-record-object-id>"
  }
}
```

Sau khi táº¡o thÃ nh cÃ´ng, tráº¡ng thÃ¡i/vá»‹ trÃ­ hiá»‡n táº¡i cá»§a medicine Ä‘Æ°á»£c cáº­p nháº­t theo record. Náº¿u blockchain báº­t vÃ  giao dá»‹ch bá»‹ tá»« chá»‘i, record váº«n Ä‘Æ°á»£c lÆ°u vá»›i `blockchain_sync_status: "failed"`, nhÆ°ng medicine khÃ´ng tiáº¿n sang tráº¡ng thÃ¡i bá»‹ tá»« chá»‘i.

Quy táº¯c blockchain Ä‘Ã¡ng chÃº Ã½:

- `Recalled`: lÃ½ do pháº£i cÃ³ Ã­t nháº¥t 10 kÃ½ tá»±.
- `Cancelled`: chá»‰ há»§y lÃ´ má»›i táº¡o trÆ°á»›c khi sáº£n xuáº¥t; lÃ½ do Ã­t nháº¥t 5 kÃ½ tá»±.
- `Inspected` vá»›i `quality_status` tháº¥t báº¡i cÃ³ thá»ƒ lÃ m smart contract chuyá»ƒn lÃ´ sang `Recalled`.
- KhÃ´ng tÃ¬m tháº¥y `batch_number`: `404 Batch not found`.
- Sai role cho tráº¡ng thÃ¡i: `403 Forbidden`.

## 9. Blockchain Read API

CÃ¡c API pháº§n nÃ y chá»‰ Ä‘á»c/cháº©n Ä‘oÃ¡n, khÃ´ng gá»­i giao dá»‹ch.

### 9.1 Tráº¡ng thÃ¡i káº¿t ná»‘i blockchain

```http
GET /api/blockchain/status/
```

Response `200 OK` máº«u:

```json
{
  "status": "success",
  "data": {
    "configured": true,
    "connected": true,
    "contract_address": "0xf9592BDC391C778F2BE7Eb3F736784e505E0B534",
    "chain_id": 11155111,
    "private_key_set": false,
    "role_private_keys_set": {
      "admin": true,
      "manufacturer": true,
      "inspector": true,
      "logistics": true,
      "pharmacy": true
    },
    "roles_ready": true,
    "missing_roles": [],
    "blockchain_enabled": false
  }
}
```

`configured` cho biáº¿t Ä‘á»§ URL provider, contract address vÃ  ABI; `connected` cho biáº¿t káº¿t ná»‘i tháº­t sá»± thÃ nh cÃ´ng; `blockchain_enabled` quyáº¿t Ä‘á»‹nh backend cÃ³ gá»­i giao dá»‹ch khi ghi dá»¯ liá»‡u hay khÃ´ng.

### 9.2 Kiá»ƒm toÃ¡n Ä‘á»“ng bá»™ MongoDB vÃ  blockchain

```http
GET /api/blockchain/sync-audit/
GET /api/blockchain/sync-audit/?check_chain=false&only_problems=true
```

| Tham sá»‘ | Máº·c Ä‘á»‹nh | MÃ´ táº£ |
|---|---|---|
| `check_chain` | `true` | Äá»c blockchain Ä‘á»ƒ so sÃ¡nh tráº¡ng thÃ¡i |
| `only_problems` | `false` | Chá»‰ tráº£ cÃ¡c báº£n ghi cÃ³ váº¥n Ä‘á» |

Response chá»©a `summary` tá»•ng há»£p cÃ¡c tráº¡ng thÃ¡i `disabled`, `synced`, `failed`, `skipped`, `status_mismatch`... vÃ  máº£ng `items` chi tiáº¿t.

### 9.3 Chi tiáº¿t lÃ´ trÃªn blockchain

```http
GET /api/blockchain/lots/{blockchain_lot_id}/
```

Response `200 OK`:

```json
{
  "status": "success",
  "data": {
    "lot_id": 1,
    "name": "BATCH001",
    "manufacturer_id": 1,
    "inspector_id": 1,
    "logistics_id": 1,
    "pharmacy_id": 1,
    "stage": 4,
    "stage_text": "Delivered"
  }
}
```

Lá»—i cáº¥u hÃ¬nh/káº¿t ná»‘i/Ä‘á»c contract tráº£ `502 Cannot read blockchain lot`.

### 9.4 Lá»‹ch sá»­ sá»± kiá»‡n lÃ´ trÃªn blockchain

```http
GET /api/blockchain/lots/{blockchain_lot_id}/history/
```

Endpoint nÃ y Ä‘á»c cÃ¡c sá»± kiá»‡n **Ä‘Ã£ Ä‘Æ°á»£c Ä‘á»“ng bá»™ vÃ o MongoDB**, khÃ´ng gá»i blockchain trá»±c tiáº¿p. Káº¿t quáº£ khá»›p khi document cÃ³ `lot_id` hoáº·c `blockchain_lot_id` báº±ng ID trÃªn URL vÃ  Ä‘Æ°á»£c sáº¯p tÄƒng dáº§n theo `block_number`, `log_index`.

Response `200 OK`:

```json
{
  "status": "success",
  "count": 1,
  "data": [
    {
      "_id": "<mongodb-event-id>",
      "event_uid": "0xabc:2",
      "event_name": "CapNhatTrangThai",
      "lot_id": 1,
      "blockchain_lot_id": 1,
      "stage": 2,
      "stage_text": "Produced",
      "updated_by": "0x1234...",
      "timestamp": 1781312400,
      "tx_hash": "0xabc",
      "block_number": 10974810,
      "log_index": 2
    }
  ]
}
```

Náº¿u chÆ°a Ä‘á»“ng bá»™ hoáº·c khÃ´ng cÃ³ sá»± kiá»‡n cá»§a lÃ´, API tráº£ `200 OK`, `count: 0`, `data: []`.

### 9.5 Danh sÃ¡ch sá»± kiá»‡n blockchain Ä‘Ã£ Ä‘á»“ng bá»™

```http
GET /api/blockchain/events/
GET /api/blockchain/events/?event_name=RoleRevoked
GET /api/blockchain/events/?lot_id=1
GET /api/blockchain/events/?wallet=0x1234...&limit=100
```

Endpoint Ä‘á»c collection `blockchain_hashes`, khÃ´ng truy váº¥n trá»±c tiáº¿p smart contract.

| Tham sá»‘ | Báº¯t buá»™c | Máº·c Ä‘á»‹nh | MÃ´ táº£ |
|---|:---:|---:|---|
| `event_name` | KhÃ´ng | â€” | Lá»c chÃ­nh xÃ¡c theo tÃªn sá»± kiá»‡n |
| `wallet` | KhÃ´ng | â€” | Lá»c chÃ­nh xÃ¡c theo Ä‘á»‹a chá»‰ vÃ­ Ä‘Ã£ lÆ°u |
| `lot_id` | KhÃ´ng | â€” | Lá»c theo `lot_id` hoáº·c `blockchain_lot_id`; pháº£i lÃ  sá»‘ nguyÃªn |
| `limit` | KhÃ´ng | `500` | Sá»‘ sá»± kiá»‡n tráº£ vá», tá»‘i Ä‘a `1000` |

Náº¿u khÃ´ng truyá»n `limit`, endpoint láº¥y tá»‘i Ä‘a `500` sá»± kiá»‡n. Náº¿u `limit` khÃ´ng há»£p lá»‡ hoáº·c nhá» hÆ¡n `1`, backend dÃ¹ng fallback `100`; náº¿u lá»›n hÆ¡n `1000`, backend tá»± cáº¯t xuá»‘ng `1000`.

CÃ¡c sá»± kiá»‡n Ä‘Æ°á»£c há»— trá»£:

- `CapNhatTrangThai`
- `NhaSanXuatAdded`
- `DonViKiemDinhAdded`
- `DonViVanChuyenAdded`
- `NhaThuocAdded`
- `RoleRevoked`
- `RoleActivated`

Káº¿t quáº£ Ä‘Æ°á»£c sáº¯p tÄƒng dáº§n theo `block_number`, sau Ä‘Ã³ `log_index`.

Response cho sá»± kiá»‡n cáº­p nháº­t tráº¡ng thÃ¡i:

```json
{
  "status": "success",
  "count": 1,
  "data": [
    {
      "event_name": "CapNhatTrangThai",
      "event_uid": "0xabc:2",
      "lot_id": 1,
      "blockchain_lot_id": 1,
      "medicine_id": "<medicine-object-id>",
      "batch_number": "BATCH001",
      "medicine_code": "MED001",
      "stage": 2,
      "stage_text": "Produced",
      "updated_by": "0x1234...",
      "chain_timestamp": 1781312400,
      "timestamp": 1781312400,
      "note": "Manufacturing completed",
      "tx_hash": "0xabc",
      "block_number": 10974810,
      "log_index": 2
    }
  ]
}
```

CÃ¡c sá»± kiá»‡n quáº£n lÃ½ role cÃ³ thÃªm cÃ¡c trÆ°á»ng phÃ¹ há»£p nhÆ° `event_args`, `wallet`, `role_id`, `reason`. Náº¿u `lot_id` khÃ´ng pháº£i sá»‘ nguyÃªn, API tráº£ `400`:

```json
{
  "status": "error",
  "message": "lot_id must be an integer"
}
```

## 10. Blockchain Role Management API

YÃªu cáº§u:

- JWT cá»§a ngÆ°á»i dÃ¹ng cÃ³ role `admin`.
- `ADMIN_PRIVATE_KEY` thuá»™c owner cá»§a smart contract.
- `role` chá»‰ nháº­n: `manufacturer`, `inspector`, `logistics`, `pharmacy`.

### 10.1 ThÃªm vÃ­ vÃ o role

```http
POST /api/blockchain/roles/add/
Authorization: Bearer <admin_access_token>
Content-Type: application/json
```

Body:

```json
{
  "role": "manufacturer",
  "wallet": "0x0000000000000000000000000000000000000001"
}
```

Response `200 OK` chá»©a `tx_hash`, `block_number`, `status`, `role`, `wallet` vÃ  message `Blockchain role added`.

### 10.2 Thu há»“i role

```http
POST /api/blockchain/roles/revoke/
Authorization: Bearer <admin_access_token>
Content-Type: application/json
```

Body:

```json
{
  "role": "inspector",
  "id": 2,
  "reason": "Role revoked by admin"
}
```

`id` lÃ  ID role trÃªn smart contract, khÃ´ng pháº£i Django user ID. `reason` náº¿u cÃ³ pháº£i dÃ i Ã­t nháº¥t 5 kÃ½ tá»±; náº¿u rá»—ng backend dÃ¹ng lÃ½ do máº·c Ä‘á»‹nh.

### 10.3 KÃ­ch hoáº¡t láº¡i role

```http
POST /api/blockchain/roles/activate/
Authorization: Bearer <admin_access_token>
Content-Type: application/json
```

Body:

```json
{
  "role": "logistics",
  "id": 3
}
```

Response `200 OK` chá»©a `tx_hash`, `block_number`, `status`, `role`, `role_id` vÃ  message `Blockchain role activated`.

## 11. Dá»¯ liá»‡u demo Ä‘á»ƒ kiá»ƒm thá»­

Tao role groups cho wallet auth:

```powershell
python manage.py seed_auth_roles
```

Account la vi EVM duoc cau hinh bang bien moi truong:

```text
ADMIN_WALLET_ADDRESS
MANUFACTURER_WALLET_ADDRESS
INSPECTOR_WALLET_ADDRESS
LOGISTICS_WALLET_ADDRESS
PHARMACY_WALLET_ADDRESS
```

Neu backend co `*_PRIVATE_KEY` de ghi blockchain, backend co the suy ra dia chi vi role tu private key.
Táº¡o index vÃ  dá»¯ liá»‡u thuá»‘c máº«u:

```powershell
python manage.py ensure_mongo_indexes
python manage.py seed_medicines
python manage.py backfill_medicine_search_fields
```

CÃ¡c mÃ£ lÃ´ cÃ³ lá»‹ch sá»­ máº«u: `BATCH001`, `BATCH002`, `BATCH003`.

## 12. Äá»“ng bá»™ sá»± kiá»‡n blockchain

CÃ¡c API `/api/blockchain/events/`, `/api/blockchain/lots/{lot_id}/history/` vÃ  pháº§n sá»± kiá»‡n blockchain trong `/api/batches/{batch_number}/history/` chá»‰ Ä‘á»c dá»¯ liá»‡u Ä‘Ã£ Ä‘Æ°á»£c lÆ°u táº¡i MongoDB. VÃ¬ váº­y, Backend pháº£i cháº¡y tiáº¿n trÃ¬nh Ä‘á»“ng bá»™ sá»± kiá»‡n Ä‘á»ƒ cÃ³ dá»¯ liá»‡u má»›i.

### 12.1 Cáº¥u hÃ¬nh

CÃ¡c biáº¿n mÃ´i trÆ°á»ng liÃªn quan:

| Biáº¿n | Máº·c Ä‘á»‹nh hiá»‡n táº¡i | MÃ´ táº£ |
|---|---:|---|
| `BLOCKCHAIN_DEPLOYMENT_BLOCK` | `10974796` | Block triá»ƒn khai contract, dÃ¹ng lÃ m Ä‘iá»ƒm báº¯t Ä‘áº§u khi chÆ°a cÃ³ checkpoint |
| `BLOCKCHAIN_EVENT_CHUNK_SIZE` | `10` | Sá»‘ block Ä‘Æ°á»£c quÃ©t trong má»—i chunk; tá»‘i thiá»ƒu `1` |
| `BLOCKCHAIN_EVENT_CONFIRMATIONS` | `2` | Sá»‘ block má»›i nháº¥t táº¡m thá»i chÆ°a quÃ©t Ä‘á»ƒ giáº£m rá»§i ro chain reorganization |

Checkpoint Ä‘Æ°á»£c lÆ°u trong collection `blockchain_sync_state` vá»›i `sync_key = "all_contract_events"`. Má»—i sá»± kiá»‡n Ä‘Æ°á»£c lÆ°u vÃ o `blockchain_hashes` báº±ng khÃ³a duy nháº¥t `event_uid = tx_hash:log_index`, nÃªn cháº¡y láº¡i cÃ¹ng má»™t khoáº£ng block khÃ´ng táº¡o báº£n ghi trÃ¹ng.

Khi Ä‘á»“ng bá»™, backend cá»‘ gáº¯ng liÃªn káº¿t event vá»›i thuá»‘c theo `blockchain_lot_id`/`lot_id`. Náº¿u thuá»‘c chÆ°a cÃ³ `blockchain_lot_id`, service sáº½ Ä‘á»c tÃªn lÃ´ trÃªn smart contract, so khá»›p vá»›i `batch_number` trong MongoDB, rá»“i tá»± cáº­p nháº­t láº¡i `medicine.blockchain_lot_id` náº¿u tÃ¬m Ä‘Æ°á»£c batch tÆ°Æ¡ng á»©ng.

TrÆ°á»›c láº§n cháº¡y Ä‘áº§u tiÃªn, táº¡o index MongoDB:

```powershell
python manage.py ensure_mongo_indexes
```

### 12.2 Äá»“ng bá»™ má»™t láº§n

```powershell
python manage.py sync_blockchain_events --max-chunks 100
```

CÃ¡c tÃ¹y chá»n:

| TÃ¹y chá»n | Máº·c Ä‘á»‹nh | MÃ´ táº£ |
|---|---|---|
| `--from-block <number>` | Checkpoint hoáº·c deployment block | Block báº¯t Ä‘áº§u |
| `--to-block <number\|latest>` | `latest` | Block káº¿t thÃºc; vá»›i `latest`, Backend trá»« sá»‘ confirmations |
| `--max-chunks <number>` | KhÃ´ng giá»›i háº¡n | Sá»‘ chunk tá»‘i Ä‘a Ä‘Æ°á»£c quÃ©t trong má»™t láº§n cháº¡y |
| `--dry-run` | Táº¯t | Äá»c vÃ  in káº¿t quáº£ nhÆ°ng khÃ´ng ghi MongoDB/checkpoint |

Sau khi cháº¡y, command in summary gá»“m `from_block`, `to_block`, `fetched`, `created`, `existing`, `unmatched_lots`, `chunks`, `last_scanned_block` vÃ  `dry_run`.

VÃ­ dá»¥ kiá»ƒm tra khÃ´ng ghi dá»¯ liá»‡u:

```powershell
python manage.py sync_blockchain_events --dry-run --max-chunks 10
```

### 12.3 Listener cháº¡y liÃªn tá»¥c

```powershell
python manage.py listen_blockchain_events --poll-interval 15 --max-chunks 100
```

| TÃ¹y chá»n | Máº·c Ä‘á»‹nh | MÃ´ táº£ |
|---|---:|---|
| `--poll-interval` | `15` giÃ¢y | Khoáº£ng nghá»‰ giá»¯a hai láº§n polling; tá»‘i thiá»ƒu `1` giÃ¢y |
| `--max-chunks` | `100` | Sá»‘ chunk tá»‘i Ä‘a trong má»—i láº§n polling; tá»‘i thiá»ƒu `1` |

Dá»«ng listener báº±ng `Ctrl+C`. Náº¿u listener dá»«ng, cÃ¡c API Ä‘á»c event váº«n hoáº¡t Ä‘á»™ng nhÆ°ng chá»‰ tráº£ dá»¯ liá»‡u Ä‘Ã£ Ä‘á»“ng bá»™ trÆ°á»›c Ä‘Ã³.

## 13. HÆ°á»›ng dáº«n dÃ¹ng Postman

1. Import file `postman_collection.json` vÃ o Postman.
2. Kiá»ƒm tra collection variable `base_url = http://localhost:8000`.
3. Cháº¡y request **Login**; test script tá»± lÆ°u `access_token` vÃ  `refresh_token`.
4. Cháº¡y cÃ¡c request Ä‘á»c dá»¯ liá»‡u hoáº·c request ghi phÃ¹ há»£p vá»›i role vá»«a Ä‘Äƒng nháº­p.
5. Vá»›i phÃ¢n trang, láº¥y `pagination.next_cursor` cá»§a trang trÆ°á»›c Ä‘Æ°a vÃ o query `cursor` cá»§a trang sau.

LÆ°u Ã½:

- Postman Collection Ä‘Ã£ cÃ³ request Ä‘á»c toÃ n bá»™ event vÃ  lá»c status event theo lot.
- Endpoint lá»‹ch sá»­ batch hiá»‡n tráº£ toÃ n bá»™ káº¿t quáº£ vÃ  bá» qua `limit`, `cursor`.
- Ba request quáº£n lÃ½ blockchain role yÃªu cáº§u Ä‘Äƒng nháº­p báº±ng tÃ i khoáº£n `admin` trÆ°á»›c khi cháº¡y.

## 14. Checklist kiá»ƒm thá»­ nhanh

- Login Ä‘Ãºng/sai máº­t kháº©u vÃ  refresh token Ä‘Ãºng/sai.
- Gá»i `/api/auth/me/` khi cÃ³, thiáº¿u vÃ  háº¿t háº¡n token.
- Táº¡o medicine há»£p lá»‡; thá»­ trÃ¹ng `batch_number` vÃ  `medicine_code`.
- Kiá»ƒm tra phÃ¢n quyá»n create/update/delete báº±ng tá»«ng role.
- Kiá»ƒm tra `limit`, `cursor`, trang cuá»‘i vÃ  cursor khÃ´ng há»£p lá»‡.
- TÃ¬m kiáº¿m chÃ­nh xÃ¡c, tÃ¬m tiá»n tá»‘, tá»« khÃ³a rá»—ng vÃ  kÃ½ tá»± Ä‘áº·c biá»‡t.
- Tra QR/lá»‹ch sá»­ vá»›i batch tá»“n táº¡i vÃ  khÃ´ng tá»“n táº¡i.
- Táº¡o record theo Ä‘Ãºng/sai chuá»—i tráº¡ng thÃ¡i vÃ  Ä‘Ãºng/sai role.
- Khi blockchain táº¯t, xÃ¡c nháº­n `blockchain_sync_status = disabled`.
- Khi blockchain báº­t, kiá»ƒm tra tÃ¬nh huá»‘ng giao dá»‹ch thÃ nh cÃ´ng/tháº¥t báº¡i vÃ  Ä‘á»‘i chiáº¿u sync audit.
- Cháº¡y event sync hai láº§n trÃªn cÃ¹ng khoáº£ng block vÃ  xÃ¡c nháº­n khÃ´ng phÃ¡t sinh event trÃ¹ng.
- Kiá»ƒm tra `/api/blockchain/events/` vá»›i tá»«ng bá»™ lá»c `event_name`, `wallet`, `lot_id`, `limit` vÃ  `lot_id` sai kiá»ƒu.
- Äá»‘i chiáº¿u lá»‹ch sá»­ batch Ä‘Ã£ gá»™p, hai trÆ°á»ng Ä‘áº¿m nguá»“n vÃ  giÃ¡ trá»‹ `source` cá»§a tá»«ng item.
