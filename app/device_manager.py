import json
import subprocess
import time
import os


CONFIG_PATH = f"{os.getcwd()}/app/config.json"


def get_configs():
    with open(CONFIG_PATH, "r") as f:
        return json.load(f)


def get_operation_mode():
    operation_modes = [1,2,3,4,5]
    operation_mode = get_configs()["mode"]
    if operation_mode not in operation_modes:
        return None
    else:
        return operation_mode







def run_cmd(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)



def connect_wifi():
    config = get_config()["wifi"]
    ssid, password = config["ssid"], config["password"]
    print(f"Connecting to {ssid} on wlan1...")
    result = run_cmd(f"sudo nmcli dev wifi connect '{ssid}' password '{password}' ifname wlan1")
    if result.returncode == 0:
        print("✅ Connected to Wi-Fi.")
        return True
    else:
        print("❌ Failed to connect to Wi-Fi:", result.stderr.strip())
        return False

def start_hotspot():
    config = get_config()["hotspot"]
    ssid, password = config["ssid"], config["password"]
    print(f"Starting hotspot {ssid} on wlan0...")
    run_cmd(f"sudo nmcli con up AP || sudo nmcli dev wifi hotspot ifname wlan0 ssid '{ssid}' password '{password}'")

def stop_hotspot():
    print("Stopping hotspot...")
    run_cmd("sudo nmcli con down AP")

def boot_manager():
    print("Boot manager starting...")
    start_hotspot()  # Always start hotspot
    time.sleep(2)
    connect_wifi()   # Try to connect Wi-Fi in parallel


def default_configs():
    config = '''
{
  "deviceName": "BOX ONE",
  "ledBrightness": 100,
  "mode":4,
  "hotspotPassword":"12345678",
  "light": {
    "knownDefaultColor": "#FF00FF",
    "unknownDefaultColor": "#FF00FF",
    "knownCardAnimation": "solid",
    "unknownCardAnimation": "solid",
    "lightDuration": 2000,
    "numberOfBlinks": 1
  },
  "sound":{
    "tapDetection" : true,
    "volume" : 100,
    "onStatus" : false,
    "duration" : 10
  },
  "wifi": {
    "ssid": "SEND",
    "password": "@send123!"
  },
  "server": {
    "address": "35.202.151.232",
    "port": 8000
  },
  "mqtt": {
    "enable": 1,
    "host": "35.202.151.232",
    "port": 1883,
    "topic": "jas/tap",
    "user": "admin",
    "pass": "admin"
  },
  "iot": {
    "enabled": true
  }
}

'''
    return config



# if __name__ == "__main__":
#     boot_manager()