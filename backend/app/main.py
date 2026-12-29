from fastapi import FastAPI, Depends, File, UploadFile, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import timedelta
from PIL import Image
import io
import uuid
import os

from app.config import settings
from app.database import get_db, engine, Base
from app.models import User, Job
from app.schemas import UserRegister, UserLogin, Token, JobCreate, JobResponse
from app.security import hash_password, verify_password, create_access_token, get_current_user
from app.steganography import encode_lsb_image, decode_lsb_image, calculate_capacity

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Steganography Platform API",
    description="Production-grade image, video, and audio steganography",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============= Auth Endpoints =============

@app.post("/auth/register", response_model=Token)
def register(user: UserRegister, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create user
    new_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Create token
    access_token = create_access_token(
        data={"sub": new_user.email},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/auth/login", response_model=Token)
def login(user: UserLogin, db: Session = Depends(get_db)):
    """Login user"""
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = create_access_token(
        data={"sub": db_user.email},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"access_token": access_token, "token_type": "bearer"}


# ============= Image Endpoints =============

@app.post("/api/encode")
async def encode_image(
    file: UploadFile = File(...),
    secret_data: UploadFile = File(...),
    algorithm: str = "lsb",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Hide data in image

    - **file**: Carrier image (PNG, JPG)
    - **secret_data**: Data to hide (text or file)
    - **algorithm**: LSB, DCT, DWT (Phase 2+)
    """
    try:
        # Read files
        carrier = await file.read()
        secret = await secret_data.read()

        # Validate file sizes
        if len(carrier) > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="Carrier file too large")
        if len(secret) > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="Secret file too large")

        # Encode
        carrier_img = Image.open(io.BytesIO(carrier))
        stego_img = encode_lsb_image(io.BytesIO(carrier), secret, None)

        # Save output
        output_id = str(uuid.uuid4())
        output_path = f"outputs/{output_id}.png"
        os.makedirs("outputs", exist_ok=True)
        stego_img.save(output_path)

        # Create job record
        job = Job(
            user_id=current_user.id,
            job_type="encode",
            status="completed",
            algorithm=algorithm,
            file_type="image",
            output_url=output_path
        )
        db.add(job)
        db.commit()

        return JobResponse.model_validate(job)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/decode")
async def decode_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Extract hidden data from image

    - **file**: Stego image (PNG, JPG with hidden data)
    """
    try:
        # Read file
        stego_data = await file.read()

        if len(stego_data) > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large")

        # Decode
        secret = decode_lsb_image(io.BytesIO(stego_data))

        # Save output
        output_id = str(uuid.uuid4())
        output_path = f"outputs/{output_id}.bin"
        os.makedirs("outputs", exist_ok=True)
        with open(output_path, 'wb') as f:
            f.write(secret)

        # Create job record
        job = Job(
            user_id=current_user.id,
            job_type="decode",
            status="completed",
            algorithm="lsb",
            file_type="image",
            output_url=output_path
        )
        db.add(job)
        db.commit()

        return JobResponse.model_validate(job)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get job status"""
    job = db.query(Job).filter(Job.id == job_id, Job.user_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse.model_validate(job)


@app.get("/api/results/{job_id}")
def download_result(job_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Download job result"""
    job = db.query(Job).filter(Job.id == job_id, Job.user_id == current_user.id).first()
    if not job or not job.output_url:
        raise HTTPException(status_code=404, detail="Result not found")

    if not os.path.exists(job.output_url):
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(job.output_url)


@app.get("/api/capacity")
async def get_capacity(file: UploadFile = File(...)):
    """Calculate how much data can be hidden in image"""
    try:
        image_data = await file.read()
        from PIL import Image
        img = Image.open(io.BytesIO(image_data))
        capacity = calculate_capacity(io.BytesIO(image_data))
        return {"capacity_bytes": capacity, "capacity_mb": capacity / (1024*1024)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============= Health Check =============

@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
