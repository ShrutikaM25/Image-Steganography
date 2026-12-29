import numpy as np
import librosa
import soundfile as sf
from typing import Tuple

def encode_audio_lsb(audio_path: str, data: bytes, output_path: str) -> Tuple[bool, str]:
    """
    Hide data in audio file using LSB steganography on WAV files.

    Args:
        audio_path: Path to input audio file (WAV, MP3, etc.)
        data: Data to hide (bytes)
        output_path: Path to save output WAV file

    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        # Load audio file
        audio_data, sr = librosa.load(audio_path, sr=None, mono=False)

        # Ensure audio is in integer format for bit manipulation
        if audio_data.dtype != np.int16:
            audio_data = (audio_data * 32767).astype(np.int16)

        # Flatten audio (convert stereo to mono if needed)
        if len(audio_data.shape) > 1:
            audio_flat = audio_data.flatten()
        else:
            audio_flat = audio_data.copy()

        # Prepare data with length header (4 bytes)
        data_length = len(data)
        data_to_hide = data_length.to_bytes(4, byteorder='big') + data

        # Check capacity
        capacity = len(audio_flat) // 8
        if len(data_to_hide) > capacity:
            return False, f"Data too large. Audio capacity: {capacity} bytes, data size: {len(data_to_hide)} bytes"

        # Convert data to bits
        data_bits = bin(int.from_bytes(data_to_hide, 'big'))[2:].zfill(len(data_to_hide) * 8)

        # Hide data in LSB of audio samples
        bit_index = 0
        for i in range(len(audio_flat)):
            if bit_index < len(data_bits):
                bit = int(data_bits[bit_index])
                audio_flat[i] = (audio_flat[i] & 0xFFFE) | bit
                bit_index += 1
            else:
                break

        # Reshape if needed and save
        if len(audio_data.shape) > 1:
            audio_flat = audio_flat.reshape(audio_data.shape)

        # Normalize to [-1, 1] range for soundfile
        audio_normalized = audio_flat.astype(np.float32) / 32768.0

        # Save output audio
        sf.write(output_path, audio_normalized, sr)

        return True, f"Successfully hid {len(data)} bytes in audio file"

    except Exception as e:
        return False, f"Error encoding audio: {str(e)}"


def decode_audio_lsb(audio_path: str) -> Tuple[bool, bytes, str]:
    """
    Extract data hidden in audio file using LSB steganography.

    Args:
        audio_path: Path to stego audio file

    Returns:
        Tuple of (success: bool, data: bytes, message: str)
    """
    try:
        # Load audio file
        audio_data, sr = librosa.load(audio_path, sr=None, mono=False)

        # Ensure audio is in integer format
        if audio_data.dtype != np.int16:
            audio_data = (audio_data * 32767).astype(np.int16)

        # Flatten audio
        if len(audio_data.shape) > 1:
            audio_flat = audio_data.flatten()
        else:
            audio_flat = audio_data.copy()

        # Extract bits from LSB
        extracted_bits = []
        for sample in audio_flat:
            extracted_bits.append(str(sample & 1))

        if len(extracted_bits) < 32:
            return False, b'', "Not enough audio data to extract"

        # First 32 bits contain the data length
        length_bits = ''.join(extracted_bits[:32])
        data_length = int(length_bits, 2)

        # Extract actual data
        data_bits = ''.join(extracted_bits[32:32 + (data_length * 8)])

        if len(data_bits) < data_length * 8:
            return False, b'', "Insufficient audio data to extract complete message"

        extracted_data = int(data_bits, 2).to_bytes(data_length, byteorder='big')

        return True, extracted_data, f"Successfully extracted {data_length} bytes from audio"

    except Exception as e:
        return False, b'', f"Error decoding audio: {str(e)}"


def calculate_audio_capacity(audio_path: str) -> Tuple[bool, int, str]:
    """
    Calculate maximum data capacity for an audio file.

    Args:
        audio_path: Path to audio file

    Returns:
        Tuple of (success: bool, capacity: int in bytes, message: str)
    """
    try:
        # Load audio file
        audio_data, sr = librosa.load(audio_path, sr=None, mono=False)

        # Get duration
        duration = librosa.get_duration(y=audio_data, sr=sr)

        # Flatten audio
        if len(audio_data.shape) > 1:
            audio_flat = audio_data.flatten()
        else:
            audio_flat = audio_data.copy()

        # Capacity: 1 bit per sample / 8 = 1 byte per 8 samples
        # Reserve first 4 bytes for length header
        total_capacity = len(audio_flat) // 8
        usable_capacity = total_capacity - 4

        channels = 1 if len(audio_data.shape) == 1 else audio_data.shape[0]

        return True, usable_capacity, f"Audio: {sr}Hz, {channels} channel(s), {duration:.1f}s duration, {usable_capacity:,} bytes capacity"

    except Exception as e:
        return False, 0, f"Error calculating capacity: {str(e)}"
