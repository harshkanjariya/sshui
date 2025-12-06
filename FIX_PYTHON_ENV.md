# Fixing "externally-managed-environment" Error

This error occurs on newer Linux distributions (Debian 12+, Ubuntu 23.04+) that implement PEP 668 to protect system Python packages.

## Quick Solutions

### Option 1: Use pipx (Recommended for Applications)

**pipx** is designed specifically for installing Python applications and handles virtual environments automatically.

```bash
# Install pipx if not already installed
sudo apt install pipx
pipx ensurepath  # Add pipx to PATH

# Install SSH UI using pipx
pipx install -e .
```

**Benefits:**
- No conflicts with system packages
- Automatic virtual environment management
- Easy uninstall: `pipx uninstall sshui`

### Option 2: Use --break-system-packages (For --user installs)

If you prefer using `pip install --user`, you can add the flag:

```bash
pip3 install --user --break-system-packages -e .
```

**Note:** This is safe when using `--user` flag as it only affects your user directory, not system packages.

### Option 3: Configure pip to Allow User Installs (Permanent Fix)

Create or edit `~/.config/pip/pip.conf`:

```ini
[global]
break-system-packages = true
```

Or for user installs only:

```ini
[install]
user = true
```

Then you can use `pip install --user` without the flag.

### Option 4: Use Virtual Environment (For Development)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

## Why This Happens

Modern Linux distributions protect system Python to prevent:
- Breaking system tools that depend on specific Python packages
- Conflicts between user-installed and system packages
- Accidental modification of system Python

## Recommended Approach

For **applications** (like SSH UI): Use **pipx**
For **development**: Use **virtual environments**
For **system packages**: Use **apt/package manager**

## Our Install Scripts

The install scripts (`install.sh` and `install.fish`) now automatically:
1. Try pipx first (if available)
2. Fall back to pip with `--break-system-packages` if needed
3. Handle the error gracefully

You don't need to do anything manually - just run the install script!

