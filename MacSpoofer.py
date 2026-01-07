# If There Are Any Errors Or Any Tips You Wanna Give me Feel Free To Dm Me On discord :T0hn_

import ctypes
import subprocess
import sys
import random
import time
import threading
import wmi
import customtkinter as ctk
from tkinter import Canvas
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False
if not is_admin():
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, __file__, None, 1
    )
    sys.exit(0)
CLASS_GUID = "{4d36e972-e325-11ce-bfc1-08002be10318}"
ROTATION_INTERVAL = 300 
VENDORS = {
    "Apple (iPhone / iPad)": ["F0:99:BF", "3C:22:FB", "A4:5E:60"],
    "Samsung": ["FC:C2:DE", "78:25:AD", "C8:F7:33"],
    "Meta (Oculus / Quest)": ["1C:5A:6B", "E4:5F:01"],
    "Google": ["F4:F5:D8", "D4:6A:6A"],
    "Windows PC": ["00:1A:2B", "00:24:D7"]
}
BLACKLIST = ["virtual", "vpn", "bluetooth", "hyper-v", "loopback"]
rotation_enabled = False
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)
def normalize(mac):
    return mac.replace(":", "").replace("-", "").upper()
def generate_mac(prefix):
    base = prefix.replace(":", "")
    return base + "".join(f"{random.randint(0,255):02X}" for _ in range(3))
def restart_adapter(name):
    run(f'netsh interface set interface "{name}" disable')
    time.sleep(2)
    run(f'netsh interface set interface "{name}" enable')
    time.sleep(2)
def get_adapters():
    adapters = []
    c = wmi.WMI()
    for nic in c.Win32_NetworkAdapter(PhysicalAdapter=True):
        if nic.NetConnectionID and nic.MACAddress:
            lname = nic.Name.lower()
            if not any(b in lname for b in BLACKLIST):
                adapters.append(nic)
    return adapters
def spoof_all(vendor, log):
    adapters = get_adapters()
    prefix = random.choice(VENDORS[vendor])
    for nic in adapters:
        try:
            name = nic.NetConnectionID
            device_id = nic.DeviceID.zfill(4)
            reg = (
                f'HKLM\\SYSTEM\\CurrentControlSet\\Control\\Class\\'
                f'{CLASS_GUID}\\{device_id}'
            )
            new_mac = generate_mac(prefix)
            run(f'reg add "{reg}" /v NetworkAddress /t REG_SZ /d {new_mac} /f')
            restart_adapter(name)
            log(f" {name} → {new_mac}")
        except Exception as e:
            log(f" {name} failed")
def rotation_loop(vendor, log):
    global rotation_enabled
    while rotation_enabled:
        spoof_all(vendor, log)
        for _ in range(ROTATION_INTERVAL):
            if not rotation_enabled:
                return
            time.sleep(1)
app = ctk.CTk()
app.geometry("320x370")
app.title("MAC Spoofer")
app.overrideredirect(True)
app.configure(fg_color="#1a1a1f")  
def start_move(event):
    app.x = event.x
    app.y = event.y
def do_move(event):
    x = app.winfo_x() + event.x - app.x
    y = app.winfo_y() + event.y - app.y
    app.geometry(f"+{x}+{y}")
main = ctk.CTkFrame(
    app,
    fg_color="transparent"
)
main.pack(fill="both", expand=True)
header = ctk.CTkFrame(
    main,
    height=40,
    fg_color="#222226",
    corner_radius=6
)
header.pack(fill="x", padx=10, pady=10)
header.bind("<Button-1>", start_move)
header.bind("<B1-Motion>", do_move)
title = ctk.CTkLabel(
    header,
    text="MAC SPOOFER",
    font=("Segoe UI", 16, "bold"),
    text_color="#e6e6eb"
)
title.pack(side="left", padx=12)
sub = ctk.CTkLabel(
    header,
    text="Made by Tohn",
    font=("Segoe UI", 11),
    text_color="#9a9aa3"
)
sub.pack(side="right", padx=12)
content = ctk.CTkFrame(
    main,
    fg_color="#1a1a1f" 
)
content.pack(fill="both", expand=True, padx=10, pady=(0, 10))
vendor_label = ctk.CTkLabel(
    content,
    text="Device Preset",
    font=("Segoe UI", 12),
    text_color="#cfcfe6"
)
vendor_label.pack(anchor="w", pady=(8, 4))
vendor_menu = ctk.CTkOptionMenu(
    content,
    values=list(VENDORS.keys()),
    fg_color="#2a2a33",
    button_color="#7a3cff",
    button_hover_color="#8f5bff",
    dropdown_fg_color="#2a2a33",
    text_color="#e6e6eb"
)
vendor_menu.set("Apple (iPhone / iPad)")
vendor_menu.pack(fill="x")
btn_row = ctk.CTkFrame(content, fg_color="transparent")
btn_row.pack(fill="x", pady=12)
def spoof_now():
    logbox.delete("1.0", "end")
    threading.Thread(
        target=spoof_all,
        args=(vendor_menu.get(), log),
        daemon=True
    ).start()
def toggle_rotation():
    global rotation_enabled
    rotation_enabled = not rotation_enabled

    if rotation_enabled:
        rotate_btn.configure(text="Rotation: ON", fg_color="#7a3cff")
        threading.Thread(
            target=rotation_loop,
            args=(vendor_menu.get(), log),
            daemon=True
        ).start()
    else:
        rotate_btn.configure(text="Rotation: OFF", fg_color="#2a2a33")
spoof_btn = ctk.CTkButton(
    btn_row,
    text="Spoof Now",
    fg_color="#7a3cff",
    hover_color="#8f5bff",
    height=34,
    command=spoof_now
)
spoof_btn.pack(side="left", padx=(0, 10))
rotate_btn = ctk.CTkButton(
    btn_row,
    text="Rotation: OFF",
    fg_color="#2a2a33",
    hover_color="#3a3a44",
    height=34,
    command=toggle_rotation
)
rotate_btn.pack(side="left")
logbox = ctk.CTkTextbox(
    content,
    height=200,
    fg_color="#222226",
    text_color="#cfcfe6",
    border_width=0
)
logbox.pack(fill="both", expand=True)
logbox.configure(state="disabled")
def log(msg):
    logbox.insert("end", msg + "\n")
    logbox.see("end")
close_btn = ctk.CTkButton(
    header,
    text="X",
    fg_color="#ff5c5c",
    hover_color="#ff2a2a",
    width=30,
    height=30,
    command=app.destroy
)
close_btn.pack(side="right", padx=(0, 8))

app.mainloop()
