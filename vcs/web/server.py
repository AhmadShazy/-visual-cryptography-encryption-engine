import os
import base64
import io
from PIL import Image
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from vcs.crypto import vcs_encrypt, vcs_decrypt, xor_encrypt, xor_decrypt

app = FastAPI(title="Visual Cryptography System API")

# Mount the static assets directory
static_dir = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir, exist_ok=True)

# Helper function to convert data URL to PIL Image
def data_url_to_image(data_url: str) -> Image.Image:
    if "," in data_url:
        _, base64_str = data_url.split(",", 1)
    else:
        base64_str = data_url
    image_data = base64.b64decode(base64_str)
    return Image.open(io.BytesIO(image_data))

# Helper function to convert PIL Image to base64 data URL
def image_to_data_url(img: Image.Image, format: str = "PNG") -> str:
    buffered = io.BytesIO()
    img.save(buffered, format=format)
    base64_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{base64_str}"

# Models for API requests
class EncryptRequest(BaseModel):
    image: str
    cipher: str = "vcs"

class DecryptRequest(BaseModel):
    share1: str
    share2: str
    cipher: str = "vcs"
    enhance: bool = False

class SaveRequest(BaseModel):
    share1: str
    share2: str

class OpenFolderRequest(BaseModel):
    folder_path: str

# Helper to find the next run directory in "Encrypted Images"
def get_next_run_dir() -> str:
    base_dir = os.path.abspath(os.path.join(os.getcwd(), "Encrypted Images"))
    if not os.path.exists(base_dir):
        os.makedirs(base_dir, exist_ok=True)
        
    x = 1
    while True:
        run_dir = os.path.join(base_dir, f"run_{x}_encryption")
        if not os.path.exists(run_dir):
            return run_dir
        x += 1

@app.post("/api/encrypt")
def encrypt_endpoint(payload: EncryptRequest):
    try:
        img = data_url_to_image(payload.image)
        if payload.cipher == "xor":
            share1_img, share2_img, stats = xor_encrypt(img)
        else:
            share1_img, share2_img, stats = vcs_encrypt(img)
        
        share1_url = image_to_data_url(share1_img)
        share2_url = image_to_data_url(share2_img)
        
        return {
            "success": True,
            "share1": share1_url,
            "share2": share2_url,
            "stats": stats
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/save")
def save_endpoint(payload: SaveRequest):
    try:
        share1_img = data_url_to_image(payload.share1)
        share2_img = data_url_to_image(payload.share2)
        
        run_dir = get_next_run_dir()
        os.makedirs(run_dir, exist_ok=True)
        
        p1_path = os.path.join(run_dir, "part1.png")
        p2_path = os.path.join(run_dir, "part2.png")
        
        share1_img.save(p1_path, "PNG")
        share2_img.save(p2_path, "PNG")
        
        return {
            "success": True,
            "folder_path": run_dir,
            "relative_path": os.path.relpath(run_dir)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/open-folder")
def open_folder_endpoint(payload: OpenFolderRequest):
    try:
        folder_path = payload.folder_path
        if not os.path.exists(folder_path):
            return {"success": False, "error": f"Folder {folder_path} does not exist"}
        
        try:
            os.startfile(folder_path)
        except AttributeError:
            import subprocess
            if os.name == 'posix':
                subprocess.call(["open", folder_path])
            else:
                subprocess.call(["xdg-open", folder_path])
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/api/decrypt")
def decrypt_endpoint(payload: DecryptRequest):
    try:
        share1_img = data_url_to_image(payload.share1)
        share2_img = data_url_to_image(payload.share2)
        
        has_mismatch = (share1_img.size != share2_img.size)
        if payload.cipher == "xor":
            decrypted_img = xor_decrypt(share1_img, share2_img)
        else:
            decrypted_img = vcs_decrypt(share1_img, share2_img, enhance=payload.enhance)
        decrypted_url = image_to_data_url(decrypted_img)
        
        return {
            "success": True,
            "secret": decrypted_url,
            "has_mismatch": has_mismatch
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/")
def read_root():
    return FileResponse(os.path.join(static_dir, "index.html"))

# Mount static files at /static
app.mount("/static", StaticFiles(directory=static_dir), name="static")
