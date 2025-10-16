"""
Gestionnaire de base de données SQLite pour le système biométrique
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
import sys
import os

# Ajouter le répertoire parent au path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

try:
    import config
except ImportError:
    # Configuration par défaut si config.py n'est pas trouvé
    class config:
        DATABASE_PATH = Path("data/biometric_data.db")
        DATA_DIR = Path("data")
        DATA_DIR.mkdir(parents=True, exist_ok=True)

class DatabaseManager:
    def __init__(self, db_path=None):
        self.db_path = db_path or config.DATABASE_PATH
        self.connection = None
        self.cursor = None
        
    def connect(self):
        """Établir la connexion à la base de données"""
        try:
            self.connection = sqlite3.connect(str(self.db_path))
            self.connection.row_factory = sqlite3.Row
            self.cursor = self.connection.cursor()
            print(f"✅ Connexion à la base de données établie: {self.db_path}")
        except sqlite3.Error as e:
            print(f"❌ Erreur de connexion: {e}")
            raise
    
    def disconnect(self):
        """Fermer la connexion"""
        if self.connection:
            self.connection.close()
            print("✅ Connexion fermée")
    
    def create_tables(self):
        """Créer les tables nécessaires"""
        try:
            # Table des utilisateurs
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE,
                    phone TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    failed_attempts INTEGER DEFAULT 0,
                    locked_until TIMESTAMP
                )
            """)
            
            # Table des données biométriques
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS biometric_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    biometric_type TEXT NOT NULL,
                    encrypted_data BLOB NOT NULL,
                    encoding_metadata TEXT,
                    quality_score REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
                )
            """)
            
            # Table des logs d'authentification
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS authentication_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT,
                    biometric_type TEXT,
                    status TEXT NOT NULL,
                    confidence_score REAL,
                    ip_address TEXT,
                    device_info TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            """)
            
            # Table des sessions
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    session_token TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                )
            """)
            
            # Index
            self.cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_user_id 
                ON users(user_id)
            """)
            
            self.cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_biometric_user 
                ON biometric_data(user_id, biometric_type)
            """)
            
            self.cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_auth_logs_user 
                ON authentication_logs(user_id, timestamp)
            """)
            
            self.connection.commit()
            print("✅ Tables créées avec succès")
            
        except sqlite3.Error as e:
            print(f"❌ Erreur lors de la création des tables: {e}")
            raise
    
    def register_user(self, user_id, name, email=None, phone=None):
        """Enregistrer un nouvel utilisateur"""
        try:
            self.cursor.execute("""
                INSERT INTO users (user_id, name, email, phone)
                VALUES (?, ?, ?, ?)
            """, (user_id, name, email, phone))
            self.connection.commit()
            print(f"✅ Utilisateur enregistré: {name} ({user_id})")
            return True
        except sqlite3.IntegrityError:
            print(f"❌ L'utilisateur {user_id} existe déjà")
            return False
        except sqlite3.Error as e:
            print(f"❌ Erreur lors de l'enregistrement: {e}")
            return False
    
    def save_biometric_data(self, user_id, biometric_type, encrypted_data, 
                           metadata=None, quality_score=None):
        """Sauvegarder les données biométriques"""
        try:
            metadata_json = json.dumps(metadata) if metadata else None
            self.cursor.execute("""
                INSERT INTO biometric_data 
                (user_id, biometric_type, encrypted_data, encoding_metadata, quality_score)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, biometric_type, encrypted_data, metadata_json, quality_score))
            self.connection.commit()
            print(f"✅ Données biométriques sauvegardées: {biometric_type} pour {user_id}")
            return True
        except sqlite3.Error as e:
            print(f"❌ Erreur lors de la sauvegarde: {e}")
            return False
    
    def get_user(self, user_id):
        """Récupérer les informations d'un utilisateur"""
        try:
            self.cursor.execute("""
                SELECT * FROM users WHERE user_id = ?
            """, (user_id,))
            user = self.cursor.fetchone()
            return dict(user) if user else None
        except sqlite3.Error as e:
            print(f"❌ Erreur lors de la récupération: {e}")
            return None
    
    def get_biometric_data(self, user_id, biometric_type=None):
        """Récupérer les données biométriques d'un utilisateur"""
        try:
            if biometric_type:
                self.cursor.execute("""
                    SELECT * FROM biometric_data 
                    WHERE user_id = ? AND biometric_type = ?
                    ORDER BY created_at DESC
                """, (user_id, biometric_type))
            else:
                self.cursor.execute("""
                    SELECT * FROM biometric_data 
                    WHERE user_id = ?
                    ORDER BY created_at DESC
                """, (user_id,))
            
            results = self.cursor.fetchall()
            return [dict(row) for row in results]
        except sqlite3.Error as e:
            print(f"❌ Erreur lors de la récupération: {e}")
            return []
    
    def log_authentication(self, user_id, biometric_type, status, 
                          confidence_score=None, ip_address=None, device_info=None):
        """Enregistrer une tentative d'authentification"""
        try:
            self.cursor.execute("""
                INSERT INTO authentication_logs 
                (user_id, biometric_type, status, confidence_score, ip_address, device_info)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (user_id, biometric_type, status, confidence_score, ip_address, device_info))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            print(f"❌ Erreur lors du log: {e}")
            return False
    
    def get_all_users(self):
        """Récupérer tous les utilisateurs actifs"""
        try:
            self.cursor.execute("""
                SELECT user_id, name, email, created_at 
                FROM users 
                WHERE is_active = 1
                ORDER BY name
            """)
            users = self.cursor.fetchall()
            return [dict(row) for row in users]
        except sqlite3.Error as e:
            print(f"❌ Erreur: {e}")
            return []
    
    def update_failed_attempts(self, user_id, increment=True):
        """Mettre à jour le compteur de tentatives échouées"""
        try:
            if increment:
                self.cursor.execute("""
                    UPDATE users 
                    SET failed_attempts = failed_attempts + 1,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ?
                """, (user_id,))
            else:
                self.cursor.execute("""
                    UPDATE users 
                    SET failed_attempts = 0,
                        locked_until = NULL,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ?
                """, (user_id,))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            print(f"❌ Erreur: {e}")
            return False
    
    def __enter__(self):
        """Context manager"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Fermer automatiquement"""
        self.disconnect()

# Test
if __name__ == "__main__":
    print("🧪 Test du gestionnaire de base de données\n")
    with DatabaseManager() as db:
        db.create_tables()
    print("\n✅ Test réussi!")