#!/usr/bin/env fish

# SSH UI Installation Script (Fish Shell)

echo "Installing SSH UI..."

# Check if Python 3 is installed
if not command -v python3 > /dev/null
    echo "Error: Python 3 is not installed"
    exit 1
end

# Check if pipx is available (recommended for applications)
if command -v pipx > /dev/null
    echo "Using pipx (recommended for applications)..."
    pipx install -e .
    set INSTALL_METHOD "pipx"
else
    # Fall back to pip
    if not command -v pip3 > /dev/null
        echo "Error: pip3 is not installed"
        echo ""
        echo "Please install pip3 or pipx:"
        echo "  sudo apt install python3-pip python3-pipx"
        exit 1
    end
    
    echo "Installing in user mode with pip..."
    echo "Using --break-system-packages flag to handle externally-managed-environment..."
    echo "(This is safe for --user installations)"
    pip3 install --user --break-system-packages -e .
    set INSTALL_METHOD "pip"
end

# Get installation paths
if test "$INSTALL_METHOD" = "pipx"
    echo ""
    echo "Installation complete (via pipx)!"
    echo ""
    echo "Installation location:"
    echo "  Binary/Command: ~/.local/bin/sshui (managed by pipx)"
    echo ""
    echo "To uninstall: pipx uninstall sshui"
else
    set BINARY_PATH "$HOME/.local/bin/sshui"
    set PYTHON_VERSION (python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
    set PACKAGE_PATH "$HOME/.local/lib/python3$PYTHON_VERSION/site-packages"
    
    echo ""
    echo "Installation complete!"
    echo ""
    echo "Installation locations:"
    echo "  Binary/Command: $BINARY_PATH"
    echo "  Python package: $PACKAGE_PATH/sshui.egg-link (editable mode)"
    echo ""
end
echo "You can now use 'sshui' command:"
echo "  - Run GUI: sshui"
echo "  - List keys: sshui list-keys"
echo "  - List configs: sshui list-configs"
echo ""

# Check if ~/.local/bin is in PATH
if not contains "$HOME/.local/bin" $PATH
    echo "Note: ~/.local/bin is not in your PATH."
    echo "Add it to your PATH by running:"
    echo "  set -U fish_user_paths \$fish_user_paths ~/.local/bin"
    echo ""
    echo "Or add to your fish config file (~/.config/fish/config.fish):"
    echo "  set -gx PATH \$PATH ~/.local/bin"
end

