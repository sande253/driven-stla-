import os


class BaseConfig:
    APP_NAME = "DRIVEN"
    SECRET_KEY = os.environ.get("DRIVEN_SECRET_KEY", "driven-dev-secret")
    JSON_SORT_KEYS = False
    SEND_FILE_MAX_AGE_DEFAULT = 3600
    TEMPLATES_AUTO_RELOAD = False
    DEFAULT_HOST = os.environ.get("DRIVEN_HOST", "127.0.0.1")
    DEFAULT_PORT = int(os.environ.get("DRIVEN_PORT", "5010"))
    DASHBOARD_REGION_LIMIT = int(os.environ.get("DRIVEN_DASHBOARD_LIMIT", "12"))
    ANALYTICS_TABLE_LIMIT = int(os.environ.get("DRIVEN_ANALYTICS_TABLE_LIMIT", "30"))
    API_DEFAULT_LIMIT = int(os.environ.get("DRIVEN_API_DEFAULT_LIMIT", "50"))
    API_MAX_LIMIT = int(os.environ.get("DRIVEN_API_MAX_LIMIT", "250"))


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    ENV_NAME = "development"
    TEMPLATES_AUTO_RELOAD = True


class ProductionConfig(BaseConfig):
    DEBUG = False
    ENV_NAME = "production"


def get_config():
    env_name = os.environ.get("DRIVEN_ENV", "development").lower()
    if env_name == "production":
        return ProductionConfig
    return DevelopmentConfig
