#!/bin/bash

# SSH UI Uninstallation Script
# This script is written for Bash, but can be run from any shell using: bash uninstall.sh
# For Fish shell, use uninstall.fish instead

echo "Uninstalling SSH UI..."

# Check if installed via pipx first
if command -v pipx &> /dev/null; then
    if pipx list 2>/dev/null | grep -q sshui; then
        echo "Found SSH UI installed via pipx."
        read -p "Do you want to uninstall it? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            pipx uninstall sshui
            echo "Uninstallation complete!"
            exit 0
        else
            echo "Uninstallation cancelled."
            exit 0
        fi
    fi
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 is not installed"
    exit 1
fi

# Check if installed via pip
if ! pip3 show sshui &> /dev/null; then
    echo "SSH UI is not installed via pip."
    echo "Checking for manual installation..."
    
    BINARY_PATH="$HOME/.local/bin/sshui"
    if [ -f "$BINARY_PATH" ]; then
        echo "Found binary at: $BINARY_PATH"
        read -p "Do you want to remove it? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -f "$BINARY_PATH"
            echo "Binary removed."
        fi
    else
        echo "SSH UI not found. Nothing to uninstall."
    fi
    exit 0
fi

# Get installation info
INSTALL_LOCATION=$(pip3 show sshui | grep Location | cut -d' ' -f2)
BINARY_PATH="$HOME/.local/bin/sshui"

echo ""
echo "Installation found:"
echo "  Package location: $INSTALL_LOCATION"
echo "  Binary location: $BINARY_PATH"
echo ""

# Ask for confirmation
read -p "Are you sure you want to uninstall SSH UI? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Uninstallation cancelled."
    exit 0
fi

# Uninstall using pip
echo "Uninstalling..."
pip3 uninstall -y sshui

# Check if binary still exists and remove it
if [ -f "$BINARY_PATH" ]; then
    echo "Removing binary: $BINARY_PATH"
    rm -f "$BINARY_PATH"
fi

# Check for system-wide installation
SYSTEM_BINARY="/usr/local/bin/sshui"
if [ -f "$SYSTEM_BINARY" ]; then
    echo ""
    echo "Warning: Found system-wide binary at $SYSTEM_BINARY"
    read -p "Do you want to remove it? (requires sudo) (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        sudo rm -f "$SYSTEM_BINARY"
        echo "System binary removed."
    fi
fi

echo ""
echo "Uninstallation complete!"
echo "SSH UI has been removed from your system."

