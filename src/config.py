import os, json, logging, sys, secrets
from dataclasses import dataclass
from dotenv import load_dotenv
from logging.handlers import TimedRotatingFileHandler
from urllib import parse
"""
https://pypi.org/project/python-dotenv/
By default, load_dotenv() will:

Look for a .env file in the same directory as the Python script (or higher up the directory tree).
Read each key-value pair and add it to os.environ.
Not override an environment variable that is already set, unless you explicitly pass override=True.
"""
load_dotenv()
class ConfigSingleton(type): # Inherit from "type" in order to gain access to method __call__
    __registry = {}
    def __call__(cls, *args, **kwargs):
        registry = type(cls).__registry
        if cls not in registry:
              registry[cls] = (super().__call__(*args, **kwargs), args, kwargs)
        elif registry[cls][1] != args or registry(cls)[2] != kwargs:
              raise TypeError(f"Class already initialized with different arguments!")
        return registry[cls][0]
@dataclass(frozen=True)
class Config:
    with open('/etc/pythonrestapi_config.json', 'r') as f:
        config = json.load(f)
    LOGLEVEL = config['LOGLEVEL']
    SECRET_KEY = config["SECRET_KEY"] or "you-will-never-guess"
    JWT_SECRET_KEY = config["JWT_SECRET_KEY"] if "JWT_SECRET_KEY" in config and len(config["JWT_SECRET_KEY"]) >= 64 else secrets.token_hex(64)
    SQLALCHEMY_DATABASE_URI = f"postgresql+psycopg://{os.environ.get('DB_USERNAME')}:{parse.quote(os.environ.get('DB_PASSWORD'))}@{config['DB_HOST']}:{config['DB_PORT']}/{config['DB_DATABASE']}"
    POSTGRESQL_DATABASE_URI = f"postgresql://{os.environ.get('DB_USERNAME')}:{parse.quote(os.environ.get('DB_PASSWORD'))}@{config['DB_HOST']}:{config['DB_PORT']}/{config['DB_DATABASE']}"
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
    """
    https://docs.python.org/3/library/logging.html
    The level parameter now accepts a string representation of the level such as ‘INFO’ as an alternative to the integer constants such as INFO.
    """
    logging.getLogger("httpx").setLevel(logging.WARNING)
    """
    https://realpython.com/python-modulo-string-formatting/#fine-tune-your-output-with-conversion-flags
    -	Justification of values that are shorter than the specified field width
    The Hyphen-Minus Flag (-)
    When a formatted value is shorter than the specified field width, it’s usually right-justified in the field. The hyphen-minus (-) flag causes the value to be left-justified in the specified field instead.
    """
    if os.environ.get('ENVIRONMENT') == "development" or os.environ.get('ENVIRONMENT') == "test":
        logging.basicConfig(filename='/var/log/pythonrestapi/log', filemode='w', format='%(asctime)s %(levelname)-8s %(message)s', level=LOGLEVEL, datefmt='%Y-%m-%d %H:%M:%S')
    else:
        logging.basicConfig(handlers=[
            TimedRotatingFileHandler(filename='/var/log/pythonrestapi/log', when='d', interval=1, backupCount=3),
            logging.StreamHandler(sys.stdout)
        ], format='%(asctime)s %(levelname)-8s %(message)s', level=LOGLEVEL, datefmt='%Y-%m-%d %H:%M:%S')

config = Config()