# SSH UI - SSH Key Manager

A GUI and CLI tool for managing SSH keys and SSH configurations.

## Features

- **GUI Mode**: Visual interface for managing SSH keys
  - List SSH keys with comments
  - Generate new SSH keys
  - Copy public keys to clipboard
  - Delete SSH keys
  - Manage SSH config entries for multiple GitHub accounts

- **CLI Mode**: Command-line interface for quick operations
  - List SSH keys
  - List SSH config entries
  - Clone repositories with SSH config selection
  - Update git remote URLs using SSH config

## Installation

### From Source

1. Install dependencies:
```bash
# On Ubuntu/Debian
sudo apt-get install python3-gi python3-gi-cairo gir1.2-gtk-4.0

# On Fedora
sudo dnf install python3-gobject python3-cairo gtk4

# On Arch Linux
sudo pacman -S python-gobject gtk4
```

2. Install the package:

**Option A: Using the install script (Recommended)**

The install scripts automatically handle the "externally-managed-environment" error that occurs on newer Linux distributions.

For **Bash/Zsh**:
```bash
./install.sh
```

For **Fish Shell**:
```fish
./install.fish
```

Or run bash script from any shell:
```bash
bash install.sh
```

**Note:** The scripts will:
1. Try `pipx` first (if available) - recommended for applications
2. Fall back to `pip` with `--break-system-packages` flag if needed

If you encounter Python environment errors, see [FIX_PYTHON_ENV.md](FIX_PYTHON_ENV.md) for detailed solutions.

**Option B: Using pip directly**
```bash
# User installation (recommended - no sudo needed)
pip install --user -e .

# System-wide installation (requires sudo)
sudo pip install -e .
```

### Installation Locations

When installed with `--user` flag (default):
- **Binary/Command**: `~/.local/bin/sshui`
- **Python package**: `~/.local/lib/python3.x/site-packages/`

When installed system-wide:
- **Binary/Command**: `/usr/local/bin/sshui`
- **Python package**: `/usr/local/lib/python3.x/site-packages/`

**Note**: If `~/.local/bin` is not in your PATH, add it:
```bash
export PATH=$PATH:~/.local/bin
# Or add to ~/.bashrc or ~/.zshrc for persistence
```

### Uninstallation

**Option A: Using the uninstall script**

For **Bash/Zsh**:
```bash
./uninstall.sh
```

For **Fish Shell**:
```fish
./uninstall.fish
```

Or run bash script from any shell:
```bash
bash uninstall.sh
```

**Option B: Using pip directly**
```bash
# For user installation
pip uninstall sshui

# For system-wide installation
sudo pip uninstall sshui
```

The uninstall script will:
- Remove the Python package
- Remove the binary/command
- Show you what was removed

## Usage

### GUI Mode

Simply run without arguments:
```bash
sshui
```

### CLI Mode

List all SSH keys:
```bash
sshui list-keys
```

List SSH config entries:
```bash
sshui list-configs
```

Clone a repository using SSH config:
```bash
sshui clone [git clone flags] <repository-url>
```

The clone command accepts all `git clone` flags and arguments. It will:
1. Check if SSH keys exist (exits if none found)
2. Check if SSH config entries exist (exits if none found)
3. Show interactive menu to select which SSH config to use
4. Transform the URL hostname to use the selected SSH config host
5. Configure git URL rewriting for submodules (so submodules also use the selected SSH config)
6. Pass all arguments (including flags) to `git clone` with the transformed URL

**Submodule Support:** When cloning with `--recurse-submodules`, the command automatically configures git to rewrite submodule URLs to use the same SSH config host. This rewrite is stored in your global git config and will apply to future operations. To remove it later, run:
```bash
git config --global --unset url.git@<selected-host>:.insteadOf
```

**Examples:**

Basic clone:
```bash
sshui clone git@github.com:user/repo.git
```

Clone with submodules:
```bash
sshui clone --recurse-submodules git@github.com:user/repo.git
```

Clone with branch and depth:
```bash
sshui clone -b main --depth 1 git@github.com:user/repo.git
```

Clone to specific directory:
```bash
sshui clone git@github.com:user/repo.git my-project
```

**Interactive selection example:**
```bash
$ sshui clone --recurse-submodules git@github.com:user/repo.git

Available SSH configurations:
--------------------------------------------------
1. github-personal
   HostName: github.com
   Key: /home/user/.ssh/id_ed25519_personal
2. github-work
   HostName: github.com
   Key: /home/user/.ssh/id_ed25519_work
--------------------------------------------------

Select configuration (1-2) or 'q' to quit: 1

Selected configuration: github-personal
Original URL: git@github.com:user/repo.git
Transformed URL: git@github-personal:user/repo.git

Running: git clone --recurse-submodules git@github-personal:user/repo.git
--------------------------------------------------
```

**Note:** All flags and arguments are passed through to `git clone` unchanged, except the URL hostname which is replaced based on your SSH config selection.

### Add or Update Git Remote URL

Add a new git remote or update an existing one to use a different SSH config:

```bash
sshui set-remote [remote-name] [repository-url]
```

**Usage patterns:**

1. **Add a new remote** (provide URL):
   ```bash
   sshui set-remote upstream git@github.com:user/repo.git
   sshui set-remote origin git@github.com:user/repo.git
   ```

2. **Update existing remote** (no URL provided):
   ```bash
   sshui set-remote origin
   sshui set-remote
   ```

If no remote name is provided when updating, you'll be prompted to select one interactively.

**Examples:**

Add a new remote:
```bash
sshui set-remote upstream git@github.com:other/repo.git
```

Update existing origin remote:
```bash
sshui set-remote origin
```

Update any remote (interactive selection):
```bash
sshui set-remote
```

**What it does:**
1. Checks if you're in a git repository
2. If URL provided:
   - Adds new remote if it doesn't exist
   - Updates existing remote if it already exists
3. If no URL provided:
   - Shows current remotes and their URLs
   - Lets you select which remote to update (if not specified)
4. Shows interactive menu to select which SSH config to use
5. Transforms the remote URL hostname
6. Adds or updates the git remote URL
7. Optionally configures git URL rewrite for submodules

**Example 1: Adding a new remote**
```bash
$ sshui set-remote upstream git@github.com:other/repo.git

Adding new remote 'upstream'

Available SSH configurations:
--------------------------------------------------
1. github-personal
   HostName: github.com
   Key: /home/user/.ssh/id_ed25519_personal
2. github-work
   HostName: github.com
   Key: /home/user/.ssh/id_ed25519_work
--------------------------------------------------

Select configuration (1-2) or 'q' to quit: 1

Selected configuration: github-personal
New URL: git@github-personal:other/repo.git

Add remote 'upstream' with this URL? (y/n): y

Successfully added remote 'upstream'.
URL: git@github-personal:other/repo.git
```

**Example 2: Updating existing remote**
```bash
$ sshui set-remote

Available remotes:
--------------------------------------------------
1. origin: git@github.com:user/repo.git
2. upstream: git@github.com:other/repo.git
--------------------------------------------------

Select remote (1-2) or 'q' to quit: 1

Current remote URL for 'origin': git@github.com:user/repo.git

Available SSH configurations:
--------------------------------------------------
1. github-personal
   HostName: github.com
   Key: /home/user/.ssh/id_ed25519_personal
2. github-work
   HostName: github.com
   Key: /home/user/.ssh/id_ed25519_work
--------------------------------------------------

Select configuration (1-2) or 'q' to quit: 2

Selected configuration: github-work
Original URL: git@github.com:user/repo.git
New URL: git@github-work:user/repo.git

Update remote 'origin' to use this URL? (y/n): y

Successfully updated remote 'origin' URL.
New URL: git@github-work:user/repo.git
```

Show help:
```bash
sshui --help
```

## Building a Standalone Binary

To create a standalone binary, you can use tools like PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name sshui main.py
```

Note: PyInstaller with GTK4 can be complex. For better results, consider using Flatpak or AppImage packaging.

## Requirements

- Python 3.8+
- GTK 4.0+
- PyGObject

## License

MIT

