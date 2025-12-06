#!/bin/bash

# SSH UI Installation Script
# This script is written for Bash, but can be run from any shell using: bash install.sh
# For Fish shell, use install.fish instead

echo "Installing SSH UI..."

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Check if pipx is available (recommended for applications)
if command -v pipx &> /dev/null; then
    echo "Using pipx (recommended for applications)..."
    pipx install -e .
    INSTALL_METHOD="pipx"
else
    # Fall back to pip
    if ! command -v pip3 &> /dev/null; then
        echo "Error: pip3 is not installed"
        echo ""
        echo "Please install pip3 or pipx:"
        echo "  sudo apt install python3-pip python3-pipx"
        exit 1
    fi
    
    echo "Installing in user mode with pip..."
    echo "Note: If you get 'externally-managed-environment' error, we'll handle it."
    
    # Try with --user first, check for externally-managed-environment error
    if pip3 install --user -e . 2>&1 | grep -q "externally-managed-environment"; then
        echo ""
        echo "Detected externally-managed-environment. Using --break-system-packages flag..."
        echo "(This is safe for --user installations)"
        pip3 install --user --break-system-packages -e .
    else
        # Check if installation actually succeeded
        if ! pip3 show sshui &> /dev/null; then
            echo ""
            echo "Installation may have failed. Trying with --break-system-packages..."
            pip3 install --user --break-system-packages -e .
        fi
    fi
    INSTALL_METHOD="pip"
fi

# Get installation paths
if [ "$INSTALL_METHOD" = "pipx" ]; then
    echo ""
    echo "Installation complete (via pipx)!"
    echo ""
    echo "Installation location:"
    echo "  Binary/Command: ~/.local/bin/sshui (managed by pipx)"
    echo ""
    echo "To uninstall: pipx uninstall sshui"
else
    BINARY_PATH="$HOME/.local/bin/sshui"
    PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    PACKAGE_PATH="$HOME/.local/lib/python3${PYTHON_VERSION}/site-packages"
    
    echo ""
    echo "Installation complete!"
    echo ""
    echo "Installation locations:"
    echo "  Binary/Command: $BINARY_PATH"
    echo "  Python package: $PACKAGE_PATH/sshui.egg-link (editable mode)"
    echo ""
fi
echo "You can now use 'sshui' command:"
echo "  - Run GUI: sshui"
echo "  - List keys: sshui list-keys"
echo "  - List configs: sshui list-configs"
echo ""
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo "Note: ~/.local/bin is not in your PATH."
    echo "Add it to your PATH by running:"
    echo "  export PATH=\$PATH:~/.local/bin"
    echo ""
    echo "Or add to your shell config file (~/.bashrc, ~/.zshrc, etc.):"
    echo "  echo 'export PATH=\$PATH:~/.local/bin' >> ~/.bashrc"
fi

