import os
from datetime import timedelta

class Config:
    """Application configuration"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-change-in-production'
    
    # File upload settings
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'uploads'
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max file size
    
    # CMS Provider Settings
    PRIMARY_CMS_PROVIDER = os.environ.get('PRIMARY_CMS_PROVIDER') or 'filevine'
    
    # FileVine API settings
    FILEVINE_API_URL = os.environ.get('FILEVINE_API_URL') or 'https://api.filevineapp.ca'
    FILEVINE_API_KEY = os.environ.get('FILEVINE_API_KEY')
    FILEVINE_ORG_ID = os.environ.get('FILEVINE_ORG_ID')
    FILEVINE_USER_ID = os.environ.get('FILEVINE_USER_ID')
    
    # Clio API settings
    CLIO_API_URL = os.environ.get('CLIO_API_URL') or 'https://app.clio.com/api/v4'
    CLIO_API_KEY = os.environ.get('CLIO_API_KEY')
    CLIO_ACCESS_TOKEN = os.environ.get('CLIO_ACCESS_TOKEN')
    
    # Litify API settings
    LITIFY_API_URL = os.environ.get('LITIFY_API_URL') or 'https://api.litify.com/v1'
    LITIFY_API_KEY = os.environ.get('LITIFY_API_KEY')
    LITIFY_ORG_ID = os.environ.get('LITIFY_ORG_ID')
    
    # Gemini API settings
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    
    # Database settings (for storing processing results)
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///lua_legal_meetings.db'
    
    # Redis settings (for caching and task queue)
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379'
    
    # Session settings
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'
    
    # Meeting processing settings
    SUPPORTED_AUDIO_FORMATS = [
        'audio/mpeg', 'audio/mp3', 'audio/wav', 'audio/m4a', 
        'audio/ogg', 'audio/webm', 'audio/flac'
    ]
    
    # Task settings
    TASK_PRIORITY_MAPPING = {
        'urgent': 1,
        'high': 2,
        'normal': 3,
        'low': 4
    }
    
    # CMS field mappings (generic)
    CMS_FIELD_MAPPINGS = {
        'meeting_date': 'meeting_date',
        'participants': 'participants',
        'summary': 'summary',
        'action_items': 'action_items',
        'deadlines': 'deadlines'
    }
    
    # Application branding
    APP_NAME = 'Lua Legal Meeting Tool'
    APP_DESCRIPTION = 'AI-powered legal meeting transcription and CMS integration'
    APP_VERSION = '1.0.0'
    
    @classmethod
    def get_config_dict(cls) -> dict:
        """Get configuration as dictionary"""
        config_dict = {}
        for key in dir(cls):
            if not key.startswith('_') and key.isupper():
                config_dict[key] = getattr(cls, key)
        return config_dict
    
    @classmethod
    def validate_config(cls):
        """Validate configuration"""
        required_keys = ['GEMINI_API_KEY']
        missing_keys = [key for key in required_keys if not getattr(cls, key)]
        
        if missing_keys:
            raise ValueError(f"Missing required configuration: {missing_keys}")
    
    @classmethod
    def get_available_cms_providers(cls) -> list:
        """Get list of CMS providers with valid configuration"""
        providers = []
        
        # Check FileVine
        if cls.FILEVINE_API_KEY and cls.FILEVINE_ORG_ID and cls.FILEVINE_USER_ID:
            providers.append('filevine')
        
        # Check Clio
        if cls.CLIO_ACCESS_TOKEN:
            providers.append('clio')
        
        # Check Litify
        if cls.LITIFY_API_KEY and cls.LITIFY_ORG_ID:
            providers.append('litify')
        
        return providers
        """Validate that required configuration is present"""
        required_vars = [
            'FILEVINE_API_KEY',
            'FILEVINE_ORG_ID', 
            'FILEVINE_USER_ID',
            'GEMINI_API_KEY'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.environ.get(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    
class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    
class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
} 