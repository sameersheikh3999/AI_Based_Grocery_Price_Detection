# API Documentation

## Overview

The Grocery Price Detection AI API provides endpoints for image processing, item detection, price extraction, and user management.

## Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://api.groceryai.com`

## Authentication

The API uses JWT (JSON Web Tokens) for authentication. Include the token in the Authorization header:

```
Authorization: Bearer <your_jwt_token>
```

## Endpoints

### Authentication

#### POST /api/auth/register
Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "password123"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### POST /api/auth/login
Authenticate user and get access token.

**Request Body (Form Data):**
```
username: username
password: password123
```

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

#### GET /api/auth/me
Get current user information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

### Image Detection

#### POST /api/detect
Detect grocery items and prices from an image.

**Request Body (Form Data):**
```
file: <image_file>
confidence_threshold: 0.5 (optional)
```

**Response:**
```json
{
  "success": true,
  "results": {
    "items": [
      {
        "name": "apple",
        "category": "fruits",
        "confidence": 0.95,
        "bbox": [100, 150, 200, 250],
        "color_features": {
          "color": "red",
          "area": 15000
        }
      }
    ],
    "prices": [
      {
        "text": "$2.99",
        "value": 2.99,
        "bbox": [300, 400, 350, 420],
        "confidence": 0.88,
        "region_text": "Fresh Apples $2.99/lb"
      }
    ],
    "total_price": 2.99,
    "confidence_score": 0.92,
    "processing_time": 1.5
  },
  "image_name": "grocery_photo.jpg",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

#### POST /api/analyze-batch
Analyze multiple images in batch.

**Request Body (Form Data):**
```
files: [<image_file1>, <image_file2>, ...]
confidence_threshold: 0.5 (optional)
```

**Response:**
```json
{
  "success": true,
  "batch_results": [
    {
      "filename": "image1.jpg",
      "results": {
        "items": [...],
        "prices": [...],
        "total_price": 15.99,
        "confidence_score": 0.89
      }
    }
  ],
  "total_images": 3,
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Scans Management

#### POST /api/scans/
Create a new scan from uploaded image.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body (Form Data):**
```
file: <image_file>
store_name: "Walmart" (optional)
location: "New York" (optional)
confidence_threshold: 0.5 (optional)
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "image_path": "uploads/scan_1_20240101_120000_image.jpg",
  "scan_date": "2024-01-01T12:00:00Z",
  "total_items": 5,
  "total_price": 25.99,
  "confidence_score": 0.92,
  "store_name": "Walmart",
  "location": "New York"
}
```

#### GET /api/scans/
Get user's scan history.

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `skip`: Number of records to skip (default: 0)
- `limit`: Number of records to return (default: 20)

**Response:**
```json
[
  {
    "id": 1,
    "user_id": 1,
    "image_path": "uploads/scan_1_20240101_120000_image.jpg",
    "scan_date": "2024-01-01T12:00:00Z",
    "total_items": 5,
    "total_price": 25.99,
    "confidence_score": 0.92,
    "store_name": "Walmart",
    "location": "New York"
  }
]
```

#### GET /api/scans/{scan_id}
Get detailed information about a specific scan.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "image_path": "uploads/scan_1_20240101_120000_image.jpg",
  "scan_date": "2024-01-01T12:00:00Z",
  "total_items": 5,
  "total_price": 25.99,
  "confidence_score": 0.92,
  "store_name": "Walmart",
  "location": "New York"
}
```

#### GET /api/scans/{scan_id}/items
Get detected items for a specific scan.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": 1,
    "scan_id": 1,
    "item_name": "apple",
    "detected_price": 2.99,
    "confidence_score": 0.95,
    "bounding_box": "[100, 150, 200, 250]",
    "ocr_text": "Fresh Apples $2.99/lb",
    "category": "fruits",
    "brand": "Organic Valley"
  }
]
```

#### DELETE /api/scans/{scan_id}
Delete a scan and its associated data.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "message": "Scan deleted successfully"
}
```

#### GET /api/scans/stats/summary
Get scan statistics for the user.

**Headers:**
```
Authorization: Bearer <token>
```

**Query Parameters:**
- `days`: Number of days to include (default: 30)

**Response:**
```json
{
  "total_scans": 25,
  "total_items": 150,
  "total_spent": 450.75,
  "average_confidence": 0.89,
  "most_common_categories": [
    {
      "category": "fruits",
      "count": 45
    }
  ],
  "scan_frequency": 0.83,
  "date_range": {
    "start": "2023-12-01T00:00:00Z",
    "end": "2024-01-01T00:00:00Z"
  }
}
```

### Grocery Items Management

#### GET /api/items/
Get list of grocery items.

**Query Parameters:**
- `skip`: Number of records to skip (default: 0)
- `limit`: Number of records to return (default: 100)
- `category`: Filter by category
- `search`: Search by name, brand, or description

**Response:**
```json
[
  {
    "id": 1,
    "name": "Apple",
    "category": "fruits",
    "brand": "Organic Valley",
    "description": "Fresh organic apples",
    "average_price": 2.99,
    "unit": "lb",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

#### POST /api/items/
Create a new grocery item.

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
  "name": "Apple",
  "category": "fruits",
  "brand": "Organic Valley",
  "description": "Fresh organic apples",
  "average_price": 2.99,
  "unit": "lb"
}
```

#### GET /api/items/categories
Get all available grocery categories.

**Response:**
```json
[
  "fruits",
  "vegetables",
  "dairy",
  "meat",
  "bakery",
  "beverages",
  "snacks",
  "canned_goods",
  "frozen_foods",
  "pantry",
  "household",
  "personal_care"
]
```

#### GET /api/items/search/suggestions
Get search suggestions for grocery items.

**Query Parameters:**
- `query`: Search query (required)
- `limit`: Number of suggestions (default: 10)

**Response:**
```json
[
  {
    "name": "Apple",
    "brand": "Organic Valley",
    "category": "fruits"
  }
]
```

### Model Status

#### GET /api/models/status
Get status of AI models.

**Response:**
```json
{
  "success": true,
  "models": {
    "models_loaded": true,
    "tensorflow_available": true,
    "pytorch_available": true,
    "tesseract_available": true,
    "categories_supported": 12,
    "price_patterns": 5
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Health Check

#### GET /health
Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Error Responses

### Standard Error Format
```json
{
  "detail": "Error message description"
}
```

### Common HTTP Status Codes

- **200**: Success
- **201**: Created
- **400**: Bad Request
- **401**: Unauthorized
- **403**: Forbidden
- **404**: Not Found
- **422**: Validation Error
- **500**: Internal Server Error

### Example Error Response
```json
{
  "detail": "File must be an image"
}
```

## Rate Limiting

- **Free Tier**: 100 requests per hour
- **Pro Tier**: 1000 requests per hour
- **Enterprise**: Custom limits

Rate limit headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

## File Upload Limits

- **Maximum file size**: 10MB
- **Supported formats**: JPEG, PNG, WebP
- **Minimum resolution**: 640x640 pixels
- **Maximum resolution**: 4096x4096 pixels

## SDKs and Libraries

### Python
```bash
pip install grocery-ai-sdk
```

```python
from grocery_ai import GroceryAI

client = GroceryAI(api_key="your_api_key")
result = client.detect_items("image.jpg")
```

### JavaScript/Node.js
```bash
npm install grocery-ai-sdk
```

```javascript
const GroceryAI = require('grocery-ai-sdk');

const client = new GroceryAI('your_api_key');
const result = await client.detectItems('image.jpg');
```

### React Hook
```javascript
import { useGroceryAI } from 'grocery-ai-react';

const { detectItems, loading, error } = useGroceryAI('your_api_key');
```

## Webhooks

Configure webhooks to receive real-time notifications:

### Webhook Events
- `scan.completed`: When a scan is completed
- `model.updated`: When AI models are updated
- `user.registered`: When a new user registers

### Webhook Payload
```json
{
  "event": "scan.completed",
  "data": {
    "scan_id": 123,
    "user_id": 456,
    "total_items": 5,
    "total_price": 25.99
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## Support

For API support and questions:
- **Email**: api-support@groceryai.com
- **Documentation**: https://docs.groceryai.com
- **Status Page**: https://status.groceryai.com 