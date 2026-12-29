# Testing Guide - Steganography Platform

## Option 1: Docker Testing (Recommended)

### Prerequisites
- Docker Desktop installed and running
- Docker Compose installed (v2.0+)

### Quick Start

**1. Navigate to the project:**
```bash
cd C:\Users\S_Malve\Projects\Pers\Image-Steganography
```

**2. Start all services:**
```bash
docker compose up -d
```

**3. Wait for services to be ready (30-60 seconds):**
```bash
docker compose logs -f
```

Look for messages like:
```
backend    | INFO:     Uvicorn running on http://0.0.0.0:8000
frontend   | nginx: configuration file test is successful
```

**4. Access the application:**

| Service | URL | Purpose |
|---------|-----|---------|
| **Web UI** | http://localhost:3000 | Frontend application |
| **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| **Backend** | http://localhost:8000 | REST API |
| **Database** | localhost:5432 | PostgreSQL |
| **Cache** | localhost:6379 | Redis |

**5. Stop services:**
```bash
docker compose down
```

**6. View logs:**
```bash
docker compose logs backend    # Backend logs
docker compose logs frontend   # Frontend logs
docker compose logs postgres   # Database logs
```

---

## Option 2: Local Development (Without Docker)

### Backend Setup

**1. Create Python virtual environment:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Mac/Linux
```

**2. Install dependencies:**
```bash
pip install -r requirements.txt
```

**3. Create `.env` file (optional for local dev):**
```bash
copy .env.example .env
```

**4. Install PostgreSQL & Redis (or use defaults):**

For Windows:
```bash
# Install from https://www.postgresql.org/download/windows/
# Install from https://github.com/microsoftarchive/redis/releases
```

**5. Start the backend:**
```bash
uvicorn app.main:app --reload --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started server process
```

### Frontend Setup

**1. Install Node.js** (if not installed)

**2. Install dependencies:**
```bash
cd frontend
npm install
```

**3. Start dev server:**
```bash
npm run dev
```

Expected output:
```
  VITE v5.0.8  ready in 123 ms

  ➜  Local:   http://localhost:5173/
  ➜  Press h to show help
```

---

## Testing the API

### Using REST Client (VS Code Extension)

Install **REST Client** extension, then create `test.http`:

```http
### Register User
POST http://localhost:8000/auth/register
Content-Type: application/json

{
  "email": "test@example.com",
  "username": "testuser",
  "password": "password123"
}

### Login
POST http://localhost:8000/auth/login
Content-Type: application/json

{
  "email": "test@example.com",
  "password": "password123"
}

### Get Health Status
GET http://localhost:8000/health
```

### Using cURL

**1. Register:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'
```

**Expected Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**2. Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

**3. Health Check:**
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

### Using Swagger UI

1. Start the backend
2. Open http://localhost:8000/docs
3. Click on any endpoint
4. Click "Try it out"
5. Enter parameters and click "Execute"

---

## Testing the Web UI

### Manual Testing

**1. Open http://localhost:3000**

**2. Register a new account:**
   - Email: `test@example.com`
   - Username: `testuser`
   - Password: `password123`

**3. Login:**
   - You should be redirected to Dashboard

**4. Test Encode:**
   - Click "Hide Data"
   - Upload an image (PNG or JPG)
   - Upload a text file or type secret message
   - Click "Encode"
   - Wait for success message

**5. Test Decode:**
   - Click "Extract Data"
   - Upload the encoded image from step 4
   - Click "Extract Data"
   - Wait for success message

---

## Expected Behavior

### On First Run:

✅ Database tables auto-created  
✅ User can register without errors  
✅ User can login successfully  
✅ Token is returned and stored in localStorage  
✅ Dashboard loads with feature cards  

### Image Encoding:

✅ File upload works  
✅ Both carrier and secret files accepted  
✅ Success message appears  
✅ Processing time < 5 seconds for typical images  

### Image Decoding:

✅ Stego image upload works  
✅ Data extraction successful  
✅ Extracted data matches original  

### Error Handling:

❌ Image too small → "Image is too small to hide the data"  
❌ Missing files → "Please select both carrier and secret files"  
❌ Invalid image → "Invalid image format"  
❌ Wrong password → "Decryption failed"  

---

## Troubleshooting

### Docker Issues

**Container won't start:**
```bash
docker compose logs backend
# Check error messages and check DATABASE_URL in docker-compose.yml
```

**Port already in use:**
```bash
# Change ports in docker-compose.yml:
# 8000:8000 → 8001:8000
# 3000:80 → 3001:80
# 5432:5432 → 5433:5432
```

**Database connection fails:**
```bash
# Wait longer for PostgreSQL to start
docker compose down
docker compose up -d
sleep 30
```

### Local Development Issues

**Python module not found:**
```bash
pip install -r requirements.txt --upgrade
```

**Port already in use:**
```bash
# Change port:
uvicorn app.main:app --reload --port 8001
```

**Database connection failed:**
```bash
# Update DATABASE_URL in .env to match your local setup
DATABASE_URL=sqlite:///./test.db  # For SQLite (no installation needed)
```

---

## Performance Benchmarks

| Operation | Time | File Size |
|-----------|------|-----------|
| Register | < 100ms | N/A |
| Login | < 100ms | N/A |
| Encode LSB (1MB image) | < 2s | 1MB |
| Decode LSB (1MB image) | < 1s | 1MB |
| Health Check | < 10ms | N/A |

---

## Next Steps After Testing

1. ✅ Verify all API endpoints work
2. ✅ Verify frontend UI is responsive
3. ✅ Verify authentication flow
4. 🔄 Add unit tests (Phase 3)
5. 🔄 Implement video steganography (Phase 2)
6. 🔄 Deploy to production

---

## Support

If you encounter issues:
1. Check `docker compose logs`
2. Verify ports are available
3. Ensure .env variables are correct
4. Check GitHub Issues

Good luck testing! 🚀
