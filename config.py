import os
import logging
from logging.handlers import RotatingFileHandler

# Directorio base del proyecto
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Configuración de la base de datos SQLite
SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "banco.db")}'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Clave secreta para sesiones Flask
SECRET_KEY = 'clave-secreta-examen-3er-parcial-2024'

# Configuración de logging
LOG_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

def setup_logging(app):
    """Configura el sistema de logging para auditoría."""
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler para archivo
    file_handler = RotatingFileHandler(
        os.path.join(LOG_DIR, 'banco.log'),
        maxBytes=1024 * 1024,  # 1 MB
        backupCount=10
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)
    
    # Handler para consola
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.DEBUG)
    
    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(logging.DEBUG)
