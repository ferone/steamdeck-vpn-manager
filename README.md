# Steam Deck VPN Manager

A simple GTK-based VPN manager for Steam Deck using WireGuard and NordVPN.

## Features

- **Desktop App** - Nice GTK UI with big toggle button (green=connected, red=disconnected)
- **System Tray** - Quick access from taskbar
- **Auto-start** - Tray icon starts on login

## Screenshots

The app shows a dark-themed window with:
- Connection status at top
- Large power button to toggle VPN
- Details button for full connection info

## Requirements

- Steam Deck (or any Linux with GTK3)
- WireGuard (pre-installed on Steam Deck)
- NordVPN account (for credentials)

## Installation

### 1. Get your NordVPN WireGuard credentials

```bash
# Replace YOUR_TOKEN with your NordVPN access token
curl -s -u token:YOUR_TOKEN https://api.nordvpn.com/v1/users/services/credentials
```

This returns your `nordlynx_private_key`.

### 2. Get a server

```bash
# Get recommended US server (change country_id for other countries)
curl -s "https://api.nordvpn.com/v1/servers/recommendations?filters\[servers_technologies\]\[identifier\]=wireguard_udp&filters\[country_id\]=228&limit=1"
```

### 3. Create WireGuard config

```bash
sudo cp nordvpn-wireguard.conf.example /etc/wireguard/nordvpn.conf
sudo nano /etc/wireguard/nordvpn.conf
# Fill in your PrivateKey and server details
```

### 4. Install the manager

```bash
./install.sh
```

Or manually:
```bash
cp vpn-manager.py ~/.local/bin/
cp vpn-tray.py ~/.local/bin/
chmod +x ~/.local/bin/vpn-manager.py ~/.local/bin/vpn-tray.py
cp VPN-Manager.desktop ~/Desktop/
cp vpn-tray.desktop ~/.config/autostart/
```

### 5. Set your sudo password

The scripts use password "casa" by default. Edit the Python files to change it, or set up passwordless sudo for wg-quick.

## Usage

- **Desktop icon**: Click "VPN Manager" on desktop
- **System tray**: Click the network icon in taskbar
- **Terminal**:
  ```bash
  sudo wg-quick up nordvpn    # Connect
  sudo wg-quick down nordvpn  # Disconnect
  sudo wg show                # Status
  ```

## Files

| File | Description |
|------|-------------|
| `vpn-manager.py` | Main GTK application |
| `vpn-tray.py` | System tray icon |
| `VPN-Manager.desktop` | Desktop shortcut |
| `vpn-tray.desktop` | Autostart entry |
| `nordvpn-wireguard.conf.example` | Example WireGuard config |
| `install.sh` | Installation script |

## License

MIT
