# Visual Cryptography Suite (VCS) & Multi-Cipher Engine

A state-of-the-art web-based cryptography application featuring a clean, responsive glassmorphic UI. This suite implements both the classic Naor-Shamir 2-out-of-2 Visual Cryptography Scheme (VCS) and an information-theoretically secure XOR One-Time Pad (OTP) cipher.

## Features

- **Modern Glassmorphic UI**: Beautiful, lightweight frontend SPA styled with custom CSS gradients, modern typography (Outfit), and full responsive layouts.
- **Naor-Shamir 2-out-of-2 Visual Cryptography (VCS)**:
  - Encryption binarizes and expands any input image by 2x.
  - Shares are generated such that individual shares contain 50.00% black pixels, representing perfect statistical noise.
  - Decryption is mathematically simulated via pixel-wise `np.minimum` (representing physical transparency stacking).
- **XOR One-Time Pad (OTP)**:
  - Generates mathematically unbreakable random-key shares of the exact same dimensions.
  - Supports **full RGB color and detailed grayscale images** with **100% lossless recovery** and zero artifacting.
- **Dynamic Contrast Enhancement**: Removes the classic 50% speckled gray background noise from Naor-Shamir decryption overlays, restoring clear white background pixels.
- **Automatic Output Auto-Indexing**: Automatically saves generated share pairs to sequential folders (`Encrypted Images/run_x_encryption/part1.png` and `part2.png`) inside the project workspace.
- **One-Click Folder Opening**: Open the auto-indexed run folders directly from your browser.
- **Interactive Educational Section**: Read the mathematical details and check the source code right inside the application's "How It Works" tab.

---

## Directory Structure

```
IS_LAB_PROJECT_FINAL/
├── main.py                     # Entrypoint (automated browser launcher & FastAPI runner)
├── README.md                   # Project documentation
├── Encrypted Images/           # Auto-indexed run output directories
└── vcs/                        # Main Application Module
    ├── __init__.py
    ├── crypto.py               # Core NumPy cryptographic operations
    └── web/                    # FastAPI web server and static assets
        ├── server.py           # API route controllers
        └── static/             # Single Page Application assets
            ├── index.html      # UI structure (Tabs, Uploads, Decrypt viewport)
            ├── style.css       # Visual styles, animations, and typography
            └── app.js          # DOM events, state management, and fetch calls
```

---

## Getting Started

### Prerequisites

You need Python 3.8+ installed on your system. Install the required Python packages:

```bash
pip install fastapi uvicorn pillow numpy
```

### Running the Application

To start the application, run:

```bash
python main.py
```

This will:
1. Launch the FastAPI server locally at `http://127.0.0.1:8000`.
2. Automatically open the suite in your default web browser.

### Running CLI Automated Tests

To run the automated test suite that verifies the mathematical correctness of both the VCS and XOR OTP cryptographic engines, run:

```bash
python main.py --test
```

---

## Cryptographic Overview

### 1. Naor-Shamir 2-out-of-2 VCS
In this scheme, each pixel from the secret image is expanded into a $2 \times 2$ block of subpixels in both Share 1 and Share 2.
- A **white pixel** is shared by choosing identical $2 \times 2$ blocks in both shares. When overlayed, the block contains exactly 2 black subpixels (50% gray).
- A **black pixel** is shared by choosing complementary $2 \times 2$ blocks in both shares. When overlayed, the block contains exactly 4 black subpixels (100% black).

The human visual system automatically averages the subpixel density, allowing the viewer to decode the secret image without any computational device.

### 2. XOR One-Time Pad (OTP)
For an RGB image, a key array of random bytes $K$ is generated with the same shape as the image $I$. The cipher share $C$ is computed as:
$$C = I \oplus K$$
Both shares (the key $K$ and the cipher $C$) appear as static noise. Decryption is computed via:
$$I = C \oplus K$$
This offers perfect information-theoretic security, ensuring that no information about the secret image can be obtained from either share individually.

---

## License

This project is open-source and available under the MIT License.
