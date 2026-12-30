# config.py

import os
import json
import logging
import logging.handlers
from pathlib import Path

DEFAULT_CONFIG = {
    'api_key': '',
    'language': 'zh_CN',
    'download_dir': os.path.join(os.path.expanduser('~'), 'Pictures', 'CivitAI'),
    'request_delay': 0.5,
    'max_retries': 3,
    'log_level': 'INFO',
    'log_dir': os.path.join(os.path.expanduser('~'), '.civitai_downloader', 'logs'),
    'proxy_enabled': False,
    'proxy_type': 'HTTP',
    'proxy_host': '',
    'proxy_port': '',
    'proxy_auth': False,
    'proxy_username': '',
    'proxy_password': '',
    'pause_enabled': False,
    'pause_after_files': 10,
    'pause_duration': 5,
    'show_thumbnails': False,
    'cache_dir': os.path.join(os.path.expanduser('~'), '.civitai_downloader', 'cache'),
    'max_cache_size': 500,  # MB
    'model_download_threads': 4,
    'model_mirror_enabled': True,
    'site_domain': 'civitai.com',
}

VALID_DOMAINS = ['civitai.com', 'civitai.red']

class Configuration:
    def __init__(self):
        self._data = DEFAULT_CONFIG.copy()

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value):
        self._data[key] = value

    def update(self, new_data):
        self._data.update(new_data)

    def __getitem__(self, key):
        return self._data[key]

    def __setitem__(self, key, value):
        self._data[key] = value

    def __contains__(self, key):
        return key in self._data

    def __str__(self):
        return str(self._data)

    def get_proxies(self):
        """Get proxies dictionary for requests."""
        if not self.get('proxy_enabled') or not self.get('proxy_host'):
            return None

        proxy_type = self.get('proxy_type', 'HTTP').lower()
        host = self.get('proxy_host')
        port = self.get('proxy_port')
        
        if not port:
            return None
            
        auth_str = ""
        if self.get('proxy_auth') and self.get('proxy_username'):
            username = self.get('proxy_username')
            password = self.get('proxy_password', '')
            auth_str = f"{username}:{password}@"

        if proxy_type == 'socks5':
            protocol = 'socks5h'
        else:
            protocol = 'http'

        proxy_url = f"{protocol}://{auth_str}{host}:{port}"
        
        return {
            'http': proxy_url,
            'https': proxy_url
        }

config = Configuration()

def get_site_base_url():
    domain = config.get('site_domain', 'civitai.com')
    return f"https://{domain}"

def get_image_cdn_domain():
    return "image.civitai.com"

def get_image_cdn_base():
    return "https://image.civitai.com"

def prompt_for_config():
    print("\n=== CivitAI Downloader Configuration ===")
    api_key = input("Please enter your CivitAI API key: ").strip()

    while not api_key:
        print("Error: API key cannot be empty. It's required for accessing CivitAI.")
        api_key = input("Please enter your CivitAI API key: ").strip()

    default_dir = os.path.join(os.path.expanduser('~'), 'Pictures', 'CivitAI')
    print(f"\nDefault download directory: {default_dir}")
    custom_dir = input("Press Enter to accept or type a custom path: ").strip()
    download_dir = custom_dir if custom_dir else default_dir

    return {
        'api_key': api_key,
        'download_dir': download_dir
    }

def save_config(config_data, config_file):
    try:
        with open(config_file, 'w') as f:
            json.dump(config_data, f, indent=4)
        print(f"Configuration saved to {config_file}")
        return True
    except Exception as e:
        print(f"Error saving configuration: {e}")
        return False

def init_config(config_path=None):
    if config_path:
        config_file = Path(config_path)
    else:
        config_dir = Path(os.path.expanduser('~'), '.civitai_downloader')
        config_file = config_dir / 'config.json'
        config_dir.mkdir(parents=True, exist_ok=True)

    print(f"Looking for config file at: {config_file}")

    need_user_input = False
    if config_file.exists():
        try:
            print("Found existing config file, loading...")
            with open(config_file, 'r') as f:
                loaded_config = json.load(f)
                print(f"Loaded config contents: {loaded_config}")
                if loaded_config:
                    config.update(loaded_config)
                    print(f"Updated config: {config}")

            if not config.get('api_key'):
                print("API key missing in configuration file.")
                need_user_input = True

        except Exception as e:
            print(f"Error loading configuration: {e}")
            need_user_input = True
    else:
        print("No configuration file found. Setting up initial configuration...")
        need_user_input = True

    if need_user_input:
        user_inputs = prompt_for_config()
        config.update(user_inputs)
        save_config(config._data, config_file)

    os.makedirs(config['download_dir'], exist_ok=True)
    os.makedirs(config['log_dir'], exist_ok=True)

    return config

def setup_logging():
    log_dir = Path(config['log_dir'])
    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    console = logging.StreamHandler()
    log_level = getattr(logging, config['log_level'])
    console.setLevel(log_level)
    console_format = logging.Formatter('%(levelname)s: %(message)s')
    console.setFormatter(console_format)
    logger.addHandler(console)

    log_file = log_dir / 'civitai_downloader.log'
    file_handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=5*1024*1024, backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_format = logging.Formatter('%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s')
    file_handler.setFormatter(file_format)
    logger.addHandler(file_handler)

    logging.debug(f"Logging level set to {config['log_level']}")
    return logger

def create_direct_config():
    config_dir = Path(os.path.expanduser('~'), '.civitai_downloader')
    config_file = config_dir / 'config.json'
    config_dir.mkdir(parents=True, exist_ok=True)

    api_key = input("Please enter your CivitAI API key: ").strip()
    while not api_key:
        print("Error: API key cannot be empty. It's required for accessing CivitAI.")
        api_key = input("Please enter your CivitAI API key: ").strip()

    simple_config = {
        'api_key': api_key,
        'download_dir': os.path.join(os.path.expanduser('~'), 'Pictures', 'CivitAI')
    }

    try:
        with open(config_file, 'w') as f:
            json.dump(simple_config, f, indent=4)
        print(f"Configuration saved to {config_file}")
        return True
    except Exception as e:
        print(f"Error saving configuration: {e}")
        return False

    try:
        with open(config_file, 'w') as f:
            json.dump(simple_config, f, indent=4)
        print(f"Configuration saved to {config_file}")
        return True
    except Exception as e:
        print(f"Error saving configuration: {e}")
        return False

    # Create a basic configuration
    simple_config = {
        'api_key': api_key,
        'download_dir': os.path.join(os.path.expanduser('~'), 'Pictures', 'CivitAI')
    }

    # Save the configuration
    try:
        with open(config_file, 'w') as f:
            json.dump(simple_config, f, indent=4)
        print(f"Configuration saved to {config_file}")
        return True
    except Exception as e:
        print(f"Error saving configuration: {e}")
        return False
