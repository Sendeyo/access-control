from fastapi import APIRouter, Request, WebSocket, WebSocketDisconnect
import json
import socket
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from app.models import Card, AccessLog
from app.helper import get_external_ip, get_local_ip

from app.device_manager import get_operation_mode


current_battery = 18

router = APIRouter()


templates = Jinja2Templates(directory="templates")


CONFIG_PATH = "app/config.json"

@router.get("/config")
async def config_page():
    return await FileResponse("static/config_editor.html")

@router.get("/api/config")
async def get_config():
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)

@router.post("/api/config")
async def save_config(request: Request): 
    data = await request.json()
    with open(CONFIG_PATH, "w") as f:
        json.dump(data, f, indent=2)
    return JSONResponse({"status": "ok"})

@router.get("/", response_class=HTMLResponse, tags=["UI"])
async def home(request: Request):
    initial_battery = current_battery
    return templates.TemplateResponse("index.html", {
        "request": request,
        "initial_battery": initial_battery,
        "operation_mode": get_operation_mode(),
        "tab" : "Dashboard",
        "title": "Acess - Dashboard",
        "message": ""
    })


@router.get("/u/configs", response_class=HTMLResponse, tags=["UI"])
async def home(request: Request):
    hostname = socket.gethostname()
    ip_address = get_local_ip()
    ex_ip_address = await get_external_ip()

    return templates.TemplateResponse("configs.html", {
        "request": request,
        "tab" : "Configs",
        "device": hostname,
        "localip":ip_address,
        "externalip":ex_ip_address,
        "title": "Acess - Configs",
        "message": ""
    })


@router.get("/u/cards", response_class=HTMLResponse, tags=["UI"])
async def home(request: Request):
    cards = await Card.all()

    return templates.TemplateResponse("cards.html", {
        "request": request,
        "tab" : "Cards",
        "cards" : cards,
        "title": "Acess - Cards",
        "message": ""
    })


@router.get("/u/activities", response_class=HTMLResponse, tags=["UI"])
async def home(request: Request):
    activities = await AccessLog.all()

    return templates.TemplateResponse("Activities.html", {
        "request": request,
        "tab" : "Activities",
        "activities" : activities,
        "title": "Acess - Activities",
        "message": ""
    })
