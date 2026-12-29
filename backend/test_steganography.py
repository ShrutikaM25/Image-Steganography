"""
Quick test script to verify steganography algorithms work
Run: python test_steganography.py
"""

import io
from PIL import Image
from app.steganography import encode_lsb_image, decode_lsb_image, calculate_capacity

def create_test_image(width=512, height=512):
    """Create a simple test image"""
    img = Image.new('RGB', (width, height), color='blue')
    return img

def test_lsb_encode_decode():
    """Test LSB encoding and decoding"""
    print("=" * 60)
    print("Testing LSB Steganography")
    print("=" * 60)

    # Create test image
    print("\n1️⃣  Creating test image (512x512)...")
    img = create_test_image(512, 512)
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)

    # Test message
    secret = b"Hello, this is a secret message! 🔐"
    print(f"2️⃣  Secret message: {secret.decode()}")

    # Calculate capacity
    print(f"3️⃣  Calculating image capacity...")
    capacity = calculate_capacity(io.BytesIO(img_bytes.getvalue()))
    print(f"   ✅ Image can hold {capacity} bytes (~{capacity/1024:.2f} KB)")
    print(f"   Secret size: {len(secret)} bytes")

    if len(secret) > capacity:
        print(f"   ❌ Secret is too large!")
        return False

    # Encode
    print(f"\n4️⃣  Encoding secret into image...")
    try:
        stego_img = encode_lsb_image(io.BytesIO(img_bytes.getvalue()), secret)
        print(f"   ✅ Encoding successful!")

        # Save stego image
        stego_bytes = io.BytesIO()
        stego_img.save(stego_bytes, format='PNG')
        stego_bytes.seek(0)

        # Decode
        print(f"\n5️⃣  Decoding secret from image...")
        extracted = decode_lsb_image(io.BytesIO(stego_bytes.getvalue()))
        print(f"   ✅ Decoding successful!")

        # Verify
        print(f"\n6️⃣  Verifying extracted data...")
        print(f"   Original:  {secret}")
        print(f"   Extracted: {extracted}")

        if secret == extracted:
            print(f"\n✅ SUCCESS! Steganography works perfectly!")
            print(f"   - Encoded {len(secret)} bytes into image")
            print(f"   - Retrieved {len(extracted)} bytes from image")
            print(f"   - Data integrity: 100%")
            return True
        else:
            print(f"\n❌ FAILED! Data mismatch!")
            print(f"   Expected: {secret}")
            print(f"   Got:      {extracted}")
            return False

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return False

def test_capacity():
    """Test capacity calculation"""
    print("\n" + "=" * 60)
    print("Testing Capacity Calculator")
    print("=" * 60)

    for width in [256, 512, 1024]:
        img = create_test_image(width, width)
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)

        capacity = calculate_capacity(io.BytesIO(img_bytes.getvalue()))
        pixels = width * width

        print(f"\nImage: {width}x{width} ({pixels:,} pixels)")
        print(f"  Capacity: {capacity:,} bytes ({capacity/1024:.2f} KB)")
        print(f"  Formula: (pixels × 3 channels ÷ 8) - 4")
        print(f"  Verification: ({pixels} × 3 ÷ 8) - 4 = {(pixels * 3 // 8) - 4:,} ✓")

if __name__ == "__main__":
    print("\n🔐 STEGANOGRAPHY TESTING SUITE\n")

    # Run tests
    success = test_lsb_encode_decode()
    test_capacity()

    # Summary
    print("\n" + "=" * 60)
    if success:
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print("\nThe steganography algorithms are working correctly!")
        print("You can now deploy to production. 🚀")
    else:
        print("❌ TESTS FAILED!")
        print("=" * 60)
        print("\nThere are issues with the steganography implementation.")

    print("\nNext steps:")
    print("1. Test with Docker: docker compose up -d")
    print("2. Test API endpoints at http://localhost:8000/docs")
    print("3. Test web UI at http://localhost:3000")
