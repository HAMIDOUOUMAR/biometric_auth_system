# ===== database/__init__.py =====
"""
Module de gestion de la base de données
"""
from database.db_manager import DatabaseManager

__all__ = ['DatabaseManager']

# ===== biometric/__init__.py =====
"""
Modules biométriques
"""
from biometric.face_recognition_module import FaceRecognitionModule
from biometric.fingerprint_module import FingerprintModule

__all__ = ['FaceRecognitionModule', 'FingerprintModule']

# ===== security/__init__.py =====
"""
Modules de sécurité
"""
from security.encryption import EncryptionManager
from security.authentication import BiometricAuthenticator

__all__ = ['EncryptionManager', 'BiometricAuthenticator']

# ===== api/__init__.py =====
"""
API REST Flask
"""
from api.flask_api import app

__all__ = ['app']

# ===== ui/__init__.py =====
"""
Interface utilisateur
"""
from ui.main_ui import BiometricAuthUI

__all__ = ['BiometricAuthUI']

# ===== utils/__init__.py =====
"""
Utilitaires
"""
# Ce fichier peut rester vide pour l'instant
__all__ = []