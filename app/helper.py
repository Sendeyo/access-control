import asyncio
import datetime
import json
import subprocess
import requests
import socket
import httpx
from icecream import ic
from config import configs, settings, mqtts
from app.device_manager import get_operation_mode, default_configs, get_configs



def get_local_ip() -> str:
    """Get the local IP address that's likely the router-assigned one"""
    try:
        # Create a dummy socket to get the local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # Doesn't even have to be reachable
            s.connect(('10.255.255.255', 1))
            local_ip = s.getsockname()[0]
        except Exception:
            local_ip = '127.0.0.1'
        finally:
            s.close()
        return local_ip
    except Exception:
        return "Unable to determine local IP"


async def get_external_ip():
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get('https://api.ipify.org')
            return response.text
    except Exception as e:
        ic(e)
        return "Unable to determine external IP"


async def connect_to_wifi():
    configs = get_configs()
    ssid = configs["wifi"]["ssid"]
    password = configs["wifi"]["password"]

    # Check if we're already connected
    try:
        result = subprocess.run(
            ["nmcli", "-t", "-f", "ACTIVE,SSID", "dev", "wifi"],
            capture_output=True, text=True
        )

        # Look for a line that starts with "yes:" meaning connected
        for line in result.stdout.splitlines():
            if line.startswith("yes:"):
                current_ssid = line.split(":")[1]
                print(f"Already connected to Wi-Fi: {current_ssid}")
                return True

        print("Not connected, attempting to connect...")

        # Try connecting
        connect_result = subprocess.run(
            ["sudo", "nmcli", "dev", "wifi", "connect", ssid, "password", password],
            capture_output=True, text=True
        )

        if connect_result.returncode == 0:
            print(f"Connected to Wi-Fi: {ssid}")
            return True
        else:
            print("Failed to connect:")
            print(connect_result.stderr)
            return False

    except Exception as e:
        print(f"Error checking/connecting Wi-Fi: {e}")
        return False
