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
from app.video_stego import encode_video_lsb, decode_video_lsb, calculate_video_capacity
from app.audio_stego import encode_audio_lsb, decode_audio_lsb, calculate_audio_capacity
from app.compression import CompressionManager
from app.celery_tasks import (
    encode_image_task, decode_image_task,
    encode_video_task, decode_video_task,
    encode_audio_task, decode_audio_task,
    batch_encode_task
)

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


# ============= Video Endpoints (Phase 2) =============

@app.post("/api/encode/video")
async def encode_video(
    file: UploadFile = File(...),
    secret_data: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Hide data in video file"""
    try:
        video_data = await file.read()
        secret = await secret_data.read()

        if len(video_data) > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="Video file too large")

        # Save temp video
        temp_video = f"temp/{uuid.uuid4()}.mp4"
        os.makedirs("temp", exist_ok=True)
        with open(temp_video, 'wb') as f:
            f.write(video_data)

        # Queue async task
        output_id = str(uuid.uuid4())
        output_path = f"outputs/{output_id}.mp4"
        os.makedirs("outputs", exist_ok=True)

        task = encode_video_task.delay(temp_video, output_path, secret.decode(), "password")

        # Create job record
        job = Job(
            user_id=current_user.id,
            job_type="encode",
            status="processing",
            algorithm="lsb-video",
            file_type="video",
            output_url=output_path,
            task_id=task.id
        )
        db.add(job)
        db.commit()

        return {"job_id": str(job.id), "task_id": task.id, "status": "processing"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/decode/video")
async def decode_video(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Extract hidden data from video"""
    try:
        video_data = await file.read()

        # Save temp video
        temp_video = f"temp/{uuid.uuid4()}.mp4"
        os.makedirs("temp", exist_ok=True)
        with open(temp_video, 'wb') as f:
            f.write(video_data)

        # Queue async task
        task = decode_video_task.delay(temp_video, "password")

        # Create job record
        job = Job(
            user_id=current_user.id,
            job_type="decode",
            status="processing",
            algorithm="lsb-video",
            file_type="video",
            task_id=task.id
        )
        db.add(job)
        db.commit()

        return {"job_id": str(job.id), "task_id": task.id, "status": "processing"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/capacity/video")
async def get_video_capacity(file: UploadFile = File(...)):
    """Calculate capacity for video file"""
    try:
        video_data = await file.read()

        # Save temp video
        temp_video = f"temp/{uuid.uuid4()}.mp4"
        os.makedirs("temp", exist_ok=True)
        with open(temp_video, 'wb') as f:
            f.write(video_data)

        success, capacity, message = calculate_video_capacity(temp_video)

        # Cleanup
        os.remove(temp_video)

        if success:
            return {"capacity_bytes": capacity, "capacity_mb": capacity / (1024*1024), "message": message}
        else:
            raise HTTPException(status_code=400, detail=message)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============= Audio Endpoints (Phase 2) =============

@app.post("/api/encode/audio")
async def encode_audio(
    file: UploadFile = File(...),
    secret_data: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Hide data in audio file"""
    try:
        audio_data = await file.read()
        secret = await secret_data.read()

        # Save temp audio
        temp_audio = f"temp/{uuid.uuid4()}.wav"
        os.makedirs("temp", exist_ok=True)
        with open(temp_audio, 'wb') as f:
            f.write(audio_data)

        # Queue async task
        output_id = str(uuid.uuid4())
        output_path = f"outputs/{output_id}.wav"
        os.makedirs("outputs", exist_ok=True)

        task = encode_audio_task.delay(temp_audio, output_path, secret.decode(), "password")

        # Create job record
        job = Job(
            user_id=current_user.id,
            job_type="encode",
            status="processing",
            algorithm="lsb-audio",
            file_type="audio",
            output_url=output_path,
            task_id=task.id
        )
        db.add(job)
        db.commit()

        return {"job_id": str(job.id), "task_id": task.id, "status": "processing"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/decode/audio")
async def decode_audio(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Extract hidden data from audio"""
    try:
        audio_data = await file.read()

        # Save temp audio
        temp_audio = f"temp/{uuid.uuid4()}.wav"
        os.makedirs("temp", exist_ok=True)
        with open(temp_audio, 'wb') as f:
            f.write(audio_data)

        # Queue async task
        task = decode_audio_task.delay(temp_audio, "password")

        # Create job record
        job = Job(
            user_id=current_user.id,
            job_type="decode",
            status="processing",
            algorithm="lsb-audio",
            file_type="audio",
            task_id=task.id
        )
        db.add(job)
        db.commit()

        return {"job_id": str(job.id), "task_id": task.id, "status": "processing"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/capacity/audio")
async def get_audio_capacity(file: UploadFile = File(...)):
    """Calculate capacity for audio file"""
    try:
        audio_data = await file.read()

        # Save temp audio
        temp_audio = f"temp/{uuid.uuid4()}.wav"
        os.makedirs("temp", exist_ok=True)
        with open(temp_audio, 'wb') as f:
            f.write(audio_data)

        success, capacity, message = calculate_audio_capacity(temp_audio)

        # Cleanup
        os.remove(temp_audio)

        if success:
            return {"capacity_bytes": capacity, "capacity_mb": capacity / (1024*1024), "message": message}
        else:
            raise HTTPException(status_code=400, detail=message)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============= Compression Endpoints (Phase 2) =============

@app.post("/api/compress")
def compress_data(data: str, algorithm: str = "zlib", level: int = 6):
    """Compress data before steganography"""
    success, compressed, message = CompressionManager.compress(
        data.encode(), algorithm, level
    )

    if success:
        return {
            "compressed": compressed.hex(),
            "original_size": len(data),
            "compressed_size": len(compressed),
            "message": message
        }
    else:
        raise HTTPException(status_code=400, detail=message)


@app.post("/api/decompress")
def decompress_data(compressed_hex: str, algorithm: str = "zlib"):
    """Decompress data after steganography"""
    try:
        compressed = bytes.fromhex(compressed_hex)
        success, decompressed, message = CompressionManager.decompress(compressed, algorithm)

        if success:
            return {
                "decompressed": decompressed.decode(),
                "compressed_size": len(compressed),
                "decompressed_size": len(decompressed),
                "message": message
            }
        else:
            raise HTTPException(status_code=400, detail=message)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============= Batch Processing (Phase 2) =============

@app.post("/api/batch/encode")
async def batch_encode(
    files: list[UploadFile] = File(...),
    output_format: str = "encrypted",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Batch process multiple files"""
    try:
        file_list = []
        temp_dir = f"temp/{uuid.uuid4()}"
        os.makedirs(temp_dir, exist_ok=True)

        # Save uploaded files
        for file in files:
            file_data = await file.read()
            file_path = os.path.join(temp_dir, file.filename)
            with open(file_path, 'wb') as f:
                f.write(file_data)
            file_list.append(file_path)

        # Queue batch task
        output_dir = f"outputs/{uuid.uuid4()}"
        task = batch_encode_task.delay(file_list, output_dir, "password")

        # Create job record
        job = Job(
            user_id=current_user.id,
            job_type="batch_encode",
            status="processing",
            algorithm="batch-lsb",
            file_type="batch",
            output_url=output_dir,
            task_id=task.id
        )
        db.add(job)
        db.commit()

        return {"job_id": str(job.id), "task_id": task.id, "status": "processing", "files": len(files)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============= Task Status =============

@app.get("/api/task/{task_id}")
def get_task_status(task_id: str):
    """Get Celery task status"""
    from app.celery_tasks import celery_app

    task = celery_app.AsyncResult(task_id)

    return {
        "task_id": task_id,
        "status": task.status,
        "result": task.result if task.ready() else None,
        "progress": task.info if task.status == 'PROGRESS' else None
    }


# ============= Health Check =============

@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
