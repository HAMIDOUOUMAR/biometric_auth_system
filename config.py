"""
Configuration du système d'authentification biométrique
"""
import os
from pathlib import Path

# Chemins de base
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
FACE_ENCODINGS_DIR = DATA_DIR / "face_encodings"

# Créer les répertoires s'ils n'existent pas
for directory in [DATA_DIR, LOGS_DIR, FACE_ENCODINGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Base de données
DATABASE_PATH = DATA_DIR / "biometric_data.db"

# Configuration de sécurité
ENCRYPTION_KEY_FILE = DATA_DIR / ".encryption_key"
SALT_ROUNDS = 12

# Configuration de reconnaissance faciale
FACE_RECOGNITION_TOLERANCE = 0.6  # Plus bas = plus strict (0.4-0.6 recommandé)
FACE_DETECTION_MODEL = "hog"  # Options: "hog" (rapide) ou "cnn" (précis mais lent)
FACE_ENCODINGS_MODEL = "large"  # Options: "large" ou "small"

# Configuration de la caméra
CAMERA_INDEX = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 30

# Configuration de l'API
API_HOST = "0.0.0.0"
API_PORT = 5000
API_DEBUG = True
API_SECRET_KEY = os.environ.get("API_SECRET_KEY", "dev-secret-key-change-in-production")

# Configuration des logs
LOG_FILE = LOGS_DIR / "system.log"
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Configuration UI
UI_WINDOW_TITLE = "Système d'Authentification Biométrique"
UI_WINDOW_WIDTH = 800
UI_WINDOW_HEIGHT = 600

# Limites de sécurité
MAX_AUTHENTICATION_ATTEMPTS = 3
LOCKOUT_DURATION_MINUTES = 15
SESSION_TIMEOUT_MINUTES = 30

# Configuration des notifications
ENABLE_EMAIL_NOTIFICATIONS = False
ENABLE_SMS_NOTIFICATIONS = False

# Mode de développement
DEBUG_MODE = True

# Qualité d'image minimale
MIN_FACE_WIDTH = 100  # pixels
MIN_FACE_HEIGHT = 100  # pixels
MIN_IMAGE_QUALITY = 70  # 0-100

# Configuration multimodale
REQUIRE_MULTIPLE_BIOMETRICS = False  # Si True, nécessite au moins 2 types
BIOMETRIC_TYPES = ["face", "fingerprint"]  # Types disponibles

# Backup et maintenance
AUTO_BACKUP_ENABLED = True
BACKUP_INTERVAL_HOURS = 24
DATA_RETENTION_DAYS = 365

# Performance
MAX_CONCURRENT_AUTHENTICATIONS = 10
CACHE_FACE_ENCODINGS = True

print(f"✅ Configuration chargée depuis: {BASE_DIR}")
print(f"📁 Base de données: {DATABASE_PATH}")
print(f"🔐 Mode sécurisé: {'Activé' if not DEBUG_MODE else 'Développement'}")