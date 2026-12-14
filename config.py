# ─────────────────────────────────────────────
#  CONFIG — edit these settings before running
# ─────────────────────────────────────────────

# ComfyUI URL (Pinokio runs on localhost:8188 by default)
COMFYUI_URL = "http://127.0.0.1:8188"

# Google credentials file (put your service_account.json here)
CREDENTIALS_FILE = "credentials/service_account.json"

# Google Sheet name (exact name as it appears in Google Drive)
SHEET_NAME = "ComfyUI Batch Factory"

# Worksheet tab name inside the sheet
WORKSHEET_NAME = "Prompts"

# Folder to save final output images
OUTPUT_FOLDER = "Output"

# Default negative prompt (used if the row leaves negative prompt empty)
DEFAULT_NEGATIVE = (
    "extra fingers, distorted face, bad anatomy, unrealistic proportions, "
    "blurry, low resolution, overexposed, plastic skin"
)

# How long to wait for each image to generate (seconds)
GENERATION_TIMEOUT = 600

# Run img2img face detailer after txt2img? (True = full pipeline, False = txt2img only)
RUN_FACE_DETAILER = True
