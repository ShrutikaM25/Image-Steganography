import zlib
import gzip
from typing import Tuple

class CompressionManager:
    """Handles compression and decompression of data before steganography."""

    # Compression levels
    COMPRESSION_NONE = 0
    COMPRESSION_FAST = 1
    COMPRESSION_DEFAULT = 6
    COMPRESSION_BEST = 9

    # Compression algorithms
    ZLIB = 'zlib'
    GZIP = 'gzip'

    @staticmethod
    def compress(data: bytes, algorithm: str = ZLIB, level: int = COMPRESSION_DEFAULT) -> Tuple[bool, bytes, str]:
        """
        Compress data before steganography encoding.

        Args:
            data: Data to compress (bytes)
            algorithm: Compression algorithm ('zlib' or 'gzip')
            level: Compression level (0-9, where 0=no compression, 9=best compression)

        Returns:
            Tuple of (success: bool, compressed_data: bytes, message: str)
        """
        try:
            if level < 0 or level > 9:
                return False, b'', "Compression level must be between 0 and 9"

            if level == 0:
                # No compression
                return True, data, f"Data not compressed (size: {len(data)} bytes)"

            if algorithm == CompressionManager.ZLIB:
                compressed = zlib.compress(data, level)
            elif algorithm == CompressionManager.GZIP:
                compressed = gzip.compress(data, compresslevel=level)
            else:
                return False, b'', f"Unknown compression algorithm: {algorithm}"

            original_size = len(data)
            compressed_size = len(compressed)
            compression_ratio = (1 - compressed_size / original_size) * 100

            message = f"Compressed with {algorithm}: {original_size} → {compressed_size} bytes ({compression_ratio:.1f}% reduction)"

            return True, compressed, message

        except Exception as e:
            return False, b'', f"Compression error: {str(e)}"

    @staticmethod
    def decompress(compressed_data: bytes, algorithm: str = ZLIB) -> Tuple[bool, bytes, str]:
        """
        Decompress data after steganography decoding.

        Args:
            compressed_data: Compressed data (bytes)
            algorithm: Compression algorithm used ('zlib' or 'gzip')

        Returns:
            Tuple of (success: bool, decompressed_data: bytes, message: str)
        """
        try:
            if algorithm == CompressionManager.ZLIB:
                decompressed = zlib.decompress(compressed_data)
            elif algorithm == CompressionManager.GZIP:
                decompressed = gzip.decompress(compressed_data)
            else:
                return False, b'', f"Unknown compression algorithm: {algorithm}"

            original_size = len(compressed_data)
            decompressed_size = len(decompressed)

            message = f"Decompressed {original_size} → {decompressed_size} bytes"

            return True, decompressed, message

        except Exception as e:
            return False, b'', f"Decompression error: {str(e)}"

    @staticmethod
    def auto_detect_and_decompress(data: bytes) -> Tuple[bool, bytes, str]:
        """
        Try to auto-detect compression algorithm and decompress.

        Args:
            data: Data to decompress (bytes)

        Returns:
            Tuple of (success: bool, decompressed_data: bytes, message: str)
        """
        # Try gzip first (magic number: 1f 8b)
        if data[:2] == b'\x1f\x8b':
            return CompressionManager.decompress(data, CompressionManager.GZIP)

        # Try zlib (magic number: 78)
        if data[0] == 0x78:
            return CompressionManager.decompress(data, CompressionManager.ZLIB)

        # Not compressed
        return True, data, "Data is not compressed"

    @staticmethod
    def get_compression_stats(original_size: int, compressed_size: int) -> dict:
        """
        Calculate compression statistics.

        Args:
            original_size: Original data size in bytes
            compressed_size: Compressed data size in bytes

        Returns:
            Dictionary with compression statistics
        """
        return {
            'original_size': original_size,
            'compressed_size': compressed_size,
            'compression_ratio': compressed_size / original_size if original_size > 0 else 0,
            'savings_percent': (1 - compressed_size / original_size) * 100 if original_size > 0 else 0,
            'savings_bytes': original_size - compressed_size
        }
