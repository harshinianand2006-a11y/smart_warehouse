import os

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'development-only')
    JSON_SORT_KEYS = False
