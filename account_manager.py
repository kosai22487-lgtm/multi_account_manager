import json
import os

class AccountManager:
    def __init__(self, accounts_file='accounts.json'):
        self.accounts_file = accounts_file
        self.data = self._load()

    def _load(self):
        """Load accounts from JSON file"""
        if os.path.exists(self.accounts_file):
            try:
                with open(self.accounts_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading accounts: {e}")
                return {"next_id": 1, "accounts": []}
        return {"next_id": 1, "accounts": []}

    def _save(self):
        """Save accounts to JSON file"""
        try:
            with open(self.accounts_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving accounts: {e}")

    def add_account(self, name, platform, phone, profile_path):
        """Add a new account"""
        account = {
            "id": self.data["next_id"],
            "name": name,
            "platform": platform,
            "phone": phone,
            "profile_path": profile_path,
            "status": "offline",
            "created_at": self._now()
        }
        self.data["accounts"].append(account)
        self.data["next_id"] += 1
        self._save()
        return account

    def remove_account(self, account_id):
        """Remove an account by ID"""
        self.data["accounts"] = [
            a for a in self.data["accounts"] if a["id"] != account_id
        ]
        self._save()

    def update_account(self, account_id, **kwargs):
        """Update account fields"""
        for account in self.data["accounts"]:
            if account["id"] == account_id:
                account.update(kwargs)
                self._save()
                return account
        return None

    def get_all(self):
        """Get all accounts"""
        return self.data["accounts"]

    def get_by_id(self, account_id):
        """Get account by ID"""
        for account in self.data["accounts"]:
            if account["id"] == account_id:
                return account
        return None

    def get_by_platform(self, platform):
        """Get accounts by platform"""
        return [a for a in self.data["accounts"] if a["platform"] == platform]

    def count(self):
        """Get total account count"""
        return len(self.data["accounts"])

    def _now(self):
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
