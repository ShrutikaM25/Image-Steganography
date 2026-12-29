import cv2
import numpy as np
from pathlib import Path
from typing import Tuple

def encode_video_lsb(video_path: str, data: bytes, output_path: str) -> Tuple[bool, str]:
    """
    Hide data in video frames using LSB steganography.

    Args:
        video_path: Path to input video file
        data: Data to hide (bytes)
        output_path: Path to save output video

    Returns:
        Tuple of (success: bool, message: str)
    """
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        return False, "Failed to open video file"

    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    if not out.isOpened():
        cap.release()
        return False, "Failed to create output video"

    # Prepare data with length header (8 bytes for large files)
    data_length = len(data)
    data_to_hide = data_length.to_bytes(8, byteorder='big') + data

    # Calculate capacity per frame (height * width * 3 channels * 1 bit per pixel)
    capacity_per_frame = (height * width * 3) // 8
    total_capacity = capacity_per_frame * total_frames

    if len(data_to_hide) > total_capacity:
        cap.release()
        out.release()
        return False, f"Data too large. Capacity: {total_capacity} bytes"

    data_bits = bin(int.from_bytes(data_to_hide, 'big'))[2:].zfill(len(data_to_hide) * 8)
    bit_index = 0
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Flatten frame for bit manipulation
        frame_flat = frame.flatten()

        # Hide bits in this frame
        for i in range(min(len(frame_flat), len(data_bits) - bit_index)):
            if bit_index < len(data_bits):
                bit = int(data_bits[bit_index])
                frame_flat[i] = (frame_flat[i] & 0xFE) | bit
                bit_index += 1
            else:
                break

        # Reshape back to frame
        frame = frame_flat.reshape(frame.shape)
        frame = frame.astype(np.uint8)

        out.write(frame)
        frame_count += 1

    cap.release()
    out.release()

    return True, f"Successfully hid data in {frame_count} frames"


def decode_video_lsb(video_path: str) -> Tuple[bool, bytes, str]:
    """
    Extract data hidden in video frames using LSB steganography.

    Args:
        video_path: Path to stego video file

    Returns:
        Tuple of (success: bool, data: bytes, message: str)
    """
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        return False, b'', "Failed to open video file"

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    capacity_per_frame = (height * width * 3) // 8
    total_capacity = capacity_per_frame * total_frames

    # Extract all bits
    extracted_bits = []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_flat = frame.flatten()
        for byte_val in frame_flat:
            extracted_bits.append(str(byte_val & 1))

    cap.release()

    if len(extracted_bits) < 64:
        return False, b'', "Not enough data to extract"

    # First 64 bits contain the data length
    length_bits = ''.join(extracted_bits[:64])
    data_length = int(length_bits, 2)

    # Extract actual data
    data_bits = ''.join(extracted_bits[64:64 + (data_length * 8)])

    if len(data_bits) < data_length * 8:
        return False, b'', "Insufficient data to extract"

    extracted_data = int(data_bits, 2).to_bytes(data_length, byteorder='big')

    return True, extracted_data, f"Successfully extracted {data_length} bytes from video"


def calculate_video_capacity(video_path: str) -> Tuple[bool, int, str]:
    """
    Calculate maximum data capacity for a video file.

    Args:
        video_path: Path to video file

    Returns:
        Tuple of (success: bool, capacity: int in bytes, message: str)
    """
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        return False, 0, "Failed to open video file"

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    duration = total_frames / fps if fps > 0 else 0

    cap.release()

    # Capacity: (height * width * 3 channels) / 8 bits per byte * number of frames
    capacity_per_frame = (height * width * 3) // 8
    total_capacity = capacity_per_frame * total_frames

    # Reserve first 8 bytes for length header
    usable_capacity = total_capacity - 8

    return True, usable_capacity, f"Video: {width}x{height}, {total_frames} frames, {duration:.1f}s duration, {usable_capacity:,} bytes capacity"
