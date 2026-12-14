import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime

from config import CREDENTIALS_FILE, SHEET_NAME, WORKSHEET_NAME, DEFAULT_NEGATIVE

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

# Column positions (1-based)
COL_NUMBER      = 1   # A - Row number
COL_POSITIVE    = 2   # B - Positive prompt
COL_NEGATIVE    = 3   # C - Negative prompt (optional)
COL_STATUS      = 4   # D - Status
COL_OUTPUT_FILE = 5   # E - Output filename
COL_TIMESTAMP   = 6   # F - Done timestamp


def connect():
    """Connect to Google Sheets and return the worksheet."""
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME)
    return sheet.worksheet(WORKSHEET_NAME)


def get_pending_rows(ws) -> list:
    """Return all rows where Status is Pending (or empty)."""
    all_rows = ws.get_all_values()
    pending = []

    for i, row in enumerate(all_rows[1:], start=2):  # skip header row
        # Pad row if short
        while len(row) < 6:
            row.append("")

        status = row[COL_STATUS - 1].strip().lower()
        positive = row[COL_POSITIVE - 1].strip()

        if positive and status in ("", "pending"):
            pending.append({
                "row_index": i,
                "number": row[COL_NUMBER - 1].strip(),
                "positive": positive,
                "negative": row[COL_NEGATIVE - 1].strip() or DEFAULT_NEGATIVE,
            })

    return pending


def update_status(ws, row_index: int, status: str):
    """Update only the Status cell."""
    ws.update_cell(row_index, COL_STATUS, status)


def update_done(ws, row_index: int, output_file: str):
    """Mark a row as Done with output filename and timestamp."""
    ws.update_cell(row_index, COL_STATUS, "Done")
    ws.update_cell(row_index, COL_OUTPUT_FILE, output_file)
    ws.update_cell(row_index, COL_TIMESTAMP, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


def update_error(ws, row_index: int, error_msg: str):
    """Mark a row as Error."""
    ws.update_cell(row_index, COL_STATUS, f"Error: {error_msg[:80]}")
    ws.update_cell(row_index, COL_TIMESTAMP, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
