import json
import time
import uuid
import os
import urllib.request
import urllib.parse
import urllib.error

from config import COMFYUI_URL, GENERATION_TIMEOUT


def check_connection():
    """Check if ComfyUI is running."""
    try:
        urllib.request.urlopen(f"{COMFYUI_URL}/system_stats", timeout=5)
        return True
    except Exception:
        return False


def queue_prompt(workflow: dict) -> str:
    """Submit a workflow to ComfyUI and return the prompt_id."""
    payload = json.dumps({
        "prompt": workflow,
        "client_id": str(uuid.uuid4())
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{COMFYUI_URL}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    return result["prompt_id"]


def wait_for_completion(prompt_id: str) -> dict:
    """Poll ComfyUI history until the job is done. Returns output dict."""
    start = time.time()
    while time.time() - start < GENERATION_TIMEOUT:
        try:
            with urllib.request.urlopen(f"{COMFYUI_URL}/history/{prompt_id}") as resp:
                history = json.loads(resp.read())
            if prompt_id in history:
                job = history[prompt_id]
                status_str = job.get("status", {}).get("status_str", "")
                if status_str == "error":
                    raise RuntimeError("ComfyUI job failed. Check ComfyUI for details.")
                if status_str == "success":
                    return job.get("outputs", {})
        except urllib.error.URLError:
            pass
        time.sleep(3)
    raise TimeoutError(f"Job {prompt_id} timed out after {GENERATION_TIMEOUT}s")


def get_output_images(outputs: dict) -> list:
    """Extract list of image info dicts from ComfyUI outputs."""
    images = []
    for node_output in outputs.values():
        for img in node_output.get("images", []):
            images.append(img)
    return images


def download_image(img_info: dict, save_path: str):
    """Download an image from ComfyUI output and save to disk."""
    params = urllib.parse.urlencode({
        "filename": img_info["filename"],
        "subfolder": img_info.get("subfolder", ""),
        "type": img_info.get("type", "output")
    })
    url = f"{COMFYUI_URL}/view?{params}"
    with urllib.request.urlopen(url) as resp:
        with open(save_path, "wb") as f:
            f.write(resp.read())


def upload_image(image_path: str) -> str:
    """Upload a local image to ComfyUI's input folder. Returns the filename ComfyUI uses."""
    boundary = "----Boundary" + uuid.uuid4().hex
    filename = os.path.basename(image_path)
    ext = os.path.splitext(filename)[1].lower()
    mime = "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"

    with open(image_path, "rb") as f:
        file_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="image"; filename="{filename}"\r\n'
        f"Content-Type: {mime}\r\n\r\n"
    ).encode() + file_data + f"\r\n--{boundary}--\r\n".encode()

    req = urllib.request.Request(
        f"{COMFYUI_URL}/upload/image",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
    )
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    return result["name"]
