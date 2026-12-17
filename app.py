import sys
import os
import json
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QPushButton, QLabel, QLineEdit, QComboBox,
    QDialog, QMessageBox, QFrame, QScrollArea, QInputDialog
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QColor

from account_manager import AccountManager
from browser_manager import BrowserManager


class AccountCard(QFrame):
    """Single account card in grid"""
    def __init__(self, account, on_open, on_edit, on_delete):
        super().__init__()
        self.account = account
        self.on_open = on_open
        self.on_edit = on_edit
        self.on_delete = on_delete
        self._setup_ui()

    def _setup_ui(self):
        self.setFrameShape(QFrame.Shape.Box)
        self.setFixedSize(200, 130)
        self.setStyleSheet("""
            AccountCard {
                background-color: #1e293b;
                border: 2px solid #334155;
                border-radius: 8px;
            }
            AccountCard:hover {
                border: 2px solid #14b8a6;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)

        # Platform badge + Name
        header = QHBoxLayout()
        
        platform_colors = {
            'telegram': '#0088cc',
            'whatsapp': '#25D366',
            'facebook': '#0084FF',
            'line': '#00C300'
        }
        color = platform_colors.get(self.account['platform'], '#6b7280')
        
        platform_label = QLabel(self.account['platform'].upper()[:2])
        platform_label.setStyleSheet(f"""
            background-color: {color};
            color: white;
            font-weight: bold;
            border-radius: 4px;
            padding: 2px 6px;
            font-size: 10px;
        """)
        platform_label.setFixedWidth(35)
        header.addWidget(platform_label)
        
        name_label = QLabel(self.account['name'][:15])
        name_label.setStyleSheet("color: #e2e8f0; font-weight: bold; font-size: 11px;")
        header.addWidget(name_label)
        header.addStretch()
        
        layout.addLayout(header)

        # Phone number
        phone_label = QLabel(self.account.get('phone', 'No phone'))
        phone_label.setStyleSheet("color: #94a3b8; font-size: 10px;")
        layout.addWidget(phone_label)

        # Status
        status = self.account.get('status', 'offline')
        status_color = '#10b981' if status == 'active' else '#6b7280'
        status_label = QLabel(f"● {status.upper()}")
        status_label.setStyleSheet(f"color: {status_color}; font-size: 10px; font-weight: bold;")
        layout.addWidget(status_label)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(3)
        
        open_btn = QPushButton("Open")
        open_btn.setStyleSheet("""
            QPushButton {
                background-color: #14b8a6;
                color: white;
                border-radius: 4px;
                padding: 4px;
                font-size: 10px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0d9488; }
        """)
        open_btn.clicked.connect(lambda: self.on_open(self.account))
        btn_layout.addWidget(open_btn)

        edit_btn = QPushButton("Edit")
        edit_btn.setFixedWidth(40)
        edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #475569;
                color: white;
                border-radius: 4px;
                font-size: 10px;
            }
            QPushButton:hover { background-color: #64748b; }
        """)
        edit_btn.clicked.connect(lambda: self.on_edit(self.account))
        btn_layout.addWidget(edit_btn)

        del_btn = QPushButton("Delete")
        del_btn.setFixedWidth(50)
        del_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                color: white;
                border-radius: 4px;
                font-size: 10px;
            }
            QPushButton:hover { background-color: #b91c1c; }
        """)
        del_btn.clicked.connect(lambda: self.on_delete(self.account))
        btn_layout.addWidget(del_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)


class AddAccountDialog(QDialog):
    """Dialog to add a new account"""
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.result_data = None
        self._setup_ui()

    def _setup_ui(self):
        self.setWindowTitle("Add Account")
        self.setFixedSize(400, 300)
        self.setStyleSheet("""
            QDialog {
                background-color: #0f172a;
            }
            QLabel {
                color: #e2e8f0;
                font-size: 12px;
            }
            QLineEdit, QComboBox {
                background-color: #1e293b;
                color: #e2e8f0;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 8px;
                font-size: 12px;
            }
            QPushButton {
                background-color: #14b8a6;
                color: white;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover { background-color: #0d9488; }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(10)

        layout.addWidget(QLabel("Account Name:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g., Client A - Telegram")
        layout.addWidget(self.name_input)

        layout.addWidget(QLabel("Platform:"))
        self.platform_combo = QComboBox()
        for p in self.config.get('platforms', []):
            self.platform_combo.addItem(p['name'], p['id'])
        layout.addWidget(self.platform_combo)

        layout.addWidget(QLabel("Phone Number:"))
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("e.g., +95 9xxx xxx xxx")
        layout.addWidget(self.phone_input)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("background-color: #475569;")
        cancel_btn.clicked.connect(self.reject)
        
        ok_btn = QPushButton("Add Account")
        ok_btn.clicked.connect(self._on_ok)
        
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(ok_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def _on_ok(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Account name is required!")
            return
        
        platform = self.platform_combo.currentData()
        phone = self.phone_input.text().strip()
        
        self.result_data = {
            "name": name,
            "platform": platform,
            "phone": phone
        }
        self.accept()


class MainWindow(QMainWindow):
    """Main application window"""
    def __init__(self):
        super().__init__()
        self.config = self._load_config()
        self.account_manager = AccountManager()
        self.browser_manager = BrowserManager()
        
        self._setup_ui()
        self._refresh_grid()

    def _load_config(self):
        try:
            with open('config.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            return {"platforms": []}

    def _setup_ui(self):
        self.setWindowTitle(self.config.get('app_name', 'Multi Account Manager'))
        self.resize(self.config.get('window_width', 1400), self.config.get('window_height', 900))
        self.setStyleSheet("background-color: #0f172a;")

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # Title bar
        title_layout = QHBoxLayout()
        
        title = QLabel(f"{self.config.get('app_name', 'Multi Account Manager')}")
        title.setStyleSheet("color: #14b8a6; font-size: 20px; font-weight: bold;")
        title_layout.addWidget(title)
        
        title_layout.addStretch()
        
        self.count_label = QLabel("0 / 30 Accounts")
        self.count_label.setStyleSheet("color: #94a3b8; font-size: 14px;")
        title_layout.addWidget(self.count_label)
        
        main_layout.addLayout(title_layout)

        # Action buttons
        action_layout = QHBoxLayout()
        action_layout.setSpacing(10)

        add_btn = QPushButton("+ Add Account")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #14b8a6;
                color: white;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #0d9488; }
        """)
        add_btn.clicked.connect(self._add_account)
        action_layout.addWidget(add_btn)

        open_all_btn = QPushButton("Open All")
        open_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #2563eb; }
        """)
        open_all_btn.clicked.connect(self._open_all)
        action_layout.addWidget(open_all_btn)

        action_layout.addStretch()
        main_layout.addLayout(action_layout)

        # Scroll area for grid
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: #0f172a;
                border: none;
            }
        """)

        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(15)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        scroll.setWidget(self.grid_widget)

        main_layout.addWidget(scroll)

    def _refresh_grid(self):
        while self.grid_layout.count():
            child = self.grid_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        accounts = self.account_manager.get_all()
        cols = self.config.get('grid_columns', 6)

        for i, account in enumerate(accounts):
            card = AccountCard(
                account,
                on_open=self._open_account,
                on_edit=self._edit_account,
                on_delete=self._delete_account
            )
            row = i // cols
            col = i % cols
            self.grid_layout.addWidget(card, row, col)

        self.count_label.setText(f"{len(accounts)} / {self.config.get('max_accounts', 30)} Accounts")

    def _add_account(self):
        if self.account_manager.count() >= self.config.get('max_accounts', 30):
            QMessageBox.warning(self, "Limit Reached", "Maximum accounts reached!")
            return

        dialog = AddAccountDialog(self.config, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.result_data
            next_id = self.account_manager.data['next_id']
            profile_name = f"profile_{next_id}"
            
            self.browser_manager.create_profile(profile_name)
            
            self.account_manager.add_account(
                name=data['name'],
                platform=data['platform'],
                phone=data['phone'],
                profile_path=f"profiles/{profile_name}"
            )
            
            self._refresh_grid()

    def _open_account(self, account):
        profile_name = os.path.basename(account['profile_path'])
        
        platform_url = None
        for p in self.config.get('platforms', []):
            if p['id'] == account['platform']:
                platform_url = p['url']
                break
        
        success = self.browser_manager.launch_browser(profile_name, platform_url)
        if success:
            self.account_manager.update_account(account['id'], status='active')
            self._refresh_grid()
        else:
            QMessageBox.warning(self, "Error", "Failed to launch browser!")

    def _edit_account(self, account):
        new_name, ok = QInputDialog.getText(
            self, "Edit Account", "Account Name:",
            text=account['name']
        )
        if ok and new_name.strip():
            self.account_manager.update_account(account['id'], name=new_name.strip())
            self._refresh_grid()

    def _delete_account(self, account):
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete '{account['name']}'?\nProfile folder will also be deleted.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            profile_name = os.path.basename(account['profile_path'])
            self.browser_manager.delete_profile(profile_name)
            self.account_manager.remove_account(account['id'])
            self._refresh_grid()

    def _open_all(self):
        accounts = self.account_manager.get_all()
        if not accounts:
            QMessageBox.information(self, "Info", "No accounts to open!")
            return
        
        reply = QMessageBox.question(
            self, "Open All",
            f"Open all {len(accounts)} accounts in browser?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            for account in accounts:
                self._open_account(account)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
