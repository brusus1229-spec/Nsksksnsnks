#!/usr/bin/env python3
"""
VRChat OSC chatbox message cycler with live editing menu.
Cycles through messages, each time adding the current local time on a new line.
"""

import time
import threading
from datetime import datetime
from pythonosc import udp_client

# ==== SETTINGS ====
TARGET_IP = "192.168.1.123"   # change this to your PC’s LAN IP
TARGET_PORT = 9000            # VRChat default incoming OSC port
DELAY = 5                     # seconds between messages

# Shared message list
MESSAGES = ["Hello from my phone!", "OSC cycling works!"]
running = True

# Setup OSC client
client = udp_client.SimpleUDPClient(TARGET_IP, TARGET_PORT)

def cycle_messages():
    """Loop that sends messages to VRChat in rotation."""
    global running
    while running:
        if not MESSAGES:
            time.sleep(1)
            continue
        for msg in list(MESSAGES):  # copy so we can edit while running
            if not running:
                break
            # Get current local time (system timezone, iSH = iPhone timezone)
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # Message + new line + time
            full_message = f"{msg}\n{now}"
            # Truncate to VRChat max 144 chars
            full_message = full_message[:144]

            # Send OSC message to VRChat
            client.send_message("/chatbox/input", [full_message, 1, 1])
            print(f"→ Sent: {full_message}")

            time.sleep(DELAY)

def menu():
    """Interactive menu to manage messages."""
    global running
    while running:
        cmd = input("\nMenu: [add] [remove] [list] [quit]\n> ").strip().lower()
        if cmd == "add":
            new_msg = input("Enter new message: ").strip()
            if new_msg:
                MESSAGES.append(new_msg)
                print(f"Added: {new_msg}")
        elif cmd == "remove":
            if not MESSAGES:
                print("No messages to remove.")
                continue
            for i, m in enumerate(MESSAGES):
                print(f"{i+1}: {m}")
            try:
                idx = int(input("Number to remove: ")) - 1
                if 0 <= idx < len(MESSAGES):
                    removed = MESSAGES.pop(idx)
                    print(f"Removed: {removed}")
                else:
                    print("Invalid number.")
            except ValueError:
                print("Please type a number.")
        elif cmd == "list":
            if not MESSAGES:
                print("No messages set.")
            else:
                print("Current messages:")
                for i, m in enumerate(MESSAGES):
                    print(f"{i+1}: {m}")
        elif cmd in ("quit", "exit"):
            running = False
            print("Exiting...")
            break
        else:
            print("Unknown command.")

if __name__ == "__main__":
    # Start cycler in background
    t = threading.Thread(target=cycle_messages, daemon=True)
    t.start()
    # Run menu in foreground
    menu()
