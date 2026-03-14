from fastapi import FastAPI, Request, Path, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.responses import HTMLResponse, StreamingResponse

from fastapi.staticfiles import StaticFiles


from app.device_manager import get_operation_mode, default_configs, get_configs

import asyncio
import datetime
import json
import socket
import httpx

from config import configs, settings, mqtts
from fastapi_mqtt import FastMQTT, MQTTConfig
from contextlib import asynccontextmanager
from database import init_db
from app.routes import logs, cards, devices, docs, ui_routes
from app.models import Card
from icecream import ic
from collections import deque
from typing import Any, Dict

last_card = []
event_queue = deque(maxlen=100)  # Stores last 100 events
event_available = asyncio.Event()  # Signals new events
current_battery = 22  # Default battery level


from app.schemas import TapRequest

from actions import check_access, check_device, check_card, create_access_log
from xl import populate_database, clean_database, generate_report

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from app.auth.session import get_session, clear_session, set_session


# Configuration for the MQTT brokerAdd commentMore actions
mqtt_config = MQTTConfig(broker=mqtts.address, port=mqtts.port, username=mqtts.username, password=mqtts.password)
fast_mqtt = FastMQTT(config=mqtt_config)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await fast_mqtt.mqtt_startup()
        hostname = socket.gethostname()
        res = f"{hostname} LOCALIP , EXTERNALIP"

        data = {
            "on_device_id": 1,
            "device": hostname,
            "card": "ip_address",
            "access": False,
            "reason": res,
            "device_timestamp": datetime.datetime.now().isoformat(),
            "power": current_battery,
            "color": "255000000"
        }

        await server_tap(data)
    except Exception as e:
        print(f"[Startup ERROR] {e}")

    yield
    await fast_mqtt.mqtt_shutdown()



app = FastAPI(
    lifespan=lifespan,
    title=configs.title,
    description=configs.description,
    version=configs.version,
    contact={"name": configs.name, "email": configs.email},
    openapi_tags=configs.tags,
)

app.state.batery = 22
init_db(app)

app.include_router(ui_routes.router)
app.include_router(logs.router)
app.include_router(cards.router)
# app.include_router(devices.router)
app.include_router(docs.router)

# Start the MQTT instance
fast_mqtt.init_app(app)

app.mount("/static", StaticFiles(directory="static"), name="static")

from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")

# @fast_mqtt.on_connect()
# def connect(client, flags, rc, properties):
#     client.subscribe("jas/tap")  # Subscribing to the topic

# def publish_mqtt_message(topic , message):
#     # Attempt to publish the response
#     try:
#         publish_result = fast_mqtt.publish("jas/tap/res", message)
#         # if publish_result is not None:  # Only await if it's a coroutine
#         #     await publish_result
#     except Exception as e:
#         print(f"Failed to publish MQTT message: {e}")



# @fast_mqtt.on_message()
# async def handle_access_request(client, topic, payload, qos, properties):
#     message = json.loads(payload.decode())
#     device = message.get("device")
#     uid = message.get("uid")

#     # # Check access and respond
#     fake_request = TapRequest(device=device, card=uid)

#     res = await tap(fake_request)
#     publish_mqtt_message(mqtts.topic_responce, res)

PROTECTED_ENDPOINTS = [
    "/",
    "/u/configs",
    "/u/cards",
    "/u/live",
    "/system/reboot"
]

@app.middleware("http")
async def ui_protect(request: Request, call_next):
    path = request.url.path

    # Protect all UI pages
    if path in PROTECTED_ENDPOINTS:
        user = get_session(request)
        if not user:
            return RedirectResponse("/login")

    return await call_next(request)



@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    initial_battery = current_battery
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request,
            "initial_battery": initial_battery
        }
    )

@app.post("/login")
def login(request: Request, inputUsername: str = Form(...), inputPassword: str = Form(...)):
    # Replace with real DB user check
    if inputUsername == "admin" and inputPassword == "admin":
        response = RedirectResponse("/", status_code=302)
        set_session(response, inputUsername)
        return response

    response = RedirectResponse("/login", status_code=302)
    return response

@app.get("/logout")
def logout():
    response = RedirectResponse("/login")
    clear_session(response)
    return response


async def taps(deviceName, cardNo):
    global last_card
    cat, dev, car, acc, reason = "", deviceName, cardNo, "", "" # Category, device, card, access, reason

    operation_mode = get_operation_mode()
    if not operation_mode: # If no or wrong mode selected
        reason = "Wrong Operation MODE"
        return {"device": "TEST PC", "access": "NO ACESS", "brightness":get_configs()["ledBrightness"], "color": "255000000","duration":10000, "animation":"solid", "sound":True, "relayDuration":0 , "details":reason}
    


    device = await check_device(deviceName)
    last_card.append(cardNo)
    card = await check_card(cardNo) or await check_card(cardNo.upper())

    async def update_scans_value():
        try:
            card.scans = card.scans + 1
            card.last_scan = datetime.datetime.now()
            await card.save()
        except Exception as e:
            ic(e)

    if operation_mode != 3:
        if not card or not card.active:
            acc = False
            cat = "DANGER"
            reason = f"Card {cardNo} is {'Unknown' if not card else 'InActive'}"
            await create_access_log(cat, dev, car, acc, reason)
            return {"device": deviceName, "access": acc, "color": get_configs()["light"]["deny"], "animation": get_configs()["light"]["denyAnimation"], "duration": get_configs()["light"]["lightDuration"], "brightness":get_configs()["ledBrightness"], "details":reason}


    if operation_mode == 1 or operation_mode == 4:
        ic("MODE 1")
        if card.active:
            acc = True
            cat = "SUCCESS"
            reason = f"OK"
            if operation_mode == 1:
                color = get_configs()["light"]["access"]
            else:
                color = card.color if card.color else get_configs()["light"]["access"], 
            await create_access_log(cat, dev, car, acc, reason)
            await update_scans_value() #Ensure number of scans are always registered
            return {"device": deviceName, "access": acc,
                    "color": color,
                    "duration":get_configs()["light"]["lightDuration"], 
                    "brightness":get_configs()["ledBrightness"], 
                    "sound":get_configs()["sound"]["onStatusSound"],
                    "animation": card.animation if card.animation else get_configs()["light"]["acessAnimation"],
                    "card_type": card.type,
                    "details":reason}
        

    if operation_mode == 2:
        if card.scans == 0:
            acc = True
            cat = "SUCCESS"
            reason = f"MODE {operation_mode} INITIAL Access"
            await create_access_log(cat, dev, car, acc, reason)
            await update_scans_value() #Ensure number of scans are always registered
            return {"device": deviceName, "access": acc,
                    "color": card.color if card.color else get_configs()["light"]["access"], 
                    "duration":get_configs()["light"]["lightDuration"],
                    "brightness":get_configs()["ledBrightness"],
                    "sound":get_configs()["sound"]["onStatusSound"],
                    "animation": card.animation if card.animation else get_configs()["light"]["acessAnimation"],
                    "card_type": card.type,
                    "details":reason}

        if card.scans > 0:
            acc = True
            cat = "WARNING"
            reason = f"MODE {operation_mode} Subsequent Access"
            await create_access_log(cat, dev, car, acc, reason)
            await update_scans_value() #Ensure number of scans are always registered
            return {"device": deviceName, "access": acc,
                    "color": get_configs()["light"]["deny"],
                    "duration":get_configs()["light"]["lightDuration"],
                    "brightness":get_configs()["ledBrightness"],
                    "sound":get_configs()["sound"]["onStatusSound"],
                    "animation": get_configs()["light"]["denyAnimation"],
                    "card_type": card.type,
                    "details":reason}
        
    if operation_mode == 3:
        if not card:
            ic("Adding card")
            try:
                new_card = Card(uid = car, serial = car, type = "AUTO")
                await new_card.save()
            except Exception as e:
                reason = e
            acc = True
            cat = "SUCCESS"
            reason = f"MODE {operation_mode} Registered Card {car}"
            return {"device": deviceName, "access": acc,
                    "color": card.color if card.color else get_configs()["light"]["access"], 
                    "duration":get_configs()["light"]["lightDuration"], 
                    "brightness":get_configs()["ledBrightness"],
                    "sound":get_configs()["sound"]["onStatusSound"],
                    "animation": card.animation if card.animation else get_configs()["light"]["acessAnimation"],
                    "details":reason}
        else:
            ic("Already exist")
            acc = True
            cat = "WARNING"
            reason = f"MODE {operation_mode} Card {car} already Registered"
            return {"device": deviceName, "access": acc,
                    "color": get_configs()["light"]["deny"], 
                    "duration":get_configs()["light"]["lightDuration"],
                    "brightness":get_configs()["ledBrightness"],
                    "sound":get_configs()["sound"]["onStatusSound"],
                    "animation": get_configs()["light"]["denyAnimation"],
                    "type":card.type,
                    "details":reason}

        
    return {"device": "TEST PC", "access": "NO ACESS", "color": "255000000","duration":10000, "brightness":get_configs()["ledBrightness"], "animation":"solid", "sound":True, "relayDuration":0 , "details":reason}
 



@app.get("/lastcard", tags=["MAIN"])
def get_last_tap():
    try:
        global last_card
        return{"last Card ": last_card[-1], "Tapped Cards": last_card}
    except Exception as e:
        return {"error": str(e)}

    

# @app.get("/lastcard", tags=["SYSTEM"])
# def mosquitto_publish():
#     try:
#         global last_card
#         return{"last Card ": last_card[-1], "Tapped Cards": last_card}
#     except Exception as e:
#         return {"error": str(e)}


@app.get("/populate", tags=["DOCS"])
async def populate():
    await clean_database()
    res = await populate_database()
    return {"message": "Uploaded data SAVED successfully"}


@app.get("/truncate-cards", tags=["DOCS"])
async def populate():
    await clean_database()
    return {"message": "Data deleted successfully"}





async def server_tap(data):
    try:
        async with httpx.AsyncClient() as client:
            await client.post(settings.server_url, json=data)
    except Exception as e:
        ic(e)


## TRIAL
@app.post("/tap", tags=["MAIN"])
async def tap(request: TapRequest):
    device = socket.gethostname()
    card = request.card
    res = await taps(device, card)
    
    # Create enhanced event with all response data
    tap_event = {
        **res,
        "type": "tap",  # Explicit type for frontend
        "card_id": card,
        "timestamp": datetime.datetime.now().isoformat(),
        "device_name": device,
        # Ensure these fields exist for the frontend
        "access": res.get("access", False),
        "color": res.get("color", "000000")
    }

    # host = socket.gethostname()

    # device = f"{host} - {device}"
    data = {
        "on_device_id": res.get("id", 1000),
        "device": device,
        "card": card,
        "access": res.get("access", False),
        "reason": "",
        "device_timestamp": datetime.datetime.now().isoformat(),  # convert datetime to ISO 8601 string
        "power": current_battery,
        "color": res.get("color", "000000")
    }

    asyncio.create_task(server_tap(data))

    event_queue.append(tap_event)
    event_available.set()
    return res




@app.get("/battery/{level}", tags=["DEFAULT"])
async def update_battery(
    level: int = Path(..., ge=0, le=100, description="Battery percentage (0-100)")
):
    global current_battery
    current_battery = level
    
    # Create battery update event
    battery_event = {
        "type": "battery",
        "battery_level": current_battery,
        "timestamp": datetime.datetime.now().isoformat()
    }
    
    event_queue.append(battery_event)
    event_available.set()
    event_available.clear()
    
    return {
        "status": "updated",
        "battery_level": current_battery,
        "message": f"Battery level set to {current_battery}%"
    }



async def event_generator():
    """Generate SSE events from the queue"""
    while True:
        # Wait for new events (with timeout to prevent hanging)
        try:
            await asyncio.wait_for(event_available.wait(), timeout=1.0)
        except asyncio.TimeoutError:
            continue
            
        # Process all available events
        while event_queue:
            event = event_queue.popleft()
            yield f"data: {json.dumps(event)}\n\n"
        
        event_available.clear()




@app.get("/events", tags=[""])
async def stream_events():
    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.on_event("shutdown")
async def shutdown_event():
    # Clean up resources
    pass