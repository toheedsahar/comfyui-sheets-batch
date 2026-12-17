# ComfyUI Batch Factory

Automate ComfyUI image generation from a Google Sheet. Add your prompts, run the script, images generate and save automatically.

## Features

- Read prompts from Google Sheets automatically
- Generate images using your ComfyUI txt2img workflow
- Run face detailer (img2img) on each result automatically
- Save final images to local Output folder
- Update sheet with status (Running / Done / Error) in real time
- Batch process unlimited rows with one click

## How It Works

```
Google Sheet (prompts) → run.bat → ComfyUI API → Output folder
```

## Requirements

- Windows PC
- Python 3.10+
- ComfyUI running via Pinokio
- Google Cloud service account

## Setup

**1. Install dependencies**
```
install.bat
```

**2. Add Google credentials**

Place your `service_account.json` inside the `credentials/` folder.

**3. Create Google Sheet**

Create a sheet named `ComfyUI Batch Factory` with tab `Prompts` and these columns:

| # | Positive Prompt | Negative Prompt | Status | Output File | Timestamp |

Share the sheet with your service account `client_email`.

**4. Configure**

Open `config.py` and update `SHEET_NAME` if needed.

## Usage

1. Open Pinokio → start ComfyUI
2. Add prompts to Google Sheet → set Status = `Pending`
3. Double-click `run.bat`
4. Images saved to `Output/` folder

## Project Structure

```
comfyui-sheets-batch/
├── main.py              # Main script
├── comfyui_api.py       # ComfyUI API connection
├── sheets_handler.py    # Google Sheets read/write
├── workflow_runner.py   # Workflow execution
├── config.py            # Settings
├── install.bat          # One-time installer
├── run.bat              # Run the automation
├── workflows/           # ComfyUI API-format workflows
├── credentials/         # Google service account JSON
└── Output/              # Generated images saved here
```

## Tests

```
pip install pytest -r requirements.txt
python -m pytest -q
```

The tests run the real workflow code against a small fake ComfyUI server (no GPU, no Google account needed). They check the prompts reach the right workflow nodes, files are saved with the right names, and error messages from ComfyUI are readable. They run on every push.

## Config Options

| Setting | Default | Description |
|---------|---------|-------------|
| `COMFYUI_URL` | `http://127.0.0.1:8188` | ComfyUI local address |
| `SHEET_NAME` | `ComfyUI Batch Factory` | Google Sheet name |
| `RUN_FACE_DETAILER` | `True` | Run img2img face enhancement |
| `GENERATION_TIMEOUT` | `600` | Max seconds per image |
