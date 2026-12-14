import json
import random
import os

from comfyui_api import queue_prompt, wait_for_completion, get_output_images, download_image, upload_image
from config import OUTPUT_FOLDER

WORKFLOWS_DIR = "workflows"


def load_workflow(name: str) -> dict:
    path = os.path.join(WORKFLOWS_DIR, f"{name}_api.json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def run_txt2img(positive: str, negative: str, row_number: str) -> str:
    """
    Run txt2img workflow.
    Node "6"  -> positive prompt (CLIPTextEncode)
    Node "7"  -> negative prompt (CLIPTextEncode)
    Node "3"  -> main KSampler seed
    Node "93" -> SaveImage (final output)
    """
    workflow = load_workflow("txt2img")

    workflow["6"]["inputs"]["text"] = positive
    workflow["7"]["inputs"]["text"] = negative
    workflow["3"]["inputs"]["seed"] = random.randint(1, 999_999_999_999_999)

    print(f"  [txt2img] Submitting to ComfyUI...")
    prompt_id = queue_prompt(workflow)
    print(f"  [txt2img] Job ID: {prompt_id} — waiting...")

    outputs = wait_for_completion(prompt_id)
    images = get_output_images(outputs)

    if not images:
        raise RuntimeError("txt2img completed but no output images found.")

    # Node 93 is SaveImage — grab its output
    saved = outputs.get("93", {}).get("images", [])
    img_info = saved[0] if saved else images[0]

    safe_name = f"row{row_number}_txt2img_{img_info['filename']}"
    save_path = os.path.join(OUTPUT_FOLDER, safe_name)
    download_image(img_info, save_path)
    print(f"  [txt2img] Saved: {save_path}")
    return save_path


def run_face_detailer(input_image_path: str, row_number: str) -> str:
    """
    Run img2img face detailer workflow.
    Node "1"   -> LoadImage (set to uploaded image filename)
    Node "115" -> Seed (PrimitiveInt — randomized)
    Node "123" -> SaveImage (final output)
    """
    workflow = load_workflow("img2img")

    print(f"  [img2img] Uploading image to ComfyUI...")
    uploaded_name = upload_image(input_image_path)

    workflow["1"]["inputs"]["image"] = uploaded_name
    workflow["115"]["inputs"]["value"] = random.randint(1, 999_999_999_999_999)

    print(f"  [img2img] Submitting face detailer to ComfyUI...")
    prompt_id = queue_prompt(workflow)
    print(f"  [img2img] Job ID: {prompt_id} — waiting...")

    outputs = wait_for_completion(prompt_id)
    images = get_output_images(outputs)

    if not images:
        raise RuntimeError("img2img completed but no output images found.")

    # Node 123 is SaveImage — grab its output
    saved = outputs.get("123", {}).get("images", [])
    img_info = saved[0] if saved else images[0]

    safe_name = f"row{row_number}_final_{img_info['filename']}"
    save_path = os.path.join(OUTPUT_FOLDER, safe_name)
    download_image(img_info, save_path)
    print(f"  [img2img] Saved: {save_path}")
    return save_path
