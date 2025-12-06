#!/usr/bin/env fish

# SSH UI Uninstallation Script (Fish Shell)

echo "Uninstalling SSH UI..."

# Check if installed via pipx first
if command -v pipx > /dev/null
    if pipx list | grep -q sshui
        echo "Found SSH UI installed via pipx."
        read -P "Do you want to uninstall it? (y/n) " -l reply
        if test "$reply" = "y" -o "$reply" = "Y"
            pipx uninstall sshui
            echo "Uninstallation complete!"
            exit 0
        else
            echo "Uninstallation cancelled."
            exit 0
        end
    end
end

# Check if pip is installed
if not command -v pip3 > /dev/null
    echo "Error: pip3 is not installed"
    exit 1
end

# Check if installed via pip
if not pip3 show sshui > /dev/null 2>&1
    echo "SSH UI is not installed via pip."
    echo "Checking for manual installation..."
    
    set BINARY_PATH "$HOME/.local/bin/sshui"
    if test -f "$BINARY_PATH"
        echo "Found binary at: $BINARY_PATH"
        read -P "Do you want to remove it? (y/n) " -l reply
        if test "$reply" = "y" -o "$reply" = "Y"
            rm -f "$BINARY_PATH"
            echo "Binary removed."
        end
    else
        echo "SSH UI not found. Nothing to uninstall."
    end
    exit 0
end

# Get installation info
set INSTALL_LOCATION (pip3 show sshui | grep Location | cut -d' ' -f2)
set BINARY_PATH "$HOME/.local/bin/sshui"

echo ""
echo "Installation found:"
echo "  Package location: $INSTALL_LOCATION"
echo "  Binary location: $BINARY_PATH"
echo ""

# Ask for confirmation
read -P "Are you sure you want to uninstall SSH UI? (y/n) " -l reply
if test "$reply" != "y" -a "$reply" != "Y"
    echo "Uninstallation cancelled."
    exit 0
end

# Uninstall using pip
echo "Uninstalling..."
pip3 uninstall -y sshui

# Check if binary still exists and remove it
if test -f "$BINARY_PATH"
    echo "Removing binary: $BINARY_PATH"
    rm -f "$BINARY_PATH"
end

# Check for system-wide installation
set SYSTEM_BINARY "/usr/local/bin/sshui"
if test -f "$SYSTEM_BINARY"
    echo ""
    echo "Warning: Found system-wide binary at $SYSTEM_BINARY"
    read -P "Do you want to remove it? (requires sudo) (y/n) " -l reply
    if test "$reply" = "y" -o "$reply" = "Y"
        sudo rm -f "$SYSTEM_BINARY"
        echo "System binary removed."
    end
end

echo ""
echo "Uninstallation complete!"
echo "SSH UI has been removed from your system."

