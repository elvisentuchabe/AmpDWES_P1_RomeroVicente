import os
from app import create_app

settings_module = os.getenv('APP_SETTINGS_MODULE', 'config.default')
app = create_app(settings_module)