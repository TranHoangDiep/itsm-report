"""
Application Configuration
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    
    # ITSM Configuration
    ITSM_API_URL = os.getenv('ITSM_API_URL', '')
    ITSM_API_TOKEN = os.getenv('ITSM_API_TOKEN', '')
    ITSM_AUTH_TYPE = os.getenv('ITSM_AUTH_TYPE', 'token')
    
    # Managed Entities
    MANAGED_CUSTOMERS = [c.strip() for c in os.getenv('MANAGED_CUSTOMERS', '').split(',') if c.strip()]
    
    # ManageEngine Source Database (Direct Access)
    ME_DB_HOST = os.getenv('ME_DB_HOST', 'localhost')
    ME_DB_PORT = int(os.getenv('ME_DB_PORT', 5432))
    ME_DB_NAME = os.getenv('ME_DB_NAME', 'servicedesk')
    ME_DB_USER = os.getenv('ME_DB_USER', 'postgres')
    ME_DB_PASSWORD = os.getenv('ME_DB_PASSWORD', '')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'logs/itsm-reporting.log')
    
    # API Settings
    API_RATE_LIMIT = int(os.getenv('API_RATE_LIMIT', 100))
    API_RATE_LIMIT_PERIOD = int(os.getenv('API_RATE_LIMIT_PERIOD', 60))
    
    # Report Settings
    DEFAULT_REPORT_FORMAT = os.getenv('DEFAULT_REPORT_FORMAT', 'json')
    MAX_EXPORT_RECORDS = int(os.getenv('MAX_EXPORT_RECORDS', 10000))

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'sqlite:///itsm_tickets_dev.db'
    )
    SQLALCHEMY_ECHO = True

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'postgresql://user:password@localhost/itsm_tickets'
    )
    SQLALCHEMY_ECHO = False

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
