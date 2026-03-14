from fastapi import APIRouter, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
import os
from config import settings
from app.models import Card, AccessLog

from openpyxl import Workbook
from io import BytesIO
from datetime import datetime

router = APIRouter()

@router.get("/get-template", tags=["DOCS"])
async def get_template():
    file_path = settings.template  # Path to your template file
    return FileResponse(file_path, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", filename="template.xlsx")


@router.post("/upload-data", tags=["DOCS"])
async def upload_data_file(file : UploadFile = File(...)):

    file_path = settings.data_file
    
    with open(file_path, "wb") as f:
        f.write(await file.read())

    return {"message": "File uploaded successfully!", "file_name": file.filename}


@router.get("/download-data", tags=["DOCS"])
async def download_card_data_file():
    # Fetch all cards
    cards = await Card.all()

    # Create a new Excel workbook and sheet
    wb = Workbook()
    ws = wb.active
    ws.title = "Cards"

    # Define headers (columns)
    headers = [
        "ID", "UID", "Serial", "Type", "Active", "Holder",
        "State", "Last Scan", "Scans", "Color", "Animation"
    ]
    ws.append(headers)

    # Fill rows with card data
    for card in cards:
        ws.append([
            card.id,
            card.uid,
            card.serial or "",
            card.type,
            card.active,
            card.holder or "",
            card.state or "",
            card.last_scan.strftime("%Y-%m-%d %H:%M:%S") if card.last_scan else "",
            card.scans,
            card.color or "",
            card.animation or ""
        ])

    # Save workbook to in-memory bytes buffer
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    # Return as FileResponse
    filename = f"cards_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )



@router.get("/download-activities", tags=["DOCS"])
async def download_activity_data_file():
    # Fetch all cards
    cards = await AccessLog.all()

    # Create a new Excel workbook and sheet
    wb = Workbook()
    ws = wb.active
    ws.title = "Activities"

    # Define headers (columns)
    headers = [
        "ID", "UID", "Serial", "Type", "Active", "Holder",
    ]
    ws.append(headers)

    # Fill rows with card data
    for card in cards:
        ws.append([
            card.id,
            card.uid,
            card.serial or "",
            card.type,
            card.active,
            card.holder or "",
            card.state or "",
            card.last_scan.strftime("%Y-%m-%d %H:%M:%S") if card.last_scan else "",
            card.scans,
            card.color or "",
            card.animation or ""
        ])

    # Save workbook to in-memory bytes buffer
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    # Return as FileResponse
    filename = f"cards_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )