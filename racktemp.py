#!/bin/env python3
import os
import subprocess
import requests
import time


def control_usb_port(location, ports, state):
    """Control USB ports using uhubctl"""
    action = "on" if state else "off"
    subprocess.run(["uhubctl", "-l", location, "-p", ports, "-a", action], check=True)


url = "https://<yourHomeAssistantFQDN>/api/states/sensor.theSensorYouWantToWatch"
headers = {
    "Authorization": f"Bearer {os.environ['HASS_API_TOKEN']}",
    "content-type": "application/json",
}

TEMP_ON = 28
TEMP_OFF = 25

fan_state = None
while True:
    try:
        temp = float(requests.get(url, headers=headers, timeout=10).json()["state"])
        print(f"Temperature: {temp}°C")

        if fan_state:
            new_state = temp >= TEMP_OFF
        else:
            new_state = temp > TEMP_ON

        if new_state != fan_state:
            if new_state:
                print("Its warm. Turning on Fans")
            else:
                print("Its cold, turning off Fans")
            control_usb_port("1-1", "1,2,3,4", new_state)
            fan_state = new_state

    except Exception as e:
        print(f"API error: {e}. Turning on fans as failsafe.")
        if fan_state != True:
            control_usb_port("1-1", "1,2,3,4", True)
            fan_state = True

    time.sleep(60)