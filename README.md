# Steganography Platform 🔐

A production-grade steganography application for hiding and extracting secrets from images, videos, and audio files.

## Features

✅ **Image Steganography**
- LSB (Least Significant Bit) algorithm
- DCT (Discrete Cosine Transform) support
- DWT (Discrete Wavelet Transform) support

✅ **Video Steganography** (Phase 2)
- Hide data in video frames
- Temporal LSB encoding

✅ **Audio Steganography** (Phase 2)
- LSB encoding for WAV/MP3
- Phase coding

✅ **Security**
- AES-256 encryption
- Password-based key derivation (PBKDF2)
- Secure authentication (JWT)
- User accounts

✅ **Performance**
- FastAPI backend
- React web frontend
- Electron desktop app
- Async processing with Celery
- Redis caching

## Project Structure

```
steganography-platform/
├── backend/                # FastAPI backend
│   ├── app/
│   │   ├── main.py        # API routes
│   │   ├── models.py      # Database models
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── security.py    # Auth & encryption
│   │   ├── steganography.py # Algorithms
│   │   └── config.py      # Configuration
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/              # React web app
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── Dockerfile
├── desktop/               # Electron desktop app (Phase 4)
├── docker-compose.yml
└── README.md
```

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Using Docker (Recommended)

1. **Clone the repository**
```bash
cd /c/Users/S_Malve/Projects/Pers/Image-Steganography
```

2. **Start the application**
```bash
docker-compose up -d
```

3. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

4. **Stop the application**
```bash
docker-compose down
```

### Local Development (Without Docker)

**Backend Setup:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Update .env with your settings
uvicorn app.main:app --reload
```

**Frontend Setup:**
```bash
cd frontend
npm install
npm run dev
```

## API Documentation

### Authentication

**Register**
```bash
POST /auth/register
{
  "email": "user@example.com",
  "username": "user",
  "password": "password123"
}
```

**Login**
```bash
POST /auth/login
{
  "email": "user@example.com",
  "password": "password123"
}
```

### Steganography

**Encode (Hide Data)**
```bash
POST /api/encode
Content-Type: multipart/form-data

file: (carrier image)
secret_data: (data to hide)
algorithm: lsb
```

**Decode (Extract Data)**
```bash
POST /api/decode
Content-Type: multipart/form-data

file: (stego image)
```

**Get Capacity**
```bash
POST /api/capacity
Content-Type: multipart/form-data

file: (image)
```

## Development Roadmap

### Phase 1: Foundation (✅ Current)
- [x] FastAPI backend
- [x] JWT authentication
- [x] PostgreSQL database
- [x] LSB image steganography
- [x] React web frontend
- [x] Docker setup
- [x] API documentation

### Phase 2: Core Features (Weeks 5-8)
- [ ] Video steganography
- [ ] Audio steganography
- [ ] Batch processing
- [ ] File encryption & compression
- [ ] Job tracking with Celery

### Phase 3: Security & Polish (Weeks 9-12)
- [ ] Security audit
- [ ] Rate limiting
- [ ] Advanced error handling
- [ ] Unit tests (80%+ coverage)
- [ ] Performance optimization

### Phase 4: Desktop App (Weeks 13-16)
- [ ] Electron app
- [ ] Shared React components
- [ ] Native file dialogs
- [ ] Offline capability
- [ ] Auto-update

### Phase 5: Advanced Features (Weeks 17-20)
- [ ] DCT algorithm
- [ ] DWT algorithm
- [ ] F5 algorithm
- [ ] Steganography detection tests
- [ ] Multi-algorithm support

### Phase 6: Deployment & Polish (Weeks 21-24)
- [ ] CI/CD pipeline
- [ ] GitHub Actions
- [ ] Automated testing
- [ ] Security review
- [ ] Performance profiling

## Testing

**Run Backend Tests**
```bash
cd backend
pytest -v
```

**Run Frontend Tests**
```bash
cd frontend
npm run test
```

## Deployment

### Docker Hub
```bash
docker build -t username/steganography-backend ./backend
docker push username/steganography-backend
```

### GitHub Pages / Netlify
```bash
cd frontend
npm run build
# Deploy the dist/ folder
```

## Security Considerations

⚠️ **Development Only**
- Change `SECRET_KEY` in production
- Use environment variables for sensitive data
- Enable HTTPS
- Use PostgreSQL backups
- Implement rate limiting
- Add authentication on all endpoints
- Regular security audits

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- 📧 Email: shrutikam03@gmail.com
- 🔗 LinkedIn: https://linkedin.com/in/shrutika-malve
- 💻 GitHub: https://github.com/ShrutikaM25

---

**Made with ❤️ by Shrutika Malve**
