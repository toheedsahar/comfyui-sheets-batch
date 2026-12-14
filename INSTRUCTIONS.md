# ComfyUI Batch Factory — Setup Guide

Automate your image generation. Add prompts to Google Sheet, click run, images appear in your Output folder.

---

## STEP 1 — Create Google Service Account (one time only)

This lets the script read and write your Google Sheet automatically.

1. Go to: https://console.cloud.google.com
2. Click **"Select a project"** at the top → **"New Project"** → name it anything → **Create**
3. In the left menu go to **APIs & Services → Library**
4. Search **"Google Sheets API"** → click it → click **Enable**
5. Search **"Google Drive API"** → click it → click **Enable**
6. Go to **APIs & Services → Credentials**
7. Click **"+ Create Credentials"** → choose **"Service account"**
8. Give it any name → click **Done**
9. Click on the service account you just created → go to **Keys** tab
10. Click **"Add Key" → "Create new key" → JSON** → click **Create**
11. A `.json` file will download automatically — **rename it to `service_account.json`**
12. Place it inside the `credentials` folder of this project:

```
comfyui-sheets-batch/
    credentials/
        service_account.json   <-- here
```

---

## STEP 2 — Create Google Sheet

1. Go to https://sheets.google.com → create a new spreadsheet
2. Name it exactly: **`ComfyUI Batch Factory`**
3. Rename the bottom tab to: **`Prompts`**
4. Add these headers in Row 1:

| A | B | C | D | E | F |
|---|---|---|---|---|---|
| # | Positive Prompt | Negative Prompt | Status | Output File | Timestamp |

5. Open your `service_account.json` file → find the **`client_email`** field → copy that email address
6. In your Google Sheet click **Share** → paste that email → set to **Editor** → click **Send**

---

## STEP 3 — Install (one time only)

Double-click **`install.bat`** — wait until it finishes. You will see "Successfully installed" messages.

---

## STEP 4 — Update Config

Open **`config.py`** in Notepad and make sure this line matches your sheet name exactly:

```
SHEET_NAME = "ComfyUI Batch Factory"
```

---

## HOW TO USE (every time)

1. Open **Pinokio** → start **ComfyUI** → wait until it shows "Running"
2. Open your Google Sheet → add prompts → set **Status = `Pending`** for each row you want
3. Double-click **`run.bat`**
4. Watch the window — it shows progress in real time
5. When done, your images are in the **`Output`** folder

---

## GOOGLE SHEET COLUMNS EXPLAINED

| Column | What to put |
|--------|-------------|
| A — # | Just a number: 1, 2, 3... |
| B — Positive Prompt | Your image description (main prompt) |
| C — Negative Prompt | What to avoid. Leave empty to use default. |
| D — Status | Type `Pending` to queue. Script updates this automatically. |
| E — Output File | Leave empty. Script fills this. |
| F — Timestamp | Leave empty. Script fills this. |

**Example row:**
```
1 | (tiana:1.0), IGMODEL, wearing red dress, standing near window... | | Pending | |
```

---

## STATUS MEANINGS

| Status | Meaning |
|--------|---------|
| Pending | Ready — will be generated on next run |
| Running | Currently generating |
| Done | Finished — image is in Output folder |
| Error: ... | Something went wrong — message shows why |

To re-run a failed row — change Status back to `Pending`.

---

## COMMON ISSUES & FIXES

**"Cannot connect to ComfyUI"**
→ Open Pinokio and start ComfyUI first. Wait until it fully loads.

**"credentials/service_account.json not found"**
→ Put your `service_account.json` inside the `credentials` folder.

**"Google Sheet connection failed"**
→ Make sure you shared the sheet with the `client_email` from your service account JSON.
→ Make sure the sheet is named exactly `ComfyUI Batch Factory`.

**"No pending rows found"**
→ Make sure Status column says `Pending` (capital P).
