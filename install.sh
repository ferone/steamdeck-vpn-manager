#!/bin/bash

echo "Installing Steam Deck VPN Manager..."

# Create directories
mkdir -p ~/.local/bin
mkdir -p ~/.config/autostart

# Copy scripts
cp vpn-manager.py ~/.local/bin/
cp vpn-tray.py ~/.local/bin/
chmod +x ~/.local/bin/vpn-manager.py
chmod +x ~/.local/bin/vpn-tray.py

# Copy desktop entries
cp VPN-Manager.desktop ~/Desktop/
chmod +x ~/Desktop/VPN-Manager.desktop

cp vpn-tray.desktop ~/.config/autostart/

echo ""
echo "Installation complete!"
echo ""
echo "Next steps:"
echo "1. Copy nordvpn-wireguard.conf.example to /etc/wireguard/nordvpn.conf"
echo "2. Edit the config with your NordVPN credentials"
echo "3. Click the VPN Manager icon on your desktop"
echo ""
