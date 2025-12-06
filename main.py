import gi
import sys
import os
import subprocess
import argparse
from pathlib import Path
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gio, Pango, Gdk, GLib

class GenerateKeyDialog(Gtk.Window):
    def __init__(self, parent_window):
        super().__init__(title="Generate SSH Key")
        self.set_transient_for(parent_window)
        self.set_modal(True)
        self.set_default_size(500, 500)
        self.parent_window = parent_window
        
        # Main container
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        main_box.set_margin_start(20)
        main_box.set_margin_end(20)
        main_box.set_margin_top(20)
        main_box.set_margin_bottom(20)
        self.set_child(main_box)
        
        # Title
        title_label = Gtk.Label(label="Generate New SSH Key")
        title_label.add_css_class("title-1")
        main_box.append(title_label)
        
        # Form fields container
        form_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        form_box.set_vexpand(True)
        main_box.append(form_box)
        
        # Key Type
        type_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        type_label = Gtk.Label(label="Key Type:")
        type_label.set_halign(Gtk.Align.START)
        type_box.append(type_label)
        
        self.type_combo = Gtk.DropDown.new_from_strings(["ed25519", "rsa", "ecdsa", "ed25519-sk", "ecdsa-sk"])
        self.type_combo.set_selected(0)  # Default to ed25519
        self.type_combo.connect("notify::selected", self.on_type_changed)
        type_box.append(self.type_combo)
        form_box.append(type_box)
        
        # Key Size (bits)
        size_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        size_label = Gtk.Label(label="Key Size (bits):")
        size_label.set_halign(Gtk.Align.START)
        size_box.append(size_label)
        
        self.size_entry = Gtk.SpinButton()
        self.size_entry.set_numeric(True)
        self.size_entry.set_range(1024, 16384)
        self.size_entry.set_increments(256, 1024)
        self.size_entry.set_value(4096)  # Default for RSA
        size_box.append(self.size_entry)
        form_box.append(size_box)
        
        # Update default size based on type
        self.on_type_changed(None, None)
        
        # Comment
        comment_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        comment_label = Gtk.Label(label="Comment (optional):")
        comment_label.set_halign(Gtk.Align.START)
        comment_box.append(comment_label)
        
        self.comment_entry = Gtk.Entry()
        self.comment_entry.set_placeholder_text("e.g., user@example.com")
        comment_box.append(self.comment_entry)
        form_box.append(comment_box)
        
        # Output File
        file_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        file_label = Gtk.Label(label="Output File:")
        file_label.set_halign(Gtk.Align.START)
        file_box.append(file_label)
        
        file_input_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.file_entry = Gtk.Entry()
        self.file_entry.set_placeholder_text("~/.ssh/id_ed25519")
        self.file_entry.set_hexpand(True)
        file_input_box.append(self.file_entry)
        
        browse_button = Gtk.Button(label="Browse")
        browse_button.connect("clicked", self.on_browse_file)
        file_input_box.append(browse_button)
        file_box.append(file_input_box)
        form_box.append(file_box)
        
        # Passphrase
        passphrase_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        passphrase_label = Gtk.Label(label="Passphrase (optional):")
        passphrase_label.set_halign(Gtk.Align.START)
        passphrase_box.append(passphrase_label)
        
        self.passphrase_entry = Gtk.PasswordEntry()
        passphrase_box.append(self.passphrase_entry)
        form_box.append(passphrase_box)
        
        # Rounds (advanced)
        rounds_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        rounds_label = Gtk.Label(label="KDF Rounds (advanced, optional):")
        rounds_label.set_halign(Gtk.Align.START)
        rounds_box.append(rounds_label)
        
        self.rounds_entry = Gtk.SpinButton()
        self.rounds_entry.set_numeric(True)
        self.rounds_entry.set_range(1, 100000)
        self.rounds_entry.set_increments(1, 100)
        self.rounds_entry.set_value(16)  # Default
        rounds_box.append(self.rounds_entry)
        form_box.append(rounds_box)
        
        # Buttons
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        button_box.set_halign(Gtk.Align.END)
        main_box.append(button_box)
        
        cancel_button = Gtk.Button(label="Cancel")
        cancel_button.connect("clicked", lambda w: self.close())
        button_box.append(cancel_button)
        
        generate_button = Gtk.Button(label="Generate")
        generate_button.add_css_class("suggested-action")
        generate_button.connect("clicked", self.on_generate_clicked)
        button_box.append(generate_button)
    
    def on_type_changed(self, combo, param):
        """Update default key size based on selected type."""
        selected = self.type_combo.get_selected()
        key_type = ["ed25519", "rsa", "ecdsa", "ed25519-sk", "ecdsa-sk"][selected]
        
        # Set appropriate default sizes
        if key_type in ["ed25519", "ed25519-sk"]:
            self.size_entry.set_value(256)
            self.size_entry.set_range(256, 256)  # ed25519 is fixed at 256
        elif key_type == "ecdsa" or key_type == "ecdsa-sk":
            self.size_entry.set_value(256)
            self.size_entry.set_range(256, 521)
        else:  # RSA
            self.size_entry.set_value(4096)
            self.size_entry.set_range(1024, 16384)
    
    def on_browse_file(self, widget):
        """Open file chooser dialog."""
        dialog = Gtk.FileDialog(title="Save SSH Key")
        
        # Set default to ~/.ssh
        ssh_dir = Path.home() / ".ssh"
        if ssh_dir.exists():
            gfile = Gio.File.new_for_path(str(ssh_dir))
            dialog.set_initial_folder(gfile)
        
        dialog.save(parent=self, callback=self.on_file_selected)
    
    def on_file_selected(self, dialog, result):
        """Handle file selection."""
        try:
            file = dialog.save_finish(result)
            if file:
                self.file_entry.set_text(file.get_path())
        except Exception as e:
            pass  # User cancelled
    
    def on_generate_clicked(self, widget):
        """Generate the SSH key using ssh-keygen."""
        # Build command
        cmd = ["ssh-keygen", "-q"]
        
        # Key type
        selected = self.type_combo.get_selected()
        key_type = ["ed25519", "rsa", "ecdsa", "ed25519-sk", "ecdsa-sk"][selected]
        cmd.extend(["-t", key_type])
        
        # Key size (bits)
        bits = int(self.size_entry.get_value())
        if key_type not in ["ed25519", "ed25519-sk"]:  # ed25519 doesn't use -b
            cmd.extend(["-b", str(bits)])
        
        # Comment
        comment = self.comment_entry.get_text().strip()
        if comment:
            cmd.extend(["-C", comment])
        
        # Output file
        output_file = self.file_entry.get_text().strip()
        if not output_file:
            # Default to ~/.ssh/id_<type>
            ssh_dir = Path.home() / ".ssh"
            ssh_dir.mkdir(exist_ok=True)
            output_file = str(ssh_dir / f"id_{key_type}")
        else:
            # Expand ~
            output_file = os.path.expanduser(output_file)
        
        cmd.extend(["-f", output_file])
        
        # Passphrase
        passphrase = self.passphrase_entry.get_text()
        if passphrase:
            cmd.extend(["-N", passphrase])
        else:
            cmd.extend(["-N", ""])
        
        # Rounds
        rounds = int(self.rounds_entry.get_value())
        if rounds != 16:  # Only add if not default
            cmd.extend(["-a", str(rounds)])
        
        # Execute command
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            
            # Show success dialog
            alert = Gtk.AlertDialog()
            alert.set_message("SSH Key Generated Successfully")
            alert.set_detail(f"Key saved to:\n{output_file}\n{output_file}.pub")
            alert.set_buttons(["OK"])
            alert.show(parent=self)
            
            # Refresh parent window's key list
            if self.parent_window:
                self.parent_window.refresh_key_list()
            
            # Close this dialog
            self.close()
            
        except subprocess.CalledProcessError as e:
            # Show error dialog
            alert = Gtk.AlertDialog()
            alert.set_message("Error Generating SSH Key")
            error_msg = e.stderr if e.stderr else str(e)
            alert.set_detail(f"Error: {error_msg}")
            alert.set_buttons(["OK"])
            alert.show(parent=self)
        except Exception as e:
            # Show error dialog
            alert = Gtk.AlertDialog()
            alert.set_message("Error Generating SSH Key")
            alert.set_detail(f"Unexpected error: {str(e)}")
            alert.set_buttons(["OK"])
            alert.show(parent=self)
    
    def close(self):
        """Close the dialog."""
        self.destroy()

class SSHConfigDialog(Gtk.Window):
    def __init__(self, parent_window):
        super().__init__(title="SSH Config Manager")
        self.set_transient_for(parent_window)
        self.set_modal(True)
        self.set_default_size(700, 500)
        self.parent_window = parent_window
        self.config_file = Path.home() / ".ssh" / "config"
        
        # Main container
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        main_box.set_margin_start(20)
        main_box.set_margin_end(20)
        main_box.set_margin_top(20)
        main_box.set_margin_bottom(20)
        self.set_child(main_box)
        
        # Title
        title_label = Gtk.Label(label="SSH Config Entries")
        title_label.add_css_class("title-1")
        main_box.append(title_label)
        
        # Info label
        info_label = Gtk.Label(label="Manage SSH host configurations for multiple GitHub accounts")
        info_label.add_css_class("dim-label")
        info_label.set_wrap(True)
        main_box.append(info_label)
        
        # Scrolled window for config entries
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        main_box.append(scrolled)
        
        # List box for config entries
        self.list_box = Gtk.ListBox()
        self.list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.set_child(self.list_box)
        
        # Buttons
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        button_box.set_halign(Gtk.Align.END)
        
        add_button = Gtk.Button(label="Add Entry")
        add_button.add_css_class("suggested-action")
        add_button.connect("clicked", self.on_add_entry)
        button_box.append(add_button)
        
        close_button = Gtk.Button(label="Close")
        close_button.connect("clicked", lambda w: self.close())
        button_box.append(close_button)
        
        main_box.append(button_box)
        
        # Load config entries
        self.refresh_config_list()
    
    def parse_ssh_config(self):
        """Parse SSH config file and return list of host entries."""
        entries = []
        if not self.config_file.exists():
            return entries
        
        try:
            with open(self.config_file, 'r') as f:
                lines = f.readlines()
            
            current_host = None
            current_entry = {}
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split(None, 1)
                if len(parts) < 2:
                    continue
                
                key = parts[0].lower()
                value = parts[1]
                
                if key == 'host':
                    # Save previous entry
                    if current_host:
                        entries.append(current_entry)
                    
                    # Start new entry
                    current_host = value
                    current_entry = {'host': current_host, 'hostname': '', 'user': '', 'identityfile': ''}
                elif key in ['hostname', 'user', 'identityfile']:
                    if current_host:
                        current_entry[key] = value
            
            # Add last entry
            if current_host:
                entries.append(current_entry)
        
        except Exception as e:
            print(f"Error parsing SSH config: {e}")
        
        return entries
    
    def refresh_config_list(self):
        """Refresh the list of SSH config entries."""
        # Clear existing items
        while self.list_box.get_first_child():
            self.list_box.remove(self.list_box.get_first_child())
        
        entries = self.parse_ssh_config()
        
        if not entries:
            # Show "No config entries" message
            no_entries_row = Gtk.ListBoxRow()
            no_entries_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            no_entries_box.set_margin_start(12)
            no_entries_box.set_margin_end(12)
            no_entries_box.set_margin_top(12)
            no_entries_box.set_margin_bottom(12)
            
            no_entries_label = Gtk.Label(label="No SSH config entries found")
            no_entries_label.add_css_class("dim-label")
            no_entries_box.append(no_entries_label)
            
            no_entries_row.set_child(no_entries_box)
            self.list_box.append(no_entries_row)
        else:
            # Display each entry
            for entry in entries:
                row = Gtk.ListBoxRow()
                entry_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
                entry_box.set_margin_start(12)
                entry_box.set_margin_end(12)
                entry_box.set_margin_top(6)
                entry_box.set_margin_bottom(6)
                
                # Top row: Host and buttons
                top_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
                
                host_label = Gtk.Label(label=f"Host: {entry['host']}")
                host_label.set_halign(Gtk.Align.START)
                host_label.add_css_class("title-4")
                host_label.set_hexpand(True)
                top_row.append(host_label)
                
                # Edit button
                edit_button = Gtk.Button(icon_name="document-edit-symbolic")
                edit_button.set_tooltip_text("Edit entry")
                edit_button.connect("clicked", self.on_edit_entry, entry)
                top_row.append(edit_button)
                
                # Delete button
                delete_button = Gtk.Button(icon_name="edit-delete-symbolic")
                delete_button.add_css_class("destructive-action")
                delete_button.set_tooltip_text("Delete entry")
                delete_button.connect("clicked", self.on_delete_entry, entry)
                top_row.append(delete_button)
                
                entry_box.append(top_row)
                
                # Details
                details = []
                if entry.get('hostname'):
                    details.append(f"HostName: {entry['hostname']}")
                if entry.get('user'):
                    details.append(f"User: {entry['user']}")
                if entry.get('identityfile'):
                    details.append(f"IdentityFile: {entry['identityfile']}")
                
                if details:
                    details_label = Gtk.Label(label=" | ".join(details))
                    details_label.set_halign(Gtk.Align.START)
                    details_label.add_css_class("dim-label")
                    entry_box.append(details_label)
                
                row.set_child(entry_box)
                self.list_box.append(row)
    
    def on_add_entry(self, widget):
        """Open dialog to add new SSH config entry."""
        dialog = SSHConfigEntryDialog(self, None)
        dialog.present()
    
    def on_edit_entry(self, widget, entry):
        """Open dialog to edit SSH config entry."""
        dialog = SSHConfigEntryDialog(self, entry)
        dialog.present()
    
    def on_delete_entry(self, widget, entry):
        """Delete SSH config entry."""
        alert = Gtk.AlertDialog()
        alert.set_message("Delete SSH Config Entry?")
        alert.set_detail(f"Are you sure you want to delete the '{entry['host']}' entry?")
        alert.set_buttons(["Cancel", "Delete"])
        alert.set_default_button(0)
        alert.set_cancel_button(0)
        alert.choose(parent=self, callback=self.on_delete_confirmed, user_data=entry)
    
    def on_delete_confirmed(self, dialog, result, entry):
        """Handle delete confirmation."""
        try:
            response = dialog.choose_finish(result)
            if response == 1:  # Delete button clicked
                self.remove_config_entry(entry)
                self.refresh_config_list()
        except Exception as e:
            error_alert = Gtk.AlertDialog()
            error_alert.set_message("Error")
            error_alert.set_detail(f"Failed to delete entry: {str(e)}")
            error_alert.set_buttons(["OK"])
            error_alert.show(parent=self)
    
    def remove_config_entry(self, entry):
        """Remove an entry from SSH config file."""
        if not self.config_file.exists():
            return
        
        try:
            with open(self.config_file, 'r') as f:
                lines = f.readlines()
            
            new_lines = []
            skip_block = False
            
            for i, line in enumerate(lines):
                stripped = line.strip()
                
                if stripped.startswith('Host ') and entry['host'] in stripped:
                    skip_block = True
                    continue
                
                if skip_block:
                    if stripped and not stripped.startswith('#'):
                        # Check if this is a config directive (not a comment or empty)
                        if any(stripped.lower().startswith(key) for key in ['hostname', 'user', 'identityfile', 'port', 'proxycommand']):
                            continue
                        else:
                            # End of block
                            skip_block = False
                            new_lines.append(line)
                    elif not stripped:
                        # Empty line might end the block
                        if i + 1 < len(lines):
                            next_line = lines[i + 1].strip()
                            if not next_line or next_line.startswith('Host '):
                                skip_block = False
                                continue
                else:
                    new_lines.append(line)
            
            with open(self.config_file, 'w') as f:
                f.writelines(new_lines)
        
        except Exception as e:
            raise Exception(f"Failed to remove entry: {str(e)}")
    
    def add_config_entry(self, entry):
        """Add or update an SSH config entry."""
        # Ensure .ssh directory exists
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Remove existing entry if updating
        if entry.get('_original_host'):
            self.remove_config_entry({'host': entry['_original_host']})
        
        # Append new entry
        try:
            with open(self.config_file, 'a') as f:
                f.write(f"\nHost {entry['host']}\n")
                if entry.get('hostname'):
                    f.write(f"    HostName {entry['hostname']}\n")
                if entry.get('user'):
                    f.write(f"    User {entry['user']}\n")
                if entry.get('identityfile'):
                    f.write(f"    IdentityFile {entry['identityfile']}\n")
        except Exception as e:
            raise Exception(f"Failed to add entry: {str(e)}")
    
    def close(self):
        """Close the dialog."""
        self.destroy()

class SSHConfigEntryDialog(Gtk.Window):
    def __init__(self, parent_dialog, entry=None):
        super().__init__(title="SSH Config Entry")
        self.set_transient_for(parent_dialog)
        self.set_modal(True)
        self.set_default_size(500, 400)
        self.parent_dialog = parent_dialog
        self.entry = entry or {}
        
        # Main container
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        main_box.set_margin_start(20)
        main_box.set_margin_end(20)
        main_box.set_margin_top(20)
        main_box.set_margin_bottom(20)
        self.set_child(main_box)
        
        # Title
        title = "Add SSH Config Entry" if not self.entry.get('host') else "Edit SSH Config Entry"
        title_label = Gtk.Label(label=title)
        title_label.add_css_class("title-1")
        main_box.append(title_label)
        
        # Form fields
        form_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        form_box.set_vexpand(True)
        main_box.append(form_box)
        
        # Host (e.g., github.com, github-work.com)
        host_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        host_label = Gtk.Label(label="Host (alias):")
        host_label.set_halign(Gtk.Align.START)
        host_box.append(host_label)
        
        self.host_entry = Gtk.Entry()
        self.host_entry.set_placeholder_text("e.g., github.com, github-work.com")
        if self.entry.get('host'):
            self.host_entry.set_text(self.entry['host'])
        host_box.append(self.host_entry)
        form_box.append(host_box)
        
        # HostName
        hostname_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        hostname_label = Gtk.Label(label="HostName (actual server):")
        hostname_label.set_halign(Gtk.Align.START)
        hostname_box.append(hostname_label)
        
        self.hostname_entry = Gtk.Entry()
        self.hostname_entry.set_placeholder_text("e.g., github.com")
        if self.entry.get('hostname'):
            self.hostname_entry.set_text(self.entry['hostname'])
        else:
            self.hostname_entry.set_text("github.com")
        hostname_box.append(self.hostname_entry)
        form_box.append(hostname_box)
        
        # User
        user_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        user_label = Gtk.Label(label="User (GitHub username):")
        user_label.set_halign(Gtk.Align.START)
        user_box.append(user_label)
        
        self.user_entry = Gtk.Entry()
        self.user_entry.set_placeholder_text("e.g., git")
        if self.entry.get('user'):
            self.user_entry.set_text(self.entry['user'])
        else:
            self.user_entry.set_text("git")
        user_box.append(self.user_entry)
        form_box.append(user_box)
        
        # IdentityFile
        identity_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        identity_label = Gtk.Label(label="IdentityFile (SSH key):")
        identity_label.set_halign(Gtk.Align.START)
        identity_box.append(identity_label)
        
        # Get list of SSH keys from ~/.ssh
        ssh_keys = self.get_ssh_keys()
        key_paths = []
        key_display_names = []
        
        ssh_dir = Path.home() / ".ssh"
        for key_file in ssh_keys:
            # Use the private key path (without .pub extension)
            private_key_path = ssh_dir / key_file['name']
            if private_key_path.exists():
                key_paths.append(str(private_key_path))
                key_display_names.append(key_file['name'])
        
        # Create dropdown or entry field
        if key_display_names:
            # Check if editing and key is in the list
            if self.entry.get('identityfile'):
                identity_path = os.path.expanduser(self.entry['identityfile'])
                try:
                    selected_index = key_paths.index(identity_path)
                    # Key is in list, use dropdown
                    self.identity_combo = Gtk.DropDown.new_from_strings(key_display_names)
                    self.identity_combo.set_selected(selected_index)
                    self.identity_key_paths = key_paths
                    self.identity_entry = None
                    identity_box.append(self.identity_combo)
                except ValueError:
                    # Key not in list, use text entry
                    self.identity_combo = None
                    self.identity_entry = Gtk.Entry()
                    self.identity_entry.set_text(self.entry['identityfile'])
                    identity_box.append(self.identity_entry)
            else:
                # New entry, use dropdown
                self.identity_combo = Gtk.DropDown.new_from_strings(key_display_names)
                self.identity_combo.set_selected(0)  # Select first key by default
                self.identity_key_paths = key_paths
                self.identity_entry = None
                identity_box.append(self.identity_combo)
        else:
            # No keys found, fall back to text entry
            self.identity_combo = None
            self.identity_entry = Gtk.Entry()
            self.identity_entry.set_placeholder_text("~/.ssh/id_ed25519")
            if self.entry.get('identityfile'):
                self.identity_entry.set_text(self.entry['identityfile'])
            identity_box.append(self.identity_entry)
        
        form_box.append(identity_box)
        
        # Info label
        info_label = Gtk.Label(label="Example: Use 'github-work' as Host to clone with git@github-work:user/repo.git")
        info_label.add_css_class("dim-label")
        info_label.set_wrap(True)
        form_box.append(info_label)
        
        # Buttons
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        button_box.set_halign(Gtk.Align.END)
        
        cancel_button = Gtk.Button(label="Cancel")
        cancel_button.connect("clicked", lambda w: self.close())
        button_box.append(cancel_button)
        
        save_button = Gtk.Button(label="Save")
        save_button.add_css_class("suggested-action")
        save_button.connect("clicked", self.on_save)
        button_box.append(save_button)
        
        main_box.append(button_box)
    
    def get_ssh_keys(self):
        """Get list of SSH keys from ~/.ssh directory."""
        ssh_dir = Path.home() / ".ssh"
        keys = []
        
        if not ssh_dir.exists():
            return keys
        
        # Common SSH key file patterns
        key_prefixes = ['id_']  # Common private key prefixes
        
        for file in ssh_dir.iterdir():
            if file.is_file() and not file.name.startswith('.'):
                # Check if it's a public key (.pub)
                if file.suffix == '.pub':
                    keys.append({
                        'name': file.stem,  # Name without .pub extension
                        'full_name': file.name,
                        'path': str(file),
                    })
        
        return sorted(keys, key=lambda x: x['name'])
    
    def on_save(self, widget):
        """Save the SSH config entry."""
        host = self.host_entry.get_text().strip()
        if not host:
            alert = Gtk.AlertDialog()
            alert.set_message("Missing Host")
            alert.set_detail("Please enter a Host alias.")
            alert.set_buttons(["OK"])
            alert.show(parent=self)
            return
        
        # Get identity file from dropdown or entry
        if hasattr(self, 'identity_combo') and self.identity_combo is not None:
            selected = self.identity_combo.get_selected()
            if selected is not None and selected >= 0:
                identityfile = self.identity_key_paths[selected]
            else:
                alert = Gtk.AlertDialog()
                alert.set_message("Missing IdentityFile")
                alert.set_detail("Please select an SSH key.")
                alert.set_buttons(["OK"])
                alert.show(parent=self)
                return
        elif hasattr(self, 'identity_entry'):
            identityfile = self.identity_entry.get_text().strip()
            if not identityfile:
                alert = Gtk.AlertDialog()
                alert.set_message("Missing IdentityFile")
                alert.set_detail("Please enter an SSH key path.")
                alert.set_buttons(["OK"])
                alert.show(parent=self)
                return
        else:
            alert = Gtk.AlertDialog()
            alert.set_message("Missing IdentityFile")
            alert.set_detail("Please select an SSH key.")
            alert.set_buttons(["OK"])
            alert.show(parent=self)
            return
        
        entry = {
            'host': host,
            'hostname': self.hostname_entry.get_text().strip() or 'github.com',
            'user': self.user_entry.get_text().strip() or 'git',
            'identityfile': identityfile
        }
        
        # Expand ~ in path
        entry['identityfile'] = os.path.expanduser(entry['identityfile'])
        
        # If editing, preserve original host
        if self.entry and self.entry.get('host'):
            entry['_original_host'] = self.entry['host']
        
        try:
            self.parent_dialog.add_config_entry(entry)
            self.parent_dialog.refresh_config_list()
            self.close()
        except Exception as e:
            alert = Gtk.AlertDialog()
            alert.set_message("Error")
            alert.set_detail(f"Failed to save entry: {str(e)}")
            alert.set_buttons(["OK"])
            alert.show(parent=self)
    
    def close(self):
        """Close the dialog."""
        self.destroy()

class MyWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="SSH Key Manager")
        self.set_default_size(600, 400)

        # Main container
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        main_box.set_margin_start(12)
        main_box.set_margin_end(12)
        main_box.set_margin_top(12)
        main_box.set_margin_bottom(12)
        self.set_child(main_box)

        # Stack for tabs
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        
        # Stack switcher (tabs) in top left
        stack_switcher = Gtk.StackSwitcher()
        stack_switcher.set_stack(self.stack)
        stack_switcher.set_halign(Gtk.Align.START)
        main_box.append(stack_switcher)

        # Keys tab
        keys_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        keys_box.set_margin_top(12)
        
        # Scrolled window for key list
        keys_scrolled = Gtk.ScrolledWindow()
        keys_scrolled.set_vexpand(True)
        keys_box.append(keys_scrolled)

        # List box for keys
        self.list_box = Gtk.ListBox()
        self.list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        keys_scrolled.set_child(self.list_box)
        
        # Generate button at bottom right
        generate_button = Gtk.Button(label="Generate")
        generate_button.add_css_class("suggested-action")
        generate_button.set_halign(Gtk.Align.END)
        generate_button.set_margin_top(6)
        generate_button.connect("clicked", self.on_generate)
        keys_box.append(generate_button)
        self.stack.add_titled(keys_box, "keys", "Keys")

        # Configs tab
        configs_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        configs_box.set_margin_top(12)
        
        # Create SSH config management widget
        self.setup_config_tab(configs_box)
        
        self.stack.add_titled(configs_box, "configs", "Configs")
        
        main_box.append(self.stack)

        # Load and display keys
        self.refresh_key_list()
    
    def setup_config_tab(self, configs_box):
        """Set up the SSH config management tab."""
        # Info label
        info_label = Gtk.Label(label="Manage SSH host configurations for multiple GitHub accounts")
        info_label.add_css_class("dim-label")
        info_label.set_wrap(True)
        info_label.set_margin_bottom(6)
        configs_box.append(info_label)
        
        # Scrolled window for config entries
        configs_scrolled = Gtk.ScrolledWindow()
        configs_scrolled.set_vexpand(True)
        configs_box.append(configs_scrolled)

        # List box for config entries
        self.config_list_box = Gtk.ListBox()
        self.config_list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        configs_scrolled.set_child(self.config_list_box)
        
        # Add Entry button
        add_button = Gtk.Button(label="Add Entry")
        add_button.add_css_class("suggested-action")
        add_button.set_halign(Gtk.Align.END)
        add_button.set_margin_top(6)
        add_button.connect("clicked", self.on_add_config_entry)
        configs_box.append(add_button)
        
        # Load config entries
        self.refresh_config_list()
    
    def parse_ssh_config(self):
        """Parse SSH config file and return list of host entries."""
        config_file = Path.home() / ".ssh" / "config"
        entries = []
        if not config_file.exists():
            return entries
        
        try:
            with open(config_file, 'r') as f:
                lines = f.readlines()
            
            current_host = None
            current_entry = {}
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split(None, 1)
                if len(parts) < 2:
                    continue
                
                key = parts[0].lower()
                value = parts[1]
                
                if key == 'host':
                    # Save previous entry
                    if current_host:
                        entries.append(current_entry)
                    
                    # Start new entry
                    current_host = value
                    current_entry = {'host': current_host, 'hostname': '', 'user': '', 'identityfile': ''}
                elif key in ['hostname', 'user', 'identityfile']:
                    if current_host:
                        current_entry[key] = value
            
            # Add last entry
            if current_host:
                entries.append(current_entry)
        
        except Exception as e:
            print(f"Error parsing SSH config: {e}")
        
        return entries
    
    def refresh_config_list(self):
        """Refresh the list of SSH config entries."""
        if not hasattr(self, 'config_list_box'):
            return
            
        # Clear existing items
        while self.config_list_box.get_first_child():
            self.config_list_box.remove(self.config_list_box.get_first_child())
        
        entries = self.parse_ssh_config()
        
        if not entries:
            # Show "No config entries" message
            no_entries_row = Gtk.ListBoxRow()
            no_entries_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            no_entries_box.set_margin_start(12)
            no_entries_box.set_margin_end(12)
            no_entries_box.set_margin_top(12)
            no_entries_box.set_margin_bottom(12)
            
            no_entries_label = Gtk.Label(label="No SSH config entries found")
            no_entries_label.add_css_class("dim-label")
            no_entries_box.append(no_entries_label)
            
            no_entries_row.set_child(no_entries_box)
            self.config_list_box.append(no_entries_row)
        else:
            # Display each entry
            for entry in entries:
                row = Gtk.ListBoxRow()
                entry_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
                entry_box.set_margin_start(12)
                entry_box.set_margin_end(12)
                entry_box.set_margin_top(6)
                entry_box.set_margin_bottom(6)
                
                # Top row: Host and buttons
                top_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
                
                host_label = Gtk.Label(label=f"Host: {entry['host']}")
                host_label.set_halign(Gtk.Align.START)
                host_label.add_css_class("title-4")
                host_label.set_hexpand(True)
                top_row.append(host_label)
                
                # Edit button
                edit_button = Gtk.Button(icon_name="document-edit-symbolic")
                edit_button.set_tooltip_text("Edit entry")
                edit_button.connect("clicked", self.on_edit_config_entry, entry)
                top_row.append(edit_button)
                
                # Delete button
                delete_button = Gtk.Button(icon_name="edit-delete-symbolic")
                delete_button.add_css_class("destructive-action")
                delete_button.set_tooltip_text("Delete entry")
                delete_button.connect("clicked", self.on_delete_config_entry, entry)
                top_row.append(delete_button)
                
                entry_box.append(top_row)
                
                # Details
                details = []
                if entry.get('hostname'):
                    details.append(f"HostName: {entry['hostname']}")
                if entry.get('user'):
                    details.append(f"User: {entry['user']}")
                if entry.get('identityfile'):
                    details.append(f"IdentityFile: {entry['identityfile']}")
                
                if details:
                    details_label = Gtk.Label(label=" | ".join(details))
                    details_label.set_halign(Gtk.Align.START)
                    details_label.add_css_class("dim-label")
                    entry_box.append(details_label)
                
                row.set_child(entry_box)
                self.config_list_box.append(row)
    
    def on_add_config_entry(self, widget):
        """Open dialog to add new SSH config entry."""
        dialog = SSHConfigEntryDialog(self, None)
        dialog.present()
    
    def on_edit_config_entry(self, widget, entry):
        """Open dialog to edit SSH config entry."""
        dialog = SSHConfigEntryDialog(self, entry)
        dialog.present()
    
    def on_delete_config_entry(self, widget, entry):
        """Delete SSH config entry."""
        alert = Gtk.AlertDialog()
        alert.set_message("Delete SSH Config Entry?")
        alert.set_detail(f"Are you sure you want to delete the '{entry['host']}' entry?")
        alert.set_buttons(["Cancel", "Delete"])
        alert.set_default_button(0)
        alert.set_cancel_button(0)
        alert.choose(parent=self, callback=self.on_delete_config_confirmed, user_data=entry)
    
    def on_delete_config_confirmed(self, dialog, result, entry):
        """Handle delete confirmation."""
        try:
            response = dialog.choose_finish(result)
            if response == 1:  # Delete button clicked
                self.remove_config_entry(entry)
                self.refresh_config_list()
        except Exception as e:
            error_alert = Gtk.AlertDialog()
            error_alert.set_message("Error")
            error_alert.set_detail(f"Failed to delete entry: {str(e)}")
            error_alert.set_buttons(["OK"])
            error_alert.show(parent=self)
    
    def remove_config_entry(self, entry):
        """Remove an entry from SSH config file."""
        config_file = Path.home() / ".ssh" / "config"
        if not config_file.exists():
            return
        
        try:
            with open(config_file, 'r') as f:
                lines = f.readlines()
            
            new_lines = []
            skip_block = False
            
            for i, line in enumerate(lines):
                stripped = line.strip()
                
                if stripped.startswith('Host ') and entry['host'] in stripped:
                    skip_block = True
                    continue
                
                if skip_block:
                    if stripped and not stripped.startswith('#'):
                        # Check if this is a config directive (not a comment or empty)
                        if any(stripped.lower().startswith(key) for key in ['hostname', 'user', 'identityfile', 'port', 'proxycommand']):
                            continue
                        else:
                            # End of block
                            skip_block = False
                            new_lines.append(line)
                    elif not stripped:
                        # Empty line might end the block
                        if i + 1 < len(lines):
                            next_line = lines[i + 1].strip()
                            if not next_line or next_line.startswith('Host '):
                                skip_block = False
                                continue
                else:
                    new_lines.append(line)
            
            with open(config_file, 'w') as f:
                f.writelines(new_lines)
        
        except Exception as e:
            raise Exception(f"Failed to remove entry: {str(e)}")
    
    def add_config_entry(self, entry):
        """Add or update an SSH config entry."""
        config_file = Path.home() / ".ssh" / "config"
        # Ensure .ssh directory exists
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Remove existing entry if updating
        if entry.get('_original_host'):
            self.remove_config_entry({'host': entry['_original_host']})
        
        # Append new entry
        try:
            with open(config_file, 'a') as f:
                f.write(f"\nHost {entry['host']}\n")
                if entry.get('hostname'):
                    f.write(f"    HostName {entry['hostname']}\n")
                if entry.get('user'):
                    f.write(f"    User {entry['user']}\n")
                if entry.get('identityfile'):
                    f.write(f"    IdentityFile {entry['identityfile']}\n")
        except Exception as e:
            raise Exception(f"Failed to add entry: {str(e)}")

    def get_ssh_keys(self):
        """Scan ~/.ssh directory for SSH public key files."""
        ssh_dir = Path.home() / ".ssh"
        keys = []
        
        if not ssh_dir.exists():
            return keys
        
        for file in ssh_dir.iterdir():
            if file.is_file() and not file.name.startswith('.') and file.suffix == '.pub':
                # Read comment from public key file
                comment = ""
                try:
                    with open(file, 'r') as f:
                        line = f.readline().strip()
                        # SSH public key format: key-type base64-data comment
                        parts = line.split()
                        if len(parts) >= 3:
                            comment = ' '.join(parts[2:])  # Get everything after the base64 data
                except Exception:
                    pass  # If we can't read it, just leave comment empty
                
                keys.append({
                    'name': file.stem,
                    'full_name': file.name,
                    'path': str(file),
                    'comment': comment
                })
        
        return sorted(keys, key=lambda x: x['name'])

    def refresh_key_list(self):
        """Refresh the list of SSH keys displayed."""
        # Clear existing items
        while self.list_box.get_first_child():
            self.list_box.remove(self.list_box.get_first_child())
        
        keys = self.get_ssh_keys()
        
        if not keys:
            # Show "No SSH keys found" message
            no_keys_row = Gtk.ListBoxRow()
            no_keys_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            no_keys_box.set_margin_start(12)
            no_keys_box.set_margin_end(12)
            no_keys_box.set_margin_top(12)
            no_keys_box.set_margin_bottom(12)
            
            no_keys_label = Gtk.Label(label="No SSH keys found")
            no_keys_label.add_css_class("dim-label")
            no_keys_box.append(no_keys_label)
            
            no_keys_row.set_child(no_keys_box)
            self.list_box.append(no_keys_row)
        else:
            # Display each key
            for key in keys:
                row = Gtk.ListBoxRow()
                key_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
                key_box.set_margin_start(12)
                key_box.set_margin_end(12)
                key_box.set_margin_top(6)
                key_box.set_margin_bottom(6)
                
                # Top row: Key name, copy button, and delete button
                top_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
                name_label = Gtk.Label(label=key['name'])
                name_label.set_halign(Gtk.Align.START)
                name_label.set_hexpand(True)
                top_row.append(name_label)
                
                # Copy button
                copy_button = Gtk.Button(icon_name="edit-copy-symbolic")
                copy_button.set_tooltip_text("Copy public key")
                copy_button.connect("clicked", self.on_copy_key, key)
                top_row.append(copy_button)
                
                # Delete button
                delete_button = Gtk.Button(icon_name="edit-delete-symbolic")
                delete_button.add_css_class("destructive-action")
                delete_button.set_tooltip_text("Delete key")
                delete_button.connect("clicked", self.on_delete_key, key)
                top_row.append(delete_button)
                
                key_box.append(top_row)
                
                # Bottom row: Comment (with ellipses if long)
                if key.get('comment'):
                    comment_label = Gtk.Label(label=key['comment'])
                    comment_label.set_halign(Gtk.Align.START)
                    comment_label.add_css_class("dim-label")
                    comment_label.set_ellipsize(Pango.EllipsizeMode.END)
                    comment_label.set_max_width_chars(50)
                    key_box.append(comment_label)
                
                row.set_child(key_box)
                self.list_box.append(row)

    def on_copy_key(self, widget, key):
        """Copy the public key to clipboard."""
        try:
            # Read the public key file
            pub_key_path = Path(key['path'])
            if not pub_key_path.exists():
                raise FileNotFoundError(f"Public key file not found: {pub_key_path}")
            
            with open(pub_key_path, 'r') as f:
                key_content = f.read().strip()
            
            # Get clipboard and set the key content
            display = Gdk.Display.get_default()
            clipboard = display.get_clipboard()
            # Create content provider for text/plain using bytes
            text_bytes = GLib.Bytes.new(key_content.encode('utf-8'))
            content_provider = Gdk.ContentProvider.new_for_bytes("text/plain", text_bytes)
            clipboard.set_content(content_provider)
            
            # Show success message
            success_alert = Gtk.AlertDialog()
            success_alert.set_message("Key Copied")
            success_alert.set_detail(f"Public key '{key['name']}' has been copied to clipboard.")
            success_alert.set_buttons(["OK"])
            success_alert.show(parent=self)
            
        except Exception as e:
            # Show error message
            error_alert = Gtk.AlertDialog()
            error_alert.set_message("Error Copying Key")
            error_alert.set_detail(f"Failed to copy key: {str(e)}")
            error_alert.set_buttons(["OK"])
            error_alert.show(parent=self)

    def on_delete_key(self, widget, key):
        """Delete the SSH key (both public and private files)."""
        # Show confirmation dialog
        alert = Gtk.AlertDialog()
        alert.set_message("Delete SSH Key?")
        alert.set_detail(f"Are you sure you want to delete '{key['name']}'?\n\nThis will permanently delete both the public and private key files.")
        alert.set_buttons(["Cancel", "Delete"])
        alert.set_default_button(0)
        alert.set_cancel_button(0)
        alert.choose(parent=self, callback=self.on_delete_confirmed, user_data=key)
    
    def on_delete_confirmed(self, dialog, result, key):
        """Handle delete confirmation response."""
        try:
            response = dialog.choose_finish(result)
            if response == 1:  # Delete button clicked
                # Delete public key file
                pub_key_path = Path(key['path'])
                if pub_key_path.exists():
                    pub_key_path.unlink()
                
                # Delete private key file (same name without .pub extension)
                private_key_path = pub_key_path.parent / pub_key_path.stem
                if private_key_path.exists():
                    private_key_path.unlink()
                
                # Refresh the list
                self.refresh_key_list()
                
                # Show success message
                success_alert = Gtk.AlertDialog()
                success_alert.set_message("Key Deleted")
                success_alert.set_detail(f"'{key['name']}' has been deleted successfully.")
                success_alert.set_buttons(["OK"])
                success_alert.show(parent=self)
        except Exception as e:
            # Show error message
            error_alert = Gtk.AlertDialog()
            error_alert.set_message("Error Deleting Key")
            error_alert.set_detail(f"Failed to delete key: {str(e)}")
            error_alert.set_buttons(["OK"])
            error_alert.show(parent=self)

    def on_generate(self, widget):
        """Open the generate key dialog."""
        dialog = GenerateKeyDialog(self)
        dialog.present()

def get_ssh_keys_cli():
    """Get SSH keys for CLI output."""
    ssh_dir = Path.home() / ".ssh"
    keys = []
    
    if not ssh_dir.exists():
        return keys
    
    for file in ssh_dir.iterdir():
        if file.is_file() and not file.name.startswith('.') and file.suffix == '.pub':
            # Read comment from public key file
            comment = ""
            try:
                with open(file, 'r') as f:
                    line = f.readline().strip()
                    parts = line.split()
                    if len(parts) >= 3:
                        comment = ' '.join(parts[2:])
            except Exception:
                pass
            
            keys.append({
                'name': file.stem,
                'full_name': file.name,
                'path': str(file),
                'comment': comment
            })
    
    return sorted(keys, key=lambda x: x['name'])

def list_keys():
    """List SSH keys in CLI format."""
    keys = get_ssh_keys_cli()
    
    if not keys:
        print("No SSH keys found.")
        return
    
    print(f"Found {len(keys)} SSH key(s):\n")
    for key in keys:
        print(f"  {key['name']}")
        if key.get('comment'):
            print(f"    Comment: {key['comment']}")
        print(f"    Path: {key['path']}")
        print()

def parse_ssh_config():
    """Parse SSH config file and return list of host entries."""
    config_file = Path.home() / ".ssh" / "config"
    
    if not config_file.exists():
        return []
    
    entries = []
    try:
        with open(config_file, 'r') as f:
            lines = f.readlines()
        
        current_host = None
        current_entry = {}
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            parts = line.split(None, 1)
            if len(parts) < 2:
                continue
            
            key = parts[0].lower()
            value = parts[1]
            
            if key == 'host':
                if current_host:
                    entries.append(current_entry)
                current_host = value
                current_entry = {'host': current_host, 'hostname': '', 'user': '', 'identityfile': ''}
            elif key in ['hostname', 'user', 'identityfile']:
                if current_host:
                    current_entry[key] = value
        
        if current_host:
            entries.append(current_entry)
    except Exception as e:
        print(f"Error reading SSH config: {e}")
        return []
    
    return entries

def list_configs():
    """List SSH config entries in CLI format."""
    entries = parse_ssh_config()
    
    if not entries:
        print("No SSH config entries found.")
        return
    
    print(f"Found {len(entries)} SSH config entry(ies):\n")
    for entry in entries:
        print(f"  Host: {entry['host']}")
        if entry.get('hostname'):
            print(f"    HostName: {entry['hostname']}")
        if entry.get('user'):
            print(f"    User: {entry['user']}")
        if entry.get('identityfile'):
            print(f"    IdentityFile: {entry['identityfile']}")
        print()

def select_ssh_config_interactive():
    """Show interactive selection for SSH config entries."""
    entries = parse_ssh_config()
    
    if not entries:
        return None
    
    print("\nAvailable SSH configurations:")
    print("-" * 50)
    for i, entry in enumerate(entries, 1):
        hostname = entry.get('hostname', 'N/A')
        identity = entry.get('identityfile', 'N/A')
        print(f"{i}. {entry['host']}")
        print(f"   HostName: {hostname}")
        print(f"   Key: {identity}")
    
    print("-" * 50)
    
    while True:
        try:
            choice = input(f"\nSelect configuration (1-{len(entries)}) or 'q' to quit: ").strip()
            if choice.lower() == 'q':
                return None
            choice_num = int(choice)
            if 1 <= choice_num <= len(entries):
                return entries[choice_num - 1]
            else:
                print(f"Please enter a number between 1 and {len(entries)}")
        except ValueError:
            print("Please enter a valid number or 'q' to quit")
        except KeyboardInterrupt:
            print("\nCancelled.")
            return None

def transform_git_url(original_url, selected_host):
    """Transform git URL to use selected SSH config host."""
    # Parse the original URL
    # Support formats: git@github.com:user/repo.git, https://github.com/user/repo.git, etc.
    
    if original_url.startswith('git@'):
        # Format: git@hostname:user/repo.git
        parts = original_url.split(':', 1)
        if len(parts) == 2:
            hostname = parts[0].replace('git@', '')
            path = parts[1]
            # Replace hostname with selected host
            return f"git@{selected_host}:{path}"
        else:
            # Malformed git@ URL
            print(f"Warning: Could not parse git URL: {original_url}")
            return original_url
    elif original_url.startswith('https://') or original_url.startswith('http://'):
        # Format: https://hostname/user/repo.git or https://hostname/user/repo
        # Remove protocol
        url_without_proto = original_url.replace('https://', '').replace('http://', '')
        
        # Split by first slash
        if '/' in url_without_proto:
            hostname, path = url_without_proto.split('/', 1)
            # Remove .git suffix if present (we'll add it back if needed)
            if path.endswith('.git'):
                path = path
            # Convert to SSH format with selected host
            return f"git@{selected_host}:{path}"
        else:
            print(f"Warning: Could not parse URL: {original_url}")
            return original_url
    else:
        # Unknown format, return as-is but warn
        print(f"Warning: Unknown URL format: {original_url}")
        print("Assuming it's already in the correct format.")
        return original_url

def find_url_in_args(args):
    """Find the repository URL in git clone arguments."""
    # URL is typically the last argument that looks like a URL
    # Look for git@... or https://... or http://...
    for arg in reversed(args):
        if arg.startswith('git@') or arg.startswith('https://') or arg.startswith('http://'):
            return arg
    return None

def clone_repo(git_args):
    """Clone a repository using selected SSH config.
    
    Args:
        git_args: List of arguments to pass to git clone (flags, URL, etc.)
    """
    # Check if SSH keys exist
    keys = get_ssh_keys_cli()
    if not keys:
        print("Error: No SSH keys found.")
        print("Please generate an SSH key first using the GUI or ssh-keygen.")
        return 1
    
    # Check if SSH config exists and has entries
    entries = parse_ssh_config()
    if not entries:
        print("Error: No SSH config entries found.")
        print("Please add SSH config entries first using the GUI or manually edit ~/.ssh/config")
        return 1
    
    # Find the URL in the arguments
    original_url = find_url_in_args(git_args)
    if not original_url:
        print("Error: No repository URL found in arguments.")
        print("Please provide a repository URL (e.g., git@github.com:user/repo.git)")
        return 1
    
    # Show interactive selection
    selected_config = select_ssh_config_interactive()
    if not selected_config:
        print("Clone cancelled.")
        return 1
    
    # Transform the URL
    transformed_url = transform_git_url(original_url, selected_config['host'])
    
    # Extract original and new hostnames for URL rewriting (for submodules)
    original_hostname = None
    new_hostname = selected_config['host']
    
    if original_url.startswith('git@'):
        # Extract hostname from git@hostname:path format
        parts = original_url.split(':', 1)
        if len(parts) == 2:
            original_hostname = parts[0].replace('git@', '')
    elif original_url.startswith('https://') or original_url.startswith('http://'):
        # Extract hostname from https://hostname/path format
        url_without_proto = original_url.replace('https://', '').replace('http://', '')
        if '/' in url_without_proto:
            original_hostname = url_without_proto.split('/', 1)[0]
    
    # Set up git URL rewriting for submodules if hostname changed
    url_rewrite_set = False
    if original_hostname and original_hostname != new_hostname:
        try:
            # Configure git to rewrite URLs for submodules
            rewrite_from = f"git@{original_hostname}:"
            rewrite_to = f"git@{new_hostname}:"
            
            # Check if rewrite already exists
            check_cmd = ['git', 'config', '--global', '--get', f'url.{rewrite_to}.insteadOf']
            existing = subprocess.run(check_cmd, capture_output=True, text=True)
            
            if existing.returncode != 0 or existing.stdout.strip() != rewrite_from:
                # Set up the URL rewrite
                subprocess.run([
                    'git', 'config', '--global',
                    f'url.{rewrite_to}.insteadOf', rewrite_from
                ], check=True, capture_output=True)
                url_rewrite_set = True
                print(f"\nConfigured git URL rewrite for submodules:")
                print(f"  {rewrite_from} -> {rewrite_to}")
                print(f"  (This rewrite is kept in git config for future use)")
            else:
                print(f"\nGit URL rewrite already configured for submodules.")
        except subprocess.CalledProcessError as e:
            print(f"\nWarning: Could not set up URL rewrite for submodules: {e}")
            print("Submodules may still use the original hostname.")
    
    # Replace the URL in the arguments list
    git_clone_args = []
    url_replaced = False
    for arg in git_args:
        if arg == original_url:
            git_clone_args.append(transformed_url)
            url_replaced = True
        else:
            git_clone_args.append(arg)
    
    if not url_replaced:
        # If URL wasn't found in args (shouldn't happen), append transformed URL
        git_clone_args.append(transformed_url)
    
    print(f"\nSelected configuration: {selected_config['host']}")
    print(f"Original URL: {original_url}")
    print(f"Transformed URL: {transformed_url}")
    print(f"\nRunning: git clone {' '.join(git_clone_args)}")
    print("-" * 50)
    
    # Execute git clone with all arguments
    exit_code = 0
    try:
        result = subprocess.run(['git', 'clone'] + git_clone_args, check=True)
        print("\nClone completed successfully!")
        if url_rewrite_set:
            print(f"\nNote: Git URL rewrite is configured globally.")
            print(f"To remove it later, run:")
            print(f"  git config --global --unset url.git@{new_hostname}:.insteadOf")
    except subprocess.CalledProcessError as e:
        print(f"\nError: Git clone failed with exit code {e.returncode}")
        exit_code = e.returncode
    except FileNotFoundError:
        print("\nError: git command not found. Please install git.")
        exit_code = 1
    
    return exit_code

def get_git_remotes():
    """Get list of git remotes and their URLs."""
    try:
        # Get remote names
        result = subprocess.run(['git', 'remote'], capture_output=True, text=True, check=True)
        remote_names = [name.strip() for name in result.stdout.strip().split('\n') if name.strip()]
        
        remotes = {}
        for remote_name in remote_names:
            # Get URL for each remote
            url_result = subprocess.run(
                ['git', 'remote', 'get-url', remote_name],
                capture_output=True, text=True, check=True
            )
            remotes[remote_name] = url_result.stdout.strip()
        
        return remotes
    except subprocess.CalledProcessError:
        return {}
    except FileNotFoundError:
        return None

def set_remote(remote_name=None, repo_url=None):
    """Add or update git remote URL using SSH config.
    
    Args:
        remote_name: Name of the remote to add/update (defaults to 'origin' or interactive selection)
        repo_url: Repository URL to add (if adding new remote) or None (if updating existing)
    """
    # Check if we're in a git repository
    try:
        subprocess.run(['git', 'rev-parse', '--git-dir'], check=True, capture_output=True)
    except subprocess.CalledProcessError:
        print("Error: Not in a git repository.")
        print("Please run this command from within a git repository directory.")
        return 1
    except FileNotFoundError:
        print("Error: git command not found. Please install git.")
        return 1
    
    # Get all remotes
    remotes = get_git_remotes()
    if remotes is None:
        print("Error: git command not found. Please install git.")
        return 1
    
    is_adding = False
    original_url = None
    
    # Determine if we're adding or updating
    if repo_url:
        # URL provided - we're adding a new remote or updating existing one
        if not remote_name:
            remote_name = 'origin'  # Default to origin
            print(f"No remote name provided, using 'origin'")
        
        if remote_name in remotes:
            # Remote exists, we'll update it
            original_url = remotes[remote_name]
            print(f"\nRemote '{remote_name}' already exists.")
            print(f"Current URL: {original_url}")
            print(f"New URL will be: {repo_url}")
        else:
            # Remote doesn't exist, we're adding it
            is_adding = True
            original_url = repo_url
            print(f"\nAdding new remote '{remote_name}'")
    else:
        # No URL provided - we're updating an existing remote
        if not remotes:
            print("Error: No git remotes found in this repository.")
            print("To add a new remote, provide a repository URL:")
            print("  sshui set-remote <remote-name> <repository-url>")
            return 1
        
        # Select remote if not provided
        if not remote_name:
            if len(remotes) == 1:
                remote_name = list(remotes.keys())[0]
                print(f"Found one remote: {remote_name}")
            else:
                print("\nAvailable remotes:")
                print("-" * 50)
                for i, (name, url) in enumerate(remotes.items(), 1):
                    print(f"{i}. {name}: {url}")
                print("-" * 50)
                
                while True:
                    try:
                        choice = input(f"\nSelect remote (1-{len(remotes)}) or 'q' to quit: ").strip()
                        if choice.lower() == 'q':
                            print("Cancelled.")
                            return 1
                        choice_num = int(choice)
                        if 1 <= choice_num <= len(remotes):
                            remote_name = list(remotes.keys())[choice_num - 1]
                            break
                        else:
                            print(f"Please enter a number between 1 and {len(remotes)}")
                    except ValueError:
                        print("Please enter a valid number or 'q' to quit")
                    except KeyboardInterrupt:
                        print("\nCancelled.")
                        return 1
        
        if remote_name not in remotes:
            print(f"Error: Remote '{remote_name}' not found.")
            print(f"Available remotes: {', '.join(remotes.keys())}")
            print("\nTo add a new remote, provide a repository URL:")
            print(f"  sshui set-remote {remote_name} <repository-url>")
            return 1
        
        original_url = remotes[remote_name]
        print(f"\nCurrent remote URL for '{remote_name}': {original_url}")
    
    # Check if SSH keys exist
    keys = get_ssh_keys_cli()
    if not keys:
        print("Error: No SSH keys found.")
        print("Please generate an SSH key first using the GUI or ssh-keygen.")
        return 1
    
    # Check if SSH config exists and has entries
    entries = parse_ssh_config()
    if not entries:
        print("Error: No SSH config entries found.")
        print("Please add SSH config entries first using the GUI or manually edit ~/.ssh/config")
        return 1
    
    # Show interactive selection for SSH config
    selected_config = select_ssh_config_interactive()
    if not selected_config:
        print("Operation cancelled.")
        return 1
    
    # Transform the URL
    transformed_url = transform_git_url(original_url, selected_config['host'])
    
    if not is_adding and original_url == transformed_url:
        print(f"\nURL would remain unchanged: {transformed_url}")
        print("No update needed.")
        return 0
    
    print(f"\nSelected configuration: {selected_config['host']}")
    if not is_adding:
        print(f"Original URL: {original_url}")
    print(f"New URL: {transformed_url}")
    
    # Ask for confirmation
    action = "add" if is_adding else "update"
    while True:
        try:
            confirm = input(f"\n{action.capitalize()} remote '{remote_name}' with this URL? (y/n): ").strip().lower()
            if confirm == 'y' or confirm == 'yes':
                break
            elif confirm == 'n' or confirm == 'no':
                print("Cancelled.")
                return 1
            else:
                print("Please enter 'y' or 'n'")
        except KeyboardInterrupt:
            print("\nCancelled.")
            return 1
    
    # Add or update the remote URL
    try:
        if is_adding:
            subprocess.run(['git', 'remote', 'add', remote_name, transformed_url], check=True)
            print(f"\nSuccessfully added remote '{remote_name}'.")
        else:
            subprocess.run(['git', 'remote', 'set-url', remote_name, transformed_url], check=True)
            print(f"\nSuccessfully updated remote '{remote_name}' URL.")
        print(f"URL: {transformed_url}")
        
        # Also set up URL rewrite for submodules if applicable
        original_hostname = None
        new_hostname = selected_config['host']
        
        if original_url.startswith('git@'):
            parts = original_url.split(':', 1)
            if len(parts) == 2:
                original_hostname = parts[0].replace('git@', '')
        elif original_url.startswith('https://') or original_url.startswith('http://'):
            url_without_proto = original_url.replace('https://', '').replace('http://', '')
            if '/' in url_without_proto:
                original_hostname = url_without_proto.split('/', 1)[0]
        
        if original_hostname and original_hostname != new_hostname:
            try:
                rewrite_from = f"git@{original_hostname}:"
                rewrite_to = f"git@{new_hostname}:"
                
                check_cmd = ['git', 'config', '--global', '--get', f'url.{rewrite_to}.insteadOf']
                existing = subprocess.run(check_cmd, capture_output=True, text=True)
                
                if existing.returncode != 0 or existing.stdout.strip() != rewrite_from:
                    subprocess.run([
                        'git', 'config', '--global',
                        f'url.{rewrite_to}.insteadOf', rewrite_from
                    ], check=True, capture_output=True)
                    print(f"\nAlso configured git URL rewrite for submodules:")
                    print(f"  {rewrite_from} -> {rewrite_to}")
            except subprocess.CalledProcessError:
                pass  # Ignore if rewrite setup fails
        
        return 0
    except subprocess.CalledProcessError as e:
        print(f"\nError: Failed to update remote URL. Exit code: {e.returncode}")
        return 1

def main():
    """Main entry point for the application."""
    # Handle clone command specially since it needs to accept arbitrary git clone arguments
    if len(sys.argv) > 1 and sys.argv[1] == 'clone':
        # Check for help flag
        if '--help' in sys.argv or '-h' in sys.argv:
            print("Usage: sshui clone [git clone arguments]")
            print("")
            print("Clone a repository using SSH config. All arguments after 'clone' are passed")
            print("to git clone, with the URL hostname replaced based on selected SSH config.")
            print("")
            print("Examples:")
            print("  sshui clone git@github.com:user/repo.git")
            print("  sshui clone --recurse-submodules git@github.com:user/repo.git")
            print("  sshui clone -b main --depth 1 git@github.com:user/repo.git")
            print("  sshui clone git@github.com:user/repo.git my-project")
            print("")
            print("The command will:")
            print("  1. Check if SSH keys exist (exits if none found)")
            print("  2. Check if SSH config entries exist (exits if none found)")
            print("  3. Show interactive menu to select which SSH config to use")
            print("  4. Transform the URL hostname to use the selected SSH config host")
            print("  5. Pass all arguments to git clone with the transformed URL")
            sys.exit(0)
        
        if len(sys.argv) < 3:
            print("Usage: sshui clone [git clone arguments]")
            print("Example: sshui clone --recurse-submodules git@github.com:user/repo.git")
            print("Use 'sshui clone --help' for more information")
            sys.exit(1)
        
        # Pass all arguments after 'clone' to clone_repo
        git_args = sys.argv[2:]
        exit_code = clone_repo(git_args)
        sys.exit(exit_code)
    
    # For other commands, use argparse
    parser = argparse.ArgumentParser(
        description='SSH Key Manager - Manage SSH keys and configurations',
        prog='sshui'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # list-keys command
    list_keys_parser = subparsers.add_parser('list-keys', help='List all SSH keys')
    
    # list-configs command
    list_configs_parser = subparsers.add_parser('list-configs', help='List SSH config entries')
    
    # set-remote command
    set_remote_parser = subparsers.add_parser(
        'set-remote',
        help='Add or update git remote URL using SSH config',
        description='Add a new git remote or update an existing one to use a different SSH config hostname. If URL is provided, adds/updates that remote. If no remote name is provided, you will be prompted to select one.'
    )
    set_remote_parser.add_argument(
        'remote',
        nargs='?',
        help='Name of the remote to add/update (defaults to origin or interactive selection)'
    )
    set_remote_parser.add_argument(
        'url',
        nargs='?',
        help='Repository URL to add (if adding new remote) or omit to update existing remote'
    )
    
    args = parser.parse_args()
    
    # If a command is provided, run CLI mode
    if args.command == 'list-keys':
        list_keys()
        return
    elif args.command == 'list-configs':
        list_configs()
        return
    elif args.command == 'set-remote':
        # If remote looks like a URL and url is not provided, swap them
        remote_name = args.remote
        repo_url = args.url
        
        if remote_name and not repo_url:
            # Check if remote_name looks like a URL
            if (remote_name.startswith('git@') or 
                remote_name.startswith('https://') or 
                remote_name.startswith('http://')):
                # It's a URL, use it as URL and default remote name to 'origin'
                repo_url = remote_name
                remote_name = 'origin'
        
        exit_code = set_remote(remote_name, repo_url)
        sys.exit(exit_code)
    elif args.command is not None:
        parser.print_help()
        return
    
    # No command provided, run GUI mode
    app = App()
    app.run(None)

class App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="com.example.sshkeymanager")
        self.connect("activate", self.on_activate)

    def on_activate(self, app):
        win = MyWindow()
        win.set_application(app)
        win.present()

if __name__ == "__main__":
    main()
