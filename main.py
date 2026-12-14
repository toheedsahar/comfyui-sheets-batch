import sys
import os

sys.stdout.reconfigure(encoding="utf-8")

from rich.console import Console
from rich.panel import Panel

from comfyui_api import check_connection
from sheets_handler import connect, get_pending_rows, update_status, update_done, update_error
from workflow_runner import run_txt2img, run_face_detailer
from config import OUTPUT_FOLDER, RUN_FACE_DETAILER

console = Console(force_terminal=True)

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


def main():
    console.print(Panel("[bold cyan]ComfyUI Batch Factory[/bold cyan]", expand=False))

    # Check ComfyUI is running
    console.print("[yellow]Checking ComfyUI connection...[/yellow]")
    if not check_connection():
        console.print("[red][ERROR] Cannot connect to ComfyUI at localhost:8188[/red]")
        console.print("[red]Please open Pinokio and start ComfyUI first, then run again.[/red]")
        input("\nPress Enter to exit...")
        return

    console.print("[green][OK] ComfyUI is running[/green]")

    # Connect to Google Sheet
    console.print("[yellow]Connecting to Google Sheet...[/yellow]")
    try:
        ws = connect()
    except FileNotFoundError:
        console.print("[red][ERROR] credentials/service_account.json not found.[/red]")
        console.print("[red]Please put your Google service account file in the credentials/ folder.[/red]")
        input("\nPress Enter to exit...")
        return
    except Exception as e:
        console.print(f"[red][ERROR] Google Sheet connection failed: {e}[/red]")
        input("\nPress Enter to exit...")
        return

    console.print("[green][OK] Connected to Google Sheet[/green]")

    # Get pending rows
    rows = get_pending_rows(ws)
    if not rows:
        console.print("[yellow]No pending rows found. Add prompts to the sheet and set Status = Pending.[/yellow]")
        input("\nPress Enter to exit...")
        return

    console.print(f"[cyan]Found {len(rows)} pending prompt(s). Starting batch...[/cyan]\n")

    success = 0
    failed = 0

    for row in rows:
        row_num = row.get("number") or str(row["row_index"])
        console.print(f"[bold]--- Prompt #{row_num} (Sheet row {row['row_index']}) ---[/bold]")
        console.print(f"  {row['positive'][:100]}...")

        try:
            update_status(ws, row["row_index"], "Running")

            # Step 1: Generate base image (txt2img)
            txt2img_path = run_txt2img(row["positive"], row["negative"], row_num)

            # Step 2: Enhance face (img2img face detailer)
            if RUN_FACE_DETAILER:
                final_path = run_face_detailer(txt2img_path, row_num)
            else:
                final_path = txt2img_path

            output_filename = os.path.basename(final_path)
            update_done(ws, row["row_index"], output_filename)
            console.print(f"  [green][OK] Done -> {output_filename}[/green]\n")
            success += 1

        except Exception as e:
            console.print(f"  [red][ERROR] Failed: {e}[/red]\n")
            update_error(ws, row["row_index"], str(e))
            failed += 1

    console.print(Panel(
        f"[green]Completed: {success}[/green]   [red]Failed: {failed}[/red]\n"
        f"Images saved to: {os.path.abspath(OUTPUT_FOLDER)}",
        title="Batch Complete"
    ))
    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
