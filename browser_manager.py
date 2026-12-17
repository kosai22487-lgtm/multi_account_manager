import os
import subprocess
import platform
import shutil
import json

class BrowserManager:
    def __init__(self, config_file='config.json'):
        self.config = self._load_config(config_file)
        self.profiles_dir = self.config.get('profiles_dir', 'profiles')
        self._ensure_profiles_dir()

    def _load_config(self, config_file):
        """Load config from JSON"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}

    def _ensure_profiles_dir(self):
        """Ensure profiles directory exists"""
        if not os.path.exists(self.profiles_dir):
            os.makedirs(self.profiles_dir)

    def get_chrome_path(self):
        """Get Chrome executable path based on OS"""
        system = platform.system().lower()
        
        if system == 'windows':
            # Try both Program Files paths
            paths = [
                self.config['chrome_paths']['windows'],
                self.config['chrome_paths']['windows_x86']
            ]
            for path in paths:
                if os.path.exists(path):
                    return path
            # Try registry/find
            return "chrome.exe"
        
        elif system == 'darwin':  # Mac
            path = self.config['chrome_paths']['mac']
            if os.path.exists(path):
                return path
            return "google-chrome"
        
        else:  # Linux
            path = self.config['chrome_paths']['linux']
            if os.path.exists(path):
                return path
            # Try alternative names
            for name in ['google-chrome', 'chromium', 'chromium-browser']:
                if shutil.which(name):
                    return name
            return "google-chrome"

    def get_profile_path(self, profile_name):
        """Get full profile path"""
        return os.path.abspath(os.path.join(self.profiles_dir, profile_name))

    def create_profile(self, profile_name):
        """Create a new Chrome profile folder"""
        profile_path = self.get_profile_path(profile_name)
        if not os.path.exists(profile_path):
            os.makedirs(profile_path, exist_ok=True)
            print(f"Profile created: {profile_path}")
        else:
            print(f"Profile already exists: {profile_path}")
        return profile_path

    def delete_profile(self, profile_name):
        """Delete a Chrome profile folder"""
        profile_path = self.get_profile_path(profile_name)
        if os.path.exists(profile_path):
            try:
                shutil.rmtree(profile_path)
                print(f"Profile deleted: {profile_path}")
                return True
            except Exception as e:
                print(f"Error deleting profile: {e}")
                return False
        return False

    def launch_browser(self, profile_name, url=None):
        """Launch Chrome with a specific profile"""
        chrome_path = self.get_chrome_path()
        profile_path = self.get_profile_path(profile_name)
        
        # Ensure profile exists
        self.create_profile(profile_name)
        
        # Build command
        cmd = [
            chrome_path,
            f"--user-data-dir={profile_path}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-features=Translate",
        ]
        
        if url:
            cmd.append(url)
        
        try:
            # Launch in background (non-blocking)
            subprocess.Popen(cmd)
            print(f"Browser launched: {profile_name}")
            return True
        except Exception as e:
            print(f"Error launching browser: {e}")
            return False

    def list_profiles(self):
        """List all profiles"""
        if not os.path.exists(self.profiles_dir):
            return []
        return [d for d in os.listdir(self.profiles_dir) 
                if os.path.isdir(os.path.join(self.profiles_dir, d))]

    def is_profile_running(self, profile_name):
        """Check if a profile is currently running (Windows only)"""
        if platform.system().lower() != 'windows':
            return False
        
        try:
            profile_path = self.get_profile_path(profile_name)
            result = subprocess.run(
                ['tasklist', '/FI', 'IMAGENAME eq chrome.exe', '/FO', 'CSV'],
                capture_output=True, text=True, timeout=5
            )
            return profile_name in result.stdout
        except Exception:
            return False
