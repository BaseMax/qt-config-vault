"""
Qt Config Vault - Main GUI Application
Secure configuration and secrets management with PyQt5
"""

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QPushButton, QLineEdit, QLabel,
    QComboBox, QCheckBox, QDialog, QDialogButtonBox, QMessageBox,
    QInputDialog, QFileDialog, QTextEdit, QGroupBox, QMenuBar,
    QMenu, QAction, QToolBar, QStatusBar, QTabWidget, QSplitter
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QFont

from storage import VaultStorage
from models import Vault, Profile, ConfigEntry


class PasswordDialog(QDialog):
    """Dialog for entering master password"""
    
    def __init__(self, title="Enter Password", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.password = None
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Password input
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter master password")
        layout.addWidget(QLabel("Master Password:"))
        layout.addWidget(self.password_input)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
        self.password_input.setFocus()
    
    def accept(self):
        self.password = self.password_input.text()
        if not self.password:
            QMessageBox.warning(self, "Error", "Password cannot be empty")
            return
        super().accept()


class CreateVaultDialog(QDialog):
    """Dialog for creating a new vault"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Vault")
        self.setModal(True)
        self.password = None
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("<b>Create a new secure vault</b>"))
        layout.addWidget(QLabel("Choose a strong master password:"))
        
        # Password input
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter master password")
        layout.addWidget(self.password_input)
        
        # Confirm password
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText("Confirm master password")
        layout.addWidget(self.confirm_input)
        
        # Warning
        warning = QLabel("⚠️ Remember this password! It cannot be recovered if lost.")
        warning.setStyleSheet("color: red;")
        layout.addWidget(warning)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
        self.password_input.setFocus()
    
    def accept(self):
        password = self.password_input.text()
        confirm = self.confirm_input.text()
        
        if not password:
            QMessageBox.warning(self, "Error", "Password cannot be empty")
            return
        
        if password != confirm:
            QMessageBox.warning(self, "Error", "Passwords do not match")
            return
        
        if len(password) < 8:
            QMessageBox.warning(self, "Error", "Password must be at least 8 characters")
            return
        
        self.password = password
        super().accept()


class ConfigEntryDialog(QDialog):
    """Dialog for adding/editing a configuration entry"""
    
    def __init__(self, entry=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Configuration" if entry is None else "Edit Configuration")
        self.setModal(True)
        self.entry = entry
        self.result_entry = None
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Key
        layout.addWidget(QLabel("Key:"))
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("e.g., DATABASE_URL")
        layout.addWidget(self.key_input)
        
        # Value
        layout.addWidget(QLabel("Value:"))
        self.value_input = QTextEdit()
        self.value_input.setMaximumHeight(100)
        self.value_input.setPlaceholderText("e.g., postgresql://localhost/mydb")
        layout.addWidget(self.value_input)
        
        # Is Secret checkbox
        self.is_secret_checkbox = QCheckBox("This is a secret (will be masked)")
        layout.addWidget(self.is_secret_checkbox)
        
        # Environment
        layout.addWidget(QLabel("Environment:"))
        self.env_combo = QComboBox()
        self.env_combo.addItems(["default", "development", "staging", "production"])
        layout.addWidget(self.env_combo)
        
        # Fill in existing data if editing
        if self.entry:
            self.key_input.setText(self.entry.key)
            self.value_input.setPlainText(self.entry.value)
            self.is_secret_checkbox.setChecked(self.entry.is_secret)
            index = self.env_combo.findText(self.entry.environment)
            if index >= 0:
                self.env_combo.setCurrentIndex(index)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
        self.key_input.setFocus()
    
    def accept(self):
        key = self.key_input.text().strip()
        value = self.value_input.toPlainText().strip()
        
        if not key:
            QMessageBox.warning(self, "Error", "Key cannot be empty")
            return
        
        if not value:
            QMessageBox.warning(self, "Error", "Value cannot be empty")
            return
        
        self.result_entry = ConfigEntry(
            key=key,
            value=value,
            is_secret=self.is_secret_checkbox.isChecked(),
            environment=self.env_combo.currentText()
        )
        
        super().accept()


class ProfileDialog(QDialog):
    """Dialog for creating a new profile"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Profile")
        self.setModal(True)
        self.profile_name = None
        self.profile_description = None
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Profile name
        layout.addWidget(QLabel("Profile Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g., Production Database")
        layout.addWidget(self.name_input)
        
        # Description
        layout.addWidget(QLabel("Description (optional):"))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(80)
        self.desc_input.setPlaceholderText("Brief description of this profile")
        layout.addWidget(self.desc_input)
        
        # Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
        self.name_input.setFocus()
    
    def accept(self):
        name = self.name_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Error", "Profile name cannot be empty")
            return
        
        self.profile_name = name
        self.profile_description = self.desc_input.toPlainText().strip()
        super().accept()


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.storage = VaultStorage()
        self.vault = None
        self.password = None
        self.lock_timer = None
        self.init_ui()
        self.show_login()
    
    def init_ui(self):
        self.setWindowTitle("Qt Config Vault - Secure Configuration Manager")
        self.setMinimumSize(1000, 700)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create toolbar
        self.create_toolbar()
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Top bar with profile selector and environment filter
        top_bar = QHBoxLayout()
        
        # Profile selector
        top_bar.addWidget(QLabel("Active Profile:"))
        self.profile_combo = QComboBox()
        self.profile_combo.currentTextChanged.connect(self.on_profile_changed)
        top_bar.addWidget(self.profile_combo)
        
        # Environment filter
        top_bar.addWidget(QLabel("Environment:"))
        self.env_filter = QComboBox()
        self.env_filter.addItems(["All", "default", "development", "staging", "production"])
        self.env_filter.currentTextChanged.connect(self.refresh_config_table)
        top_bar.addWidget(self.env_filter)
        
        top_bar.addStretch()
        main_layout.addLayout(top_bar)
        
        # Search bar
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Search:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search keys and values...")
        self.search_input.textChanged.connect(self.on_search)
        search_layout.addWidget(self.search_input)
        main_layout.addLayout(search_layout)
        
        # Configuration table
        self.config_table = QTableWidget()
        self.config_table.setColumnCount(5)
        self.config_table.setHorizontalHeaderLabels(
            ["Key", "Value", "Secret", "Environment", "Updated"]
        )
        self.config_table.horizontalHeader().setStretchLastSection(True)
        self.config_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.config_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.config_table.doubleClicked.connect(self.edit_config)
        main_layout.addWidget(self.config_table)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("Add Configuration")
        self.add_btn.clicked.connect(self.add_config)
        button_layout.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton("Edit Selected")
        self.edit_btn.clicked.connect(self.edit_config)
        button_layout.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("Delete Selected")
        self.delete_btn.clicked.connect(self.delete_config)
        button_layout.addWidget(self.delete_btn)
        
        button_layout.addStretch()
        main_layout.addLayout(button_layout)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status("Ready")
        
        # Initially disable controls
        self.set_controls_enabled(False)
    
    def create_menu_bar(self):
        """Create the menu bar"""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        new_vault_action = QAction("New Vault", self)
        new_vault_action.triggered.connect(self.create_new_vault)
        file_menu.addAction(new_vault_action)
        
        open_vault_action = QAction("Open Vault", self)
        open_vault_action.triggered.connect(self.show_login)
        file_menu.addAction(open_vault_action)
        
        file_menu.addSeparator()
        
        lock_action = QAction("Lock Vault", self)
        lock_action.triggered.connect(self.lock_vault)
        file_menu.addAction(lock_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Profile menu
        profile_menu = menubar.addMenu("&Profile")
        
        new_profile_action = QAction("New Profile", self)
        new_profile_action.triggered.connect(self.create_profile)
        profile_menu.addAction(new_profile_action)
        
        delete_profile_action = QAction("Delete Current Profile", self)
        delete_profile_action.triggered.connect(self.delete_profile)
        profile_menu.addAction(delete_profile_action)
        
        profile_menu.addSeparator()
        
        export_profile_action = QAction("Export Current Profile", self)
        export_profile_action.triggered.connect(self.export_profile)
        profile_menu.addAction(export_profile_action)
        
        import_profile_action = QAction("Import Profile", self)
        import_profile_action.triggered.connect(self.import_profile)
        profile_menu.addAction(import_profile_action)
        
        # Tools menu
        tools_menu = menubar.addMenu("&Tools")
        
        change_password_action = QAction("Change Master Password", self)
        change_password_action.triggered.connect(self.change_password)
        tools_menu.addAction(change_password_action)
        
        tools_menu.addSeparator()
        
        export_vault_action = QAction("Export Vault (Plaintext)", self)
        export_vault_action.triggered.connect(self.export_vault_plaintext)
        tools_menu.addAction(export_vault_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_toolbar(self):
        """Create the toolbar"""
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        # Add actions
        add_action = QAction("Add", self)
        add_action.triggered.connect(self.add_config)
        toolbar.addAction(add_action)
        
        edit_action = QAction("Edit", self)
        edit_action.triggered.connect(self.edit_config)
        toolbar.addAction(edit_action)
        
        delete_action = QAction("Delete", self)
        delete_action.triggered.connect(self.delete_config)
        toolbar.addAction(delete_action)
        
        toolbar.addSeparator()
        
        lock_action = QAction("Lock", self)
        lock_action.triggered.connect(self.lock_vault)
        toolbar.addAction(lock_action)
    
    def show_login(self):
        """Show login dialog"""
        if not self.storage.vault_exists():
            reply = QMessageBox.question(
                self, "No Vault Found",
                "No vault found. Would you like to create one?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.create_new_vault()
            return
        
        dialog = PasswordDialog("Unlock Vault", self)
        if dialog.exec_() == QDialog.Accepted:
            try:
                self.vault = self.storage.load_vault(dialog.password)
                self.password = dialog.password
                self.load_vault_ui()
                self.update_status("Vault unlocked")
                self.start_auto_lock_timer()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to unlock vault: {str(e)}")
    
    def create_new_vault(self):
        """Create a new vault"""
        dialog = CreateVaultDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            try:
                self.vault = self.storage.create_vault(dialog.password)
                self.password = dialog.password
                
                # Create default profile
                default_profile = Profile(name="Default", description="Default profile")
                self.vault.add_profile(default_profile)
                
                # Save vault
                self.storage.save_vault(self.vault, self.password)
                
                self.load_vault_ui()
                self.update_status("New vault created")
                self.start_auto_lock_timer()
                
                QMessageBox.information(
                    self, "Success",
                    "Vault created successfully!\n\nA default profile has been created for you."
                )
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to create vault: {str(e)}")
    
    def load_vault_ui(self):
        """Load vault data into UI"""
        self.set_controls_enabled(True)
        self.refresh_profile_list()
        self.refresh_config_table()
    
    def refresh_profile_list(self):
        """Refresh the profile combo box"""
        self.profile_combo.clear()
        if self.vault:
            self.profile_combo.addItems(self.vault.profiles.keys())
            if self.vault.active_profile:
                index = self.profile_combo.findText(self.vault.active_profile)
                if index >= 0:
                    self.profile_combo.setCurrentIndex(index)
    
    def refresh_config_table(self):
        """Refresh the configuration table"""
        self.config_table.setRowCount(0)
        
        if not self.vault:
            return
        
        profile = self.vault.get_active_profile()
        if not profile:
            return
        
        # Get environment filter
        env_filter = self.env_filter.currentText()
        if env_filter == "All":
            env_filter = None
        
        # Get search query
        search_query = self.search_input.text().strip()
        
        # Get configurations
        if search_query:
            configs = profile.search_configs(search_query, env_filter)
        elif env_filter:
            configs = profile.get_by_environment(env_filter)
        else:
            configs = list(profile.configs.values())
        
        # Populate table
        for entry in configs:
            row = self.config_table.rowCount()
            self.config_table.insertRow(row)
            
            # Key
            self.config_table.setItem(row, 0, QTableWidgetItem(entry.key))
            
            # Value (masked if secret)
            value_text = "••••••••" if entry.is_secret else entry.value
            self.config_table.setItem(row, 1, QTableWidgetItem(value_text))
            
            # Is Secret
            self.config_table.setItem(row, 2, QTableWidgetItem("Yes" if entry.is_secret else "No"))
            
            # Environment
            self.config_table.setItem(row, 3, QTableWidgetItem(entry.environment))
            
            # Updated
            self.config_table.setItem(row, 4, QTableWidgetItem(entry.updated_at[:19]))
        
        self.config_table.resizeColumnsToContents()
    
    def on_profile_changed(self, profile_name):
        """Handle profile change"""
        if self.vault and profile_name:
            self.vault.set_active_profile(profile_name)
            self.refresh_config_table()
            self.save_vault()
    
    def on_search(self):
        """Handle search input change"""
        self.refresh_config_table()
    
    def add_config(self):
        """Add a new configuration"""
        if not self.vault:
            return
        
        dialog = ConfigEntryDialog(parent=self)
        if dialog.exec_() == QDialog.Accepted:
            profile = self.vault.get_active_profile()
            if profile:
                profile.add_config(dialog.result_entry)
                self.refresh_config_table()
                self.save_vault()
                self.update_status(f"Added configuration: {dialog.result_entry.key}")
    
    def edit_config(self):
        """Edit selected configuration"""
        if not self.vault:
            return
        
        row = self.config_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Warning", "Please select a configuration to edit")
            return
        
        key = self.config_table.item(row, 0).text()
        profile = self.vault.get_active_profile()
        if not profile:
            return
        
        entry = profile.get_config(key)
        if not entry:
            return
        
        dialog = ConfigEntryDialog(entry, self)
        if dialog.exec_() == QDialog.Accepted:
            # Remove old entry and add new one
            profile.remove_config(key)
            profile.add_config(dialog.result_entry)
            self.refresh_config_table()
            self.save_vault()
            self.update_status(f"Updated configuration: {dialog.result_entry.key}")
    
    def delete_config(self):
        """Delete selected configuration"""
        if not self.vault:
            return
        
        row = self.config_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Warning", "Please select a configuration to delete")
            return
        
        key = self.config_table.item(row, 0).text()
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete '{key}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            profile = self.vault.get_active_profile()
            if profile:
                profile.remove_config(key)
                self.refresh_config_table()
                self.save_vault()
                self.update_status(f"Deleted configuration: {key}")
    
    def create_profile(self):
        """Create a new profile"""
        if not self.vault:
            return
        
        dialog = ProfileDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            # Check if profile already exists
            if self.vault.get_profile(dialog.profile_name):
                QMessageBox.warning(self, "Error", "A profile with this name already exists")
                return
            
            profile = Profile(
                name=dialog.profile_name,
                description=dialog.profile_description
            )
            self.vault.add_profile(profile)
            self.refresh_profile_list()
            self.save_vault()
            self.update_status(f"Created profile: {dialog.profile_name}")
    
    def delete_profile(self):
        """Delete current profile"""
        if not self.vault:
            return
        
        profile_name = self.profile_combo.currentText()
        if not profile_name:
            return
        
        if len(self.vault.profiles) <= 1:
            QMessageBox.warning(self, "Error", "Cannot delete the last profile")
            return
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete profile '{profile_name}'?\n\n"
            "All configurations in this profile will be permanently deleted.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.vault.remove_profile(profile_name)
            self.refresh_profile_list()
            self.refresh_config_table()
            self.save_vault()
            self.update_status(f"Deleted profile: {profile_name}")
    
    def export_profile(self):
        """Export current profile"""
        if not self.vault:
            return
        
        profile_name = self.profile_combo.currentText()
        if not profile_name:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Profile",
            f"{profile_name}.vault",
            "Vault Files (*.vault);;All Files (*)"
        )
        
        if file_path:
            try:
                self.storage.export_profile(self.vault, profile_name, file_path, self.password)
                QMessageBox.information(
                    self, "Success",
                    f"Profile '{profile_name}' exported successfully to:\n{file_path}"
                )
                self.update_status(f"Exported profile: {profile_name}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export profile: {str(e)}")
    
    def import_profile(self):
        """Import a profile"""
        if not self.vault:
            return
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Import Profile",
            "",
            "Vault Files (*.vault);;All Files (*)"
        )
        
        if file_path:
            try:
                profile_dict = self.storage.import_profile(file_path, self.password)
                profile = Profile.from_dict(profile_dict)
                
                # Check if profile already exists
                if self.vault.get_profile(profile.name):
                    reply = QMessageBox.question(
                        self, "Profile Exists",
                        f"A profile named '{profile.name}' already exists.\n"
                        "Do you want to overwrite it?",
                        QMessageBox.Yes | QMessageBox.No
                    )
                    if reply != QMessageBox.Yes:
                        return
                
                self.vault.add_profile(profile)
                self.refresh_profile_list()
                self.save_vault()
                self.update_status(f"Imported profile: {profile.name}")
                
                QMessageBox.information(
                    self, "Success",
                    f"Profile '{profile.name}' imported successfully"
                )
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to import profile: {str(e)}")
    
    def export_vault_plaintext(self):
        """Export vault as plaintext JSON"""
        if not self.vault:
            return
        
        reply = QMessageBox.warning(
            self, "Warning",
            "This will export your entire vault as UNENCRYPTED plaintext JSON.\n\n"
            "This is intended for backup or debugging purposes only.\n"
            "Keep the exported file secure!\n\n"
            "Do you want to continue?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Vault (Plaintext)",
            "vault_backup.json",
            "JSON Files (*.json);;All Files (*)"
        )
        
        if file_path:
            try:
                self.storage.export_vault_plaintext(self.vault, file_path, self.password)
                QMessageBox.information(
                    self, "Success",
                    f"Vault exported successfully to:\n{file_path}\n\n"
                    "⚠️ Keep this file secure!"
                )
                self.update_status("Exported vault as plaintext")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to export vault: {str(e)}")
    
    def change_password(self):
        """Change master password"""
        if not self.vault:
            return
        
        # Get old password
        old_dialog = PasswordDialog("Enter Current Password", self)
        if old_dialog.exec_() != QDialog.Accepted:
            return
        
        # Get new password
        new_dialog = CreateVaultDialog(self)
        new_dialog.setWindowTitle("Change Master Password")
        if new_dialog.exec_() != QDialog.Accepted:
            return
        
        try:
            self.storage.change_password(self.vault, old_dialog.password, new_dialog.password)
            self.password = new_dialog.password
            QMessageBox.information(
                self, "Success",
                "Master password changed successfully"
            )
            self.update_status("Master password changed")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to change password: {str(e)}")
    
    def lock_vault(self):
        """Lock the vault"""
        self.vault = None
        self.password = None
        self.set_controls_enabled(False)
        self.config_table.setRowCount(0)
        self.profile_combo.clear()
        self.update_status("Vault locked")
        self.stop_auto_lock_timer()
    
    def save_vault(self):
        """Save vault to disk"""
        if self.vault and self.password:
            try:
                self.storage.save_vault(self.vault, self.password)
                self.reset_auto_lock_timer()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save vault: {str(e)}")
    
    def set_controls_enabled(self, enabled):
        """Enable or disable controls"""
        self.profile_combo.setEnabled(enabled)
        self.env_filter.setEnabled(enabled)
        self.search_input.setEnabled(enabled)
        self.config_table.setEnabled(enabled)
        self.add_btn.setEnabled(enabled)
        self.edit_btn.setEnabled(enabled)
        self.delete_btn.setEnabled(enabled)
    
    def update_status(self, message):
        """Update status bar"""
        self.status_bar.showMessage(message)
    
    def start_auto_lock_timer(self):
        """Start auto-lock timer (15 minutes of inactivity)"""
        if self.lock_timer:
            self.lock_timer.stop()
        
        self.lock_timer = QTimer(self)
        self.lock_timer.timeout.connect(self.auto_lock)
        self.lock_timer.start(15 * 60 * 1000)  # 15 minutes
    
    def reset_auto_lock_timer(self):
        """Reset auto-lock timer"""
        if self.lock_timer:
            self.lock_timer.stop()
            self.lock_timer.start(15 * 60 * 1000)
    
    def stop_auto_lock_timer(self):
        """Stop auto-lock timer"""
        if self.lock_timer:
            self.lock_timer.stop()
            self.lock_timer = None
    
    def auto_lock(self):
        """Auto-lock the vault after inactivity"""
        self.lock_vault()
        QMessageBox.information(
            self, "Auto-Lock",
            "Vault has been locked due to inactivity"
        )
    
    def show_about(self):
        """Show about dialog"""
        QMessageBox.about(
            self, "About Qt Config Vault",
            "<h2>Qt Config Vault</h2>"
            "<p>Version 1.0</p>"
            "<p>Secure local vault for managing application configs and secrets.</p>"
            "<p><b>Features:</b></p>"
            "<ul>"
            "<li>AES-256 encryption</li>"
            "<li>Multiple profiles</li>"
            "<li>Environment switching</li>"
            "<li>Search functionality</li>"
            "<li>Import/Export</li>"
            "<li>Auto-lock security</li>"
            "</ul>"
            "<p>Built with PyQt5 and Python</p>"
            "<p>© 2025 Max Base - MIT License</p>"
        )
    
    def closeEvent(self, event):
        """Handle window close event"""
        if self.vault:
            reply = QMessageBox.question(
                self, "Confirm Exit",
                "Are you sure you want to exit?\n\nThe vault will be locked.",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                self.save_vault()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Qt Config Vault")
    app.setOrganizationName("Qt Config Vault")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
