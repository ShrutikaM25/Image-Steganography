from celery import Celery
from pathlib import Path
from typing import Dict, Any
import os
from .steganography import encode_lsb_image, decode_lsb_image
from .video_stego import encode_video_lsb, decode_video_lsb
from .audio_stego import encode_audio_lsb, decode_audio_lsb
from .crypto import encrypt_message, decrypt_message, derive_key

# Initialize Celery app
celery_app = Celery(
    'steganography',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/1'
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
)


@celery_app.task(bind=True)
def encode_image_task(self, input_path: str, output_path: str, secret_data: str, password: str) -> Dict[str, Any]:
    """
    Async task for image steganography encoding.

    Args:
        self: Task self reference
        input_path: Path to carrier image
        output_path: Path to save stego image
        secret_data: Secret message/data to hide
        password: Encryption password

    Returns:
        Dictionary with task result
    """
    try:
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Encrypting data...'})

        # Encrypt data
        key = derive_key(password)
        encrypted_data = encrypt_message(secret_data, key)

        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100, 'status': 'Encoding image...'})

        # Encode into image
        success, message = encode_lsb_image(input_path, encrypted_data, output_path)

        if success:
            file_size = os.path.getsize(output_path)
            self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Complete'})
            return {
                'success': True,
                'message': message,
                'output_file': output_path,
                'file_size': file_size
            }
        else:
            return {'success': False, 'message': message}

    except Exception as e:
        return {'success': False, 'message': f"Task error: {str(e)}"}


@celery_app.task(bind=True)
def decode_image_task(self, input_path: str, password: str) -> Dict[str, Any]:
    """
    Async task for image steganography decoding.

    Args:
        self: Task self reference
        input_path: Path to stego image
        password: Decryption password

    Returns:
        Dictionary with extracted data
    """
    try:
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Decoding image...'})

        # Decode from image
        success, encrypted_data = decode_lsb_image(input_path)

        if not success:
            return {'success': False, 'message': encrypted_data}

        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100, 'status': 'Decrypting data...'})

        # Decrypt data
        key = derive_key(password)
        try:
            decrypted_data = decrypt_message(encrypted_data, key)
            self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Complete'})
            return {
                'success': True,
                'data': decrypted_data,
                'size': len(decrypted_data)
            }
        except Exception as e:
            return {'success': False, 'message': f"Decryption failed: {str(e)}"}

    except Exception as e:
        return {'success': False, 'message': f"Task error: {str(e)}"}


@celery_app.task(bind=True)
def encode_video_task(self, input_path: str, output_path: str, secret_data: str, password: str) -> Dict[str, Any]:
    """
    Async task for video steganography encoding.
    """
    try:
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Encrypting data...'})

        # Encrypt data
        key = derive_key(password)
        encrypted_data = encrypt_message(secret_data, key)

        self.update_state(state='PROGRESS', meta={'current': 30, 'total': 100, 'status': 'Encoding video...'})

        # Encode into video
        success, message = encode_video_lsb(input_path, encrypted_data, output_path)

        if success:
            file_size = os.path.getsize(output_path)
            self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Complete'})
            return {
                'success': True,
                'message': message,
                'output_file': output_path,
                'file_size': file_size
            }
        else:
            return {'success': False, 'message': message}

    except Exception as e:
        return {'success': False, 'message': f"Task error: {str(e)}"}


@celery_app.task(bind=True)
def decode_video_task(self, input_path: str, password: str) -> Dict[str, Any]:
    """
    Async task for video steganography decoding.
    """
    try:
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Decoding video...'})

        success, encrypted_data, message = decode_video_lsb(input_path)

        if not success:
            return {'success': False, 'message': message}

        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100, 'status': 'Decrypting data...'})

        # Decrypt data
        key = derive_key(password)
        try:
            decrypted_data = decrypt_message(encrypted_data, key)
            self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Complete'})
            return {
                'success': True,
                'data': decrypted_data,
                'size': len(decrypted_data)
            }
        except Exception as e:
            return {'success': False, 'message': f"Decryption failed: {str(e)}"}

    except Exception as e:
        return {'success': False, 'message': f"Task error: {str(e)}"}


@celery_app.task(bind=True)
def encode_audio_task(self, input_path: str, output_path: str, secret_data: str, password: str) -> Dict[str, Any]:
    """
    Async task for audio steganography encoding.
    """
    try:
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Encrypting data...'})

        # Encrypt data
        key = derive_key(password)
        encrypted_data = encrypt_message(secret_data, key)

        self.update_state(state='PROGRESS', meta={'current': 30, 'total': 100, 'status': 'Encoding audio...'})

        # Encode into audio
        success, message = encode_audio_lsb(input_path, encrypted_data, output_path)

        if success:
            file_size = os.path.getsize(output_path)
            self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Complete'})
            return {
                'success': True,
                'message': message,
                'output_file': output_path,
                'file_size': file_size
            }
        else:
            return {'success': False, 'message': message}

    except Exception as e:
        return {'success': False, 'message': f"Task error: {str(e)}"}


@celery_app.task(bind=True)
def decode_audio_task(self, input_path: str, password: str) -> Dict[str, Any]:
    """
    Async task for audio steganography decoding.
    """
    try:
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Decoding audio...'})

        success, encrypted_data, message = decode_audio_lsb(input_path)

        if not success:
            return {'success': False, 'message': message}

        self.update_state(state='PROGRESS', meta={'current': 50, 'total': 100, 'status': 'Decrypting data...'})

        # Decrypt data
        key = derive_key(password)
        try:
            decrypted_data = decrypt_message(encrypted_data, key)
            self.update_state(state='PROGRESS', meta={'current': 100, 'total': 100, 'status': 'Complete'})
            return {
                'success': True,
                'data': decrypted_data,
                'size': len(decrypted_data)
            }
        except Exception as e:
            return {'success': False, 'message': f"Decryption failed: {str(e)}"}

    except Exception as e:
        return {'success': False, 'message': f"Task error: {str(e)}"}


@celery_app.task(bind=True)
def batch_encode_task(self, file_list: list, output_dir: str, password: str) -> Dict[str, Any]:
    """
    Async task for batch encoding multiple files.

    Args:
        self: Task self reference
        file_list: List of file paths to encode
        output_dir: Directory to save output files
        password: Encryption password

    Returns:
        Dictionary with batch processing results
    """
    try:
        results = []
        total_files = len(file_list)

        for idx, file_path in enumerate(file_list):
            try:
                self.update_state(state='PROGRESS',
                                meta={'current': idx, 'total': total_files,
                                      'status': f'Processing {Path(file_path).name}...'})

                output_file = os.path.join(output_dir, f"stego_{Path(file_path).name}")

                # Read file
                with open(file_path, 'rb') as f:
                    file_data = f.read()

                # Create output directory if needed
                os.makedirs(output_dir, exist_ok=True)

                # Encrypt and save
                key = derive_key(password)
                encrypted = encrypt_message(file_data, key)

                with open(output_file, 'wb') as f:
                    f.write(encrypted)

                results.append({
                    'file': file_path,
                    'status': 'success',
                    'output': output_file,
                    'size': os.path.getsize(output_file)
                })

            except Exception as e:
                results.append({
                    'file': file_path,
                    'status': 'error',
                    'message': str(e)
                })

        return {
            'success': True,
            'total_files': total_files,
            'results': results
        }

    except Exception as e:
        return {'success': False, 'message': f"Batch task error: {str(e)}"}
