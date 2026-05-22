import numpy as np
from PIL import Image

def vcs_encrypt(pil_img: Image.Image) -> tuple[Image.Image, Image.Image, dict]:
    """
    Encrypts a secret image into two shares using Naor-Shamir 2-out-of-2 VCS.
    It converts the image to grayscale and binarizes it.
    Each pixel is expanded to a 2x2 subpixel block.
    
    Returns:
        share1_img (Image.Image): Lossless PNG share 1 (L mode)
        share2_img (Image.Image): Lossless PNG share 2 (L mode)
        stats (dict): Encryption stats including original size, share size, noise ratios.
    """
    # 1. Convert to grayscale
    img_gray = pil_img.convert('L')
    w, h = img_gray.size
    
    # 2. Thresholding to create binary image (0 = Black, 255 = White)
    arr = np.array(img_gray)
    is_black = (arr < 128)
    
    # 3. Random bits for pattern selection (0 for Pattern 1, 1 for Pattern 2)
    rand_bit = np.random.randint(0, 2, size=(h, w), dtype=np.uint8)
    
    # 4. Initialize share arrays (size 2H x 2W)
    s1 = np.zeros((2 * h, 2 * w), dtype=np.uint8)
    s2 = np.zeros((2 * h, 2 * w), dtype=np.uint8)
    
    # Define Share 1 subpixels (Pattern 1 is diagonal, Pattern 2 is anti-diagonal)
    # We assign s1_top_left based on rand_bit:
    # 0 -> 0 (diagonal)
    # 1 -> 255 (anti-diagonal)
    s1_top_left = rand_bit * 255
    
    s1[0::2, 0::2] = s1_top_left       # Top-Left
    s1[1::2, 1::2] = s1_top_left       # Bottom-Right
    s1[0::2, 1::2] = 255 - s1_top_left # Top-Right
    s1[1::2, 0::2] = 255 - s1_top_left # Bottom-Left
    
    # Define Share 2 subpixels
    # If pixel is black (is_black), Share 2 gets opposite pattern (255 - s1_top_left)
    # If pixel is white (not is_black), Share 2 gets same pattern (s1_top_left)
    s2_top_left = np.where(is_black, 255 - s1_top_left, s1_top_left)
    
    s2[0::2, 0::2] = s2_top_left       # Top-Left
    s2[1::2, 1::2] = s2_top_left       # Bottom-Right
    s2[0::2, 1::2] = 255 - s2_top_left # Top-Right
    s2[1::2, 0::2] = 255 - s2_top_left # Bottom-Left
    
    # 5. Convert back to PIL images
    share1_img = Image.fromarray(s1, mode='L')
    share2_img = Image.fromarray(s2, mode='L')
    
    # 6. Calculate statistics
    s1_black_pixels = np.sum(s1 == 0)
    s2_black_pixels = np.sum(s2 == 0)
    s1_ratio = (s1_black_pixels / s1.size) * 100.0
    s2_ratio = (s2_black_pixels / s2.size) * 100.0
    
    stats = {
        'orig_width': w,
        'orig_height': h,
        'share_width': 2 * w,
        'share_height': 2 * h,
        's1_black_ratio': s1_ratio,
        's2_black_ratio': s2_ratio,
    }
    
    return share1_img, share2_img, stats

def vcs_decrypt(share1_img: Image.Image, share2_img: Image.Image, enhance: bool = False) -> Image.Image:
    """
    Decrypts the secret image by overlaying Share 1 and Share 2.
    It simulates physical overlaying using np.minimum.
    If the shares have different sizes, share 2 is resized to match share 1.
    If enhance is True, performs block-based contrast enhancement to recover
    a clean white background.
    """
    s1_gray = share1_img.convert('L')
    s2_gray = share2_img.convert('L')
    
    if s1_gray.size != s2_gray.size:
        s2_gray = s2_gray.resize(s1_gray.size, Image.Resampling.NEAREST)
        
    s1_arr = np.array(s1_gray)
    s2_arr = np.array(s2_gray)
    
    # Simulate transparency overlay: black if either is black (minimum value)
    dec_arr = np.minimum(s1_arr, s2_arr)
    
    if enhance:
        h, w = dec_arr.shape
        # To avoid division by zero/indexing issues, ensure size is even
        h_even = h - (h % 2)
        w_even = w - (w % 2)
        
        # Calculate sum of black pixels in each 2x2 block
        # 0 = Black, 255 = White
        is_black_sub = (dec_arr[:h_even, :w_even] == 0).astype(int)
        
        block_sum = (
            is_black_sub[0::2, 0::2] +
            is_black_sub[0::2, 1::2] +
            is_black_sub[1::2, 0::2] +
            is_black_sub[1::2, 1::2]
        )
        
        # Threshold: In 2-out-of-2 VCS:
        # A white pixel block has exactly 2 black subpixels (block_sum == 2).
        # A black pixel block has exactly 4 black subpixels (block_sum == 4).
        # We mark it black if block_sum > 2, otherwise white.
        is_black_pixel = (block_sum > 2)
        
        # Expand back to match the 2x size of shares
        enhanced_arr = np.zeros((h_even, w_even), dtype=np.uint8)
        val = np.where(is_black_pixel, 0, 255)
        
        enhanced_arr[0::2, 0::2] = val
        enhanced_arr[0::2, 1::2] = val
        enhanced_arr[1::2, 0::2] = val
        enhanced_arr[1::2, 1::2] = val
        
        return Image.fromarray(enhanced_arr, mode='L')
        
    return Image.fromarray(dec_arr, mode='L')

def xor_encrypt(pil_img: Image.Image) -> tuple[Image.Image, Image.Image, dict]:
    """
    Encrypts a secret image using a true XOR One-Time Pad (OTP) cipher.
    This scheme is information-theoretically secure and works on full color (RGB) 
    or grayscale (L) images without loss of quality.
    
    Returns:
        share1_img (Image.Image): Lossless PNG random key share
        share2_img (Image.Image): Lossless PNG ciphertext share
        stats (dict): Stats about the encryption run.
    """
    mode = pil_img.mode
    if mode not in ('L', 'RGB'):
        pil_img = pil_img.convert('RGB')
        mode = 'RGB'
        
    img_arr = np.array(pil_img)
    shape = img_arr.shape
    
    # Generate true random key bytes matching the image size and shape
    key_arr = np.random.randint(0, 256, size=shape, dtype=np.uint8)
    
    # Perform bitwise XOR to encrypt
    cipher_arr = np.bitwise_xor(img_arr, key_arr)
    
    share1_img = Image.fromarray(key_arr, mode=mode)
    share2_img = Image.fromarray(cipher_arr, mode=mode)
    
    s1_black_ratio = float(np.sum(key_arr < 128) / key_arr.size) * 100.0
    s2_black_ratio = float(np.sum(cipher_arr < 128) / cipher_arr.size) * 100.0
    
    stats = {
        'orig_width': pil_img.width,
        'orig_height': pil_img.height,
        'share_width': pil_img.width,
        'share_height': pil_img.height,
        's1_black_ratio': s1_black_ratio,
        's2_black_ratio': s2_black_ratio,
    }
    
    return share1_img, share2_img, stats

def xor_decrypt(share1_img: Image.Image, share2_img: Image.Image) -> Image.Image:
    """
    Decrypts the secret image by bitwise XORing Share 1 (Key) and Share 2 (Cipher).
    """
    mode = share1_img.mode
    s1_arr = np.array(share1_img)
    s2_gray = share2_img.convert(mode)
    
    if share1_img.size != share2_img.size:
        s2_gray = s2_gray.resize(share1_img.size, Image.Resampling.NEAREST)
        
    s2_arr = np.array(s2_gray)
    
    # Ensure they have identical shapes
    if s1_arr.shape != s2_arr.shape:
        if len(s1_arr.shape) == 3 and len(s2_arr.shape) == 2:
            s2_arr = np.stack([s2_arr] * 3, axis=-1)
        elif len(s1_arr.shape) == 2 and len(s2_arr.shape) == 3:
            s1_arr = np.stack([s1_arr] * 3, axis=-1)
            
    plain_arr = np.bitwise_xor(s1_arr, s2_arr)
    return Image.fromarray(plain_arr, mode=mode)


