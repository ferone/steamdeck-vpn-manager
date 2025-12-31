#!/usr/bin/env python3
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib
import subprocess
import threading
import os

class VPNTray:
    def __init__(self):
        self.is_connected = False
        self.is_busy = False

        # Create status icon
        self.icon = Gtk.StatusIcon()
        self.icon.connect("activate", self.on_click)
        self.icon.connect("popup-menu", self.on_right_click)

        # Initial status check
        self.update_status()

        # Check status every 10 seconds
        GLib.timeout_add_seconds(10, self.update_status)

    def run_cmd(self, cmd):
        try:
            result = subprocess.run(
                f'echo "casa" | sudo -S {cmd}',
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0
        except:
            return False

    def check_vpn_status(self):
        return self.run_cmd("wg show nordvpn")

    def update_status(self):
        self.is_connected = self.check_vpn_status()

        if self.is_connected:
            self.icon.set_from_icon_name("network-vpn")
            self.icon.set_tooltip_text("VPN: Connected")
        else:
            self.icon.set_from_icon_name("network-offline")
            self.icon.set_tooltip_text("VPN: Disconnected")

        return True  # Keep timer running

    def on_click(self, icon):
        # Create popup menu
        menu = Gtk.Menu()

        # Status header
        status_item = Gtk.MenuItem(label=f"Status: {'Connected' if self.is_connected else 'Disconnected'}")
        status_item.set_sensitive(False)
        menu.append(status_item)

        menu.append(Gtk.SeparatorMenuItem())

        # Toggle item
        if self.is_connected:
            toggle_item = Gtk.MenuItem(label="🔴 Disconnect")
        else:
            toggle_item = Gtk.MenuItem(label="🟢 Connect")
        toggle_item.connect("activate", self.on_toggle)
        toggle_item.set_sensitive(not self.is_busy)
        menu.append(toggle_item)

        menu.append(Gtk.SeparatorMenuItem())

        # Open full manager
        manager_item = Gtk.MenuItem(label="Open Manager")
        manager_item.connect("activate", self.on_open_manager)
        menu.append(manager_item)

        # Quit
        quit_item = Gtk.MenuItem(label="Quit")
        quit_item.connect("activate", self.on_quit)
        menu.append(quit_item)

        menu.show_all()
        menu.popup(None, None, None, None, 0, Gtk.get_current_event_time())

    def on_right_click(self, icon, button, time):
        self.on_click(icon)

    def toggle_vpn(self):
        if self.is_connected:
            self.run_cmd("wg-quick down nordvpn")
        else:
            self.run_cmd("wg-quick up nordvpn")
        GLib.idle_add(self.on_toggle_complete)

    def on_toggle_complete(self):
        self.is_busy = False
        self.update_status()

    def on_toggle(self, item):
        if self.is_busy:
            return
        self.is_busy = True
        self.icon.set_tooltip_text("VPN: Connecting..." if not self.is_connected else "VPN: Disconnecting...")
        thread = threading.Thread(target=self.toggle_vpn)
        thread.daemon = True
        thread.start()

    def on_open_manager(self, item):
        subprocess.Popen(["/home/deck/.local/bin/vpn-manager.py"])

    def on_quit(self, item):
        Gtk.main_quit()

if __name__ == "__main__":
    tray = VPNTray()
    Gtk.main()
