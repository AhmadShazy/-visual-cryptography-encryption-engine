import sys
import argparse

def run_tests():
    """
    Automated CLI Unit-Test suite to verify the mathematical correctness of
    the VCS binarization, pixel expansion, noise distribution, and decryption.
    """
    print("==================================================")
    print("  VCS AUTOMATED CLI UNIT-TEST SUITE  ")
    print("==================================================")
    try:
        import numpy as np
        from PIL import Image
        from vcs.crypto import vcs_encrypt, vcs_decrypt
        
        # 1. Create a dummy test image (50x50 with a black square in the middle)
        print("[TEST 1] Creating a secret image (50x50 px, central black square)...")
        img = Image.new("L", (50, 50), 255) # white background
        arr = np.array(img)
        arr[15:35, 15:35] = 0 # draw 20x20 black square
        img = Image.fromarray(arr, mode="L")
        print("  [OK] Test secret image created.")
        
        # 2. Run VCS Encryption
        print("[TEST 2] Running VCS Encryption (2x subpixel expansion)...")
        s1, s2, stats = vcs_encrypt(img)
        
        # Verify output dimensions
        print(f"  - Original image size: {img.size}")
        print(f"  - Share 1 size: {s1.size}")
        print(f"  - Share 2 size: {s2.size}")
        assert s1.size == (100, 100), "Error: Share 1 must be exactly 2x size of original (100x100)"
        assert s2.size == (100, 100), "Error: Share 2 must be exactly 2x size of original (100x100)"
        print("  [OK] Share sizes verified (correct 2x scaling).")
        
        # Verify perfect noise density (exactly 50.0% black pixels in each share)
        s1_arr = np.array(s1)
        s2_arr = np.array(s2)
        s1_ratio = (np.sum(s1_arr == 0) / s1_arr.size) * 100.0
        s2_ratio = (np.sum(s2_arr == 0) / s2_arr.size) * 100.0
        print(f"  - Share 1 black pixel ratio: {s1_ratio:.2f}%")
        print(f"  - Share 2 black pixel ratio: {s2_ratio:.2f}%")
        
        # In 2-out-of-2 VCS, every pixel maps to a 2x2 block with exactly 2 black pixels.
        # Thus, the black pixel ratio must be EXACTLY 50.00% regardless of the input.
        assert abs(s1_ratio - 50.0) < 1e-5, "Error: Share 1 must have exactly 50% black pixels"
        assert abs(s2_ratio - 50.0) < 1e-5, "Error: Share 2 must have exactly 50% black pixels"
        print("  [OK] Perfect noise distribution verified (exactly 50.00% black pixels).")
        
        # 3. Run VCS Decryption
        print("[TEST 3] Running VCS Decryption (np.minimum transparency overlay)...")
        dec = vcs_decrypt(s1, s2)
        dec_arr = np.array(dec)
        
        # Verify that the black square was reconstructed
        # Black pixel in original (15:35, 15:35) -> 2x2 subpixels are opposite -> all 4 subpixels are black (0).
        # Thus, dec_arr[30:70, 30:70] must be completely black.
        reconstructed_black_block = dec_arr[30:70, 30:70]
        black_pixel_count = np.sum(reconstructed_black_block == 0)
        total_pixels_in_block = reconstructed_black_block.size
        print(f"  - Black secret block: {black_pixel_count} / {total_pixels_in_block} pixels are black")
        assert black_pixel_count == total_pixels_in_block, "Error: Secret black block was not fully reconstructed!"
        
        # White pixel in original (outer) -> 2x2 subpixels are identical -> 2 subpixels are black (0), 2 are white (255).
        # Thus, the background must have exactly 50% black pixels.
        outer_block = dec_arr[0:30, :]
        outer_black_ratio = (np.sum(outer_block == 0) / outer_block.size) * 100.0
        print(f"  - White background block: {outer_black_ratio:.2f}% pixels are black")
        assert abs(outer_black_ratio - 50.0) < 1e-5, "Error: Background was not reconstructed with 50% gray contrast!"
        print("  [OK] Decryption verified (perfect black block recovery & correct contrast).")
        
        # 4. Run XOR OTP tests
        print("[TEST 4] Running XOR One-Time Pad Encryption & Decryption...")
        # Create an RGB image
        img_rgb = Image.new("RGB", (50, 50), (255, 255, 255))
        arr_rgb = np.array(img_rgb)
        arr_rgb[15:35, 15:35] = (255, 0, 0) # red square
        img_rgb = Image.fromarray(arr_rgb)
        
        from vcs.crypto import xor_encrypt, xor_decrypt
        xs1, xs2, xstats = xor_encrypt(img_rgb)
        
        # Verify sizes
        assert xs1.size == (50, 50), "Error: XOR OTP Share 1 must be same size as original (50x50)"
        assert xs2.size == (50, 50), "Error: XOR OTP Share 2 must be same size as original (50x50)"
        print("  [OK] XOR OTP Share sizes verified.")
        
        # Decrypt
        xdec = xor_decrypt(xs1, xs2)
        xdec_arr = np.array(xdec)
        
        # Verify that reconstructed is exactly the same as original
        difference = np.sum(np.abs(arr_rgb.astype(int) - xdec_arr.astype(int)))
        print(f"  - Pixel difference between original and decrypted: {difference}")
        assert difference == 0, "Error: XOR OTP Decryption was not 100% lossless!"
        print("  [OK] XOR OTP Decryption verified (perfect lossless recovery of RGB image).")
        
        print("==================================================")
        print("  ALL AUTOMATED UNIT TESTS PASSED SUCCESSFULLY!")
        print("==================================================")
        sys.exit(0)
    except Exception as e:
        print(f"\n[FAILURE] Automated tests encountered an error:\n{str(e)}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Visual Cryptography Scheme (VCS) Application")
    parser.add_argument(
        "--test", 
        action="store_true", 
        help="Run the automated CLI Unit-Test suite instead of launching the GUI"
    )
    args = parser.parse_args()
    
    if args.test:
        run_tests()
    else:
        # Launch the local Web GUI application
        import uvicorn
        import webbrowser
        import threading

        url = "http://127.0.0.1:8000"
        print(f"Booting Visual Cryptography Suite at {url}...")

        # Setup a timer to open the browser 1 second after starting the server
        def open_browser():
            try:
                webbrowser.open(url)
            except Exception as e:
                print(f"Failed to automatically open browser: {e}")

        threading.Timer(1.0, open_browser).start()

        # Run the FastAPI server
        try:
            uvicorn.run("vcs.web.server:app", host="127.0.0.1", port=8000, log_level="info")
        except KeyboardInterrupt:
            print("\nShutting down server cleanly...")


if __name__ == "__main__":
    main()
