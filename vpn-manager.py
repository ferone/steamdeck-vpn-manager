#!/usr/bin/env python3
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, Gdk, GLib
import subprocess
import threading

class VPNManager(Gtk.Window):
    def __init__(self):
        Gtk.Window.__init__(self, title="NordVPN")
        self.set_default_size(280, 320)
        self.set_resizable(False)
        self.set_position(Gtk.WindowPosition.CENTER)

        # Apply dark theme
        settings = Gtk.Settings.get_default()
        settings.set_property("gtk-application-prefer-dark-theme", True)

        # CSS styling
        css = b'''
        window {
            background-color: #1a1a2e;
        }
        .status-label {
            color: #ffffff;
            font-size: 18px;
            font-weight: bold;
        }
        .ip-label {
            color: #888888;
            font-size: 12px;
        }
        .power-button-on {
            background: linear-gradient(180deg, #00c853 0%, #00a844 100%);
            border-radius: 75px;
            border: 4px solid #00e676;
            color: white;
            font-size: 48px;
            font-weight: bold;
        }
        .power-button-off {
            background: linear-gradient(180deg, #ff1744 0%, #d50000 100%);
            border-radius: 75px;
            border: 4px solid #ff5252;
            color: white;
            font-size: 48px;
            font-weight: bold;
        }
        .power-button-busy {
            background: linear-gradient(180deg, #ff9800 0%, #f57c00 100%);
            border-radius: 75px;
            border: 4px solid #ffb74d;
            color: white;
            font-size: 48px;
        }
        .details-button {
            background-color: #2d2d44;
            color: #aaaaaa;
            border: none;
            border-radius: 5px;
            padding: 8px 16px;
        }
        .details-button:hover {
            background-color: #3d3d54;
        }
        '''

        style_provider = Gtk.CssProvider()
        style_provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            style_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        # Main container
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        vbox.set_margin_top(30)
        vbox.set_margin_bottom(30)
        vbox.set_margin_start(30)
        vbox.set_margin_end(30)
        self.add(vbox)

        # Status label
        self.status_label = Gtk.Label()
        self.status_label.get_style_context().add_class('status-label')
        vbox.pack_start(self.status_label, False, False, 0)

        # IP label
        self.ip_label = Gtk.Label()
        self.ip_label.get_style_context().add_class('ip-label')
        vbox.pack_start(self.ip_label, False, False, 0)

        # Power button
        self.power_button = Gtk.Button(label="⏻")
        self.power_button.set_size_request(150, 150)
        self.power_button.connect("clicked", self.on_toggle_clicked)

        # Center the button
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        button_box.set_halign(Gtk.Align.CENTER)
        button_box.pack_start(self.power_button, False, False, 0)
        vbox.pack_start(button_box, True, False, 0)

        # Details button
        self.details_button = Gtk.Button(label="Details")
        self.details_button.get_style_context().add_class('details-button')
        self.details_button.connect("clicked", self.on_details_clicked)
        vbox.pack_start(self.details_button, False, False, 0)

        self.is_busy = False
        self.update_status()

    def run_cmd(self, cmd):
        try:
            result = subprocess.run(
                f'echo "casa" | sudo -S {cmd}',
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode == 0, result.stdout + result.stderr
        except:
            return False, ""

    def check_vpn_status(self):
        success, _ = self.run_cmd("wg show nordvpn")
        return success

    def get_public_ip(self):
        try:
            result = subprocess.run(
                ["curl", "-s", "--max-time", "5", "ifconfig.me"],
                capture_output=True,
                text=True
            )
            return result.stdout.strip() if result.returncode == 0 else ""
        except:
            return ""

    def update_status(self):
        is_connected = self.check_vpn_status()

        if is_connected:
            self.status_label.set_text("Connected")
            ip = self.get_public_ip()
            self.ip_label.set_text(f"IP: {ip}" if ip else "")
            self.power_button.get_style_context().remove_class('power-button-off')
            self.power_button.get_style_context().remove_class('power-button-busy')
            self.power_button.get_style_context().add_class('power-button-on')
        else:
            self.status_label.set_text("Disconnected")
            self.ip_label.set_text("")
            self.power_button.get_style_context().remove_class('power-button-on')
            self.power_button.get_style_context().remove_class('power-button-busy')
            self.power_button.get_style_context().add_class('power-button-off')

        self.is_connected = is_connected

    def set_busy(self, busy):
        self.is_busy = busy
        if busy:
            self.status_label.set_text("Connecting..." if not self.is_connected else "Disconnecting...")
            self.power_button.get_style_context().remove_class('power-button-on')
            self.power_button.get_style_context().remove_class('power-button-off')
            self.power_button.get_style_context().add_class('power-button-busy')
            self.power_button.set_sensitive(False)
        else:
            self.power_button.set_sensitive(True)

    def toggle_vpn(self):
        if self.is_connected:
            self.run_cmd("wg-quick down nordvpn")
        else:
            self.run_cmd("wg-quick up nordvpn")
        GLib.idle_add(self.on_toggle_complete)

    def on_toggle_complete(self):
        self.set_busy(False)
        self.update_status()

    def on_toggle_clicked(self, button):
        if self.is_busy:
            return
        self.set_busy(True)
        thread = threading.Thread(target=self.toggle_vpn)
        thread.daemon = True
        thread.start()

    def on_details_clicked(self, button):
        if self.is_connected:
            ip = self.get_public_ip()
            _, info = self.run_cmd("wg show nordvpn")
            msg = f"Status: CONNECTED\n\nPublic IP: {ip}\n\n{info}"
        else:
            msg = "Status: DISCONNECTED"

        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text="VPN Details"
        )
        dialog.format_secondary_text(msg)
        dialog.run()
        dialog.destroy()

if __name__ == "__main__":
    win = VPNManager()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
