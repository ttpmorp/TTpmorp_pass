"""
Configuration settings for ttpmorp_pass
"""

import os

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ttpmorp_pass-dev-secret-key'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_EXPIRATION_HOURS = 24
    
    # Rate limiting
    RATELIMIT_STORAGE_URI = os.environ.get('REDIS_URL', 'memory://')
    RATELIMIT_STRATEGY = 'fixed-window'
    RATELIMIT_DEFAULT = "100 per minute"

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DEV_DATABASE_URL') or \
        'mysql+pymysql://ttpmorp_pass_user:ttpmorp_pass_password@localhost/ttpmorp_pass'
    ENCRYPTION_KEY = os.environ.get('DEV_ENCRYPTION_KEY') or 'ttpmorp_pass-dev-encryption-key-32b'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY')
    
    # Stricter rate limiting in production
    RATELIMIT_DEFAULT = "60 per minute"

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    ENCRYPTION_KEY = 'test-encryption-key-32bytes-long!'
    JWT_EXPIRATION_HOURS = 1

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
