
# -*- coding: utf-8 -*-
import threading
import socket
import subprocess
import re
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import StringProperty, ListProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label

KV = r"""
<InfoCard@BoxLayout>:
    orientation: "vertical"
    padding: dp(14)
    spacing: dp(5)
    size_hint_y: None
    height: dp(94)
    canvas.before:
        Color:
            rgba: .10, .15, .23, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [14]
BoxLayout:
    orientation: "vertical"
    padding: dp(16)
    spacing: dp(12)
    canvas.before:
        Color:
            rgba: .035, .055, .09, 1
        Rectangle:
            pos: self.pos
            size: self.size
    BoxLayout:
        size_hint_y: None
        height: dp(48)
        Label:
            text: "[b]WiFi Master Pro[/b]"
            markup: True
            font_size: "22sp"
            color: .30, .85, .72, 1
            halign: "left"
        Label:
            text: "ANDROID 13"
            font_size: "11sp"
            color: .65, .72, .82, 1
            size_hint_x: .35
    Label:
        text: root.status
        size_hint_y: None
        height: dp(34)
        color: .92, .95, 1, 1
        halign: "left"
        text_size: self.size
    GridLayout:
        cols: 2
        spacing: dp(10)
        size_hint_y: None
        height: dp(104)
        InfoCard:
            Label:
                text: "Wi-Fi"
                color: .65, .72, .82, 1
            Label:
                text: root.wifi_state
                color: .3, .85, .72, 1
                bold: True
                font_size: "18sp"
        InfoCard:
            Label:
                text: "Local IP"
                color: .65, .72, .82, 1
            Label:
                text: root.local_ip
                color: 1, 1, 1, 1
                bold: True
                font_size: "18sp"
    Button:
        text: "Scan nearby Wi-Fi networks"
        size_hint_y: None
        height: dp(48)
        background_normal: ""
        background_color: .10, .58, .49, 1
        on_release: root.scan_wifi()
    Button:
        text: "Find devices on my local network"
        size_hint_y: None
        height: dp(48)
        background_normal: ""
        background_color: .15, .29, .44, 1
        on_release: root.scan_devices()
    Label:
        text: "Results"
        size_hint_y: None
        height: dp(28)
        color: .3, .85, .72, 1
        bold: True
        halign: "left"
    ScrollView:
        do_scroll_x: False
        Label:
            text: root.results
            size_hint_y: None
            height: max(self.texture_size[1] + dp(24), dp(120))
            text_size: self.width - dp(16), None
            color: .90, .93, .98, 1
            halign: "left"
            valign: "top"
            padding: dp(8), dp(8)
    Label:
        text: "Router controls (QoS / block device) require a supported TP-Link model and router admin access."
        size_hint_y: None
        height: dp(48)
        color: .95, .72, .35, 1
        font_size: "12sp"
        text_size: self.width, None
"""

class Dashboard(BoxLayout):
    status = StringProperty("Ready • Connect to your home TP-Link Wi-Fi")
    wifi_state = StringProperty("Checking…")
    local_ip = StringProperty("—")
    results = StringProperty("No scan results yet.")

    def on_kv_post(self, *args):
        self.refresh_status()

    def refresh_status(self):
        self.local_ip = self.get_local_ip()
        try:
            from jnius import autoclass
            Context = autoclass('org.kivy.android.PythonActivity').mActivity
            Context = Context.getApplicationContext()
            WifiManager = autoclass('android.net.wifi.WifiManager')
            wm = Context.getSystemService(Context.WIFI_SERVICE)
            self.wifi_state = "Connected" if wm.isWifiEnabled() else "Off"
        except Exception:
            self.wifi_state = "Android Wi-Fi"

    def get_local_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "Unavailable"

    def request_wifi_permissions(self):
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.ACCESS_FINE_LOCATION,
                Permission.ACCESS_COARSE_LOCATION,
                "android.permission.NEARBY_WIFI_DEVICES"
            ])
        except Exception:
            pass

    def scan_wifi(self):
        self.request_wifi_permissions()
        self.status = "Scanning nearby Wi-Fi networks…"
        threading.Thread(target=self._scan_wifi_worker, daemon=True).start()

    def _scan_wifi_worker(self):
        try:
            from jnius import autoclass
            PythonActivity = autoclass('org.kivy.android.PythonActivity')
            activity = PythonActivity.mActivity
            WifiManager = autoclass('android.net.wifi.WifiManager')
            wm = activity.getApplicationContext().getSystemService("wifi")
            wm.startScan()
            results = wm.getScanResults()
            lines = []
            for item in results:
                ssid = str(item.SSID) or "(hidden network)"
                level = int(item.level)
                freq = int(item.frequency)
                lines.append(f"{ssid}  |  {level} dBm  |  {freq} MHz")
            output = "\n".join(lines) if lines else "No networks returned. Check permissions and location services."
            Clock.schedule_once(lambda dt: self._set_results("Nearby networks:\n" + output), 0)
        except Exception as e:
            Clock.schedule_once(lambda dt: self._set_results(
                "Wi-Fi scan unavailable: " + str(e) +
                "\nOn Android, allow location / nearby-device permission and enable Location."), 0)

    def scan_devices(self):
        ip = self.get_local_ip()
        if ip == "Unavailable":
            self.results = "Connect to your Wi-Fi network first."
            return
        self.status = "Checking local network…"
        threading.Thread(target=self._scan_devices_worker, args=(ip,), daemon=True).start()

    def _scan_devices_worker(self, ip):
        try:
            parts = ip.split(".")
            prefix = ".".join(parts[:3]) + "."
            found = []
            # Basic reachability discovery; Android may restrict ICMP/ARP visibility.
            for n in range(1, 255):
                host = prefix + str(n)
                try:
                    out = subprocess.run(["ping", "-c", "1", "-W", "1", host],
                                         stdout=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, timeout=1.5)
                    if out.returncode == 0:
                        found.append(host)
                except Exception:
                    pass
            text = "\n".join(found) if found else (
                "No devices detected. Android may restrict network discovery. "
                "For accurate names and blocking, connect to the TP-Link router admin interface.")
            Clock.schedule_once(lambda dt: self._set_results("Reachable local IPs:\n" + text), 0)
        except Exception as e:
            Clock.schedule_once(lambda dt: self._set_results("Device scan error: " + str(e)), 0)

    def _set_results(self, text):
        self.results = text
        self.status = "Scan finished"

class WiFiMasterApp(App):
    def build(self):
        Builder.load_string(KV)
        return Dashboard()

if __name__ == "__main__":
    WiFiMasterApp().run()
