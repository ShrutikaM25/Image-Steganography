"""
Steganography algorithms for hiding and extracting data
"""
from PIL import Image
import numpy as np
import io
from typing import Tuple

def encode_lsb_image(carrier_image_path: str, secret_data: bytes, password: str = None) -> Image.Image:
    """
    Hide data in image using LSB (Least Significant Bit) method

    Args:
        carrier_image_path: Path to carrier image
        secret_data: Data to hide (bytes)
        password: Optional encryption password

    Returns:
        PIL Image with hidden data
    """
    img = Image.open(carrier_image_path)

    # Convert to RGB if necessary
    if img.mode != 'RGB':
        img = img.convert('RGB')

    # Get image data
    img_data = np.array(img)

    # Flatten the array
    flat_img = img_data.flatten()

    # Prepare data: add length header (4 bytes) + data
    data_length = len(secret_data).to_bytes(4, byteorder='big')
    full_data = data_length + secret_data

    # Check if image is large enough
    if len(flat_img) < len(full_data) * 8:
        raise ValueError("Image is too small to hide the data")

    # Convert data to binary
    data_bits = ''.join(format(byte, '08b') for byte in full_data)

    # Hide data in LSBs
    for i, bit in enumerate(data_bits):
        flat_img[i] = (flat_img[i] & 0xFE) | int(bit)

    # Reshape and convert back to image
    stego_img = flat_img.reshape(img_data.shape)
    return Image.fromarray(stego_img.astype('uint8'), 'RGB')


def decode_lsb_image(stego_image_path: str) -> bytes:
    """
    Extract hidden data from image using LSB method

    Args:
        stego_image_path: Path to stego image

    Returns:
        Extracted data (bytes)
    """
    img = Image.open(stego_image_path)

    if img.mode != 'RGB':
        img = img.convert('RGB')

    img_data = np.array(img)
    flat_img = img_data.flatten()

    # Extract length (first 32 bits)
    length_bits = ''.join(str(flat_img[i] & 1) for i in range(32))
    data_length = int(length_bits, 2)

    # Extract data
    data_bits = ''.join(str(flat_img[i] & 1) for i in range(32, 32 + data_length * 8))

    # Convert bits back to bytes
    data = bytes(int(data_bits[i:i+8], 2) for i in range(0, len(data_bits), 8))
    return data


def calculate_capacity(image_path: str) -> int:
    """Calculate how many bytes can be hidden in image"""
    img = Image.open(image_path)
    if img.mode != 'RGB':
        img = img.convert('RGB')

    pixel_count = img.width * img.height * 3  # RGB = 3 channels
    # Minus 4 bytes for length header
    return (pixel_count // 8) - 4
