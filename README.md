# Django E-Commerce Backend

A complete Django REST Framework backend for your e-commerce application, equivalent to your Express/MongoDB backend.

## Project Structure

```
django-backend/
├── apps/
│   ├── users/          # User authentication & profiles
│   ├── products/       # Product catalog
│   ├── orders/         # Order management
│   └── common/         # Shared utilities
├── ecommerce/          # Django project settings
├── manage.py
├── requirements.txt
└── .env
```

## Features

- **JWT Authentication** using SimpleJWT
- **CRUD Operations** for Users, Products, Orders
- **Role-based Access** (User/Admin)
- **Pagination, Filtering, Search**
- **CORS enabled** for Netlify frontend
- **SQLite** for development, **PostgreSQL** for production

## API Endpoints

### Authentication (`/api/auth/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register/` | User registration |
| POST | `/login/` | User login (returns JWT) |
| POST | `/logout/` | Logout |
| GET | `/profile/` | Get user profile |
| PUT | `/profile/` | Update profile |
| PUT | `/change-password/` | Change password |
| GET | `/addresses/` | List addresses |
| POST | `/addresses/` | Add address |
| PUT | `/addresses/<id>/` | Update address |
| DELETE | `/addresses/<id>/` | Delete address |

### Products (`/api/products/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List all products |
| POST | `/` | Create product (Admin) |
| GET | `/<id>/` | Get single product |
| PUT | `/<id>/` | Update product (Admin) |
| DELETE | `/<id>/` | Delete product (Admin) |
| GET | `/category/<category>/` | Filter by category |
| GET | `/featured/list/` | Featured products |
| GET | `/categories/all/` | All categories |
| GET | `/search/?q=query` | Search products |
| PATCH | `/<id>/stock/` | Update stock (Admin) |

### Orders (`/api/orders/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/` | Create order |
| GET | `/my-orders/` | Get my orders |
| GET | `/<id>/` | Get order details |
| PUT | `/<id>/cancel/` | Cancel order |
| GET | `/` | All orders (Admin) |
| PUT | `/<id>/status/` | Update status (Admin) |
| PUT | `/<id>/payment/` | Update payment (Admin) |
| GET | `/stats/overview/` | Order stats (Admin) |

## Setup Instructions

### 1. Install Dependencies

```bash
cd django-backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings
```

### 3. Run Migrations

```bash
python manage.py migrate
```

### 4. Seed Database

```bash
python manage.py seed_database
```

### 5. Run Server

```bash
python manage.py runserver
```

Server will start at `http://localhost:8000`

## Sample Login Credentials

| Role | Email | Password |
|------|-------|----------|
| User | `user@example.com` | `User@123456` |
| Admin | `admin@example.com` | `Admin@123456` |

## Connect React Frontend

### Update API Base URL

In your React app, change the API base URL:

```javascript
// Before (Express)
const API_BASE = 'http://localhost:5000/api';

// After (Django)
const API_BASE = 'http://localhost:8000/api';
```

### Update Login/Register Response Handling

Django returns the same response structure:

```javascript
// Response format (same as Express)
{
  "success": true,
  "message": "Login successful",
  "data": {
    "user": { ... },
    "token": "eyJhbGciOiJIUzI1NiIs..."
  }
}
```

### Add JWT Token to Requests

```javascript
// Same as before - use Bearer token
headers: {
  'Authorization': `Bearer ${token}`,
  'Content-Type': 'application/json'
}
```

## Express vs Django: Route Mapping

### Key Differences

| Express | Django |
|---------|--------|
| `router.get('/', handler)` | `path('', View.as_view())` |
| `router.post('/', handler)` | Same class-based view handles all methods |
| `req.params.id` | `self.kwargs['pk']` |
| `req.body` | `request.data` |
| `req.user` | `request.user` |
| `res.json()` | `Response(data)` |
| `next(error)` | Raise exception, caught by handler |

### Example Comparison

**Express Route:**
```javascript
router.get('/products/:id', async (req, res) => {
  const product = await Product.findById(req.params.id);
  res.json({ success: true, data: product });
});
```

**Django Equivalent:**
```python
class ProductDetailView(generics.RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()  # Gets by pk from URL
        serializer = self.get_serializer(instance)
        return success_response(data=serializer.data)
```

## Deployment

### Environment Variables for Production

```env
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
DB_NAME=ecommerce
DB_USER=postgres
DB_PASSWORD=secure-password
DB_HOST=your-db-host
DB_PORT=5432
NETLIFY_URL=https://your-app.netlify.app
```

### Collect Static Files

```bash
python manage.py collectstatic
```

### Using Gunicorn

```bash
gunicorn ecommerce.wsgi:application --bind 0.0.0.0:8000
```

## Database Switching

To switch from SQLite to PostgreSQL:

1. Update `.env`:
```env
DB_NAME=ecommerce
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
```

2. Install psycopg2:
```bash
pip install psycopg2-binary
```

3. Run migrations:
```bash
python manage.py migrate
```
