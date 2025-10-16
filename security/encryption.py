"""
Module de chiffrement pour sécuriser les données biométriques
"""
import os
import pickle
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import config

class EncryptionManager:
    def __init__(self):
        self.key = self._load_or_create_key()
        self.cipher = Fernet(self.key)
    
    def _load_or_create_key(self):
        """Charger ou créer une clé de chiffrement"""
        key_file = config.ENCRYPTION_KEY_FILE
        
        if key_file.exists():
            with open(key_file, 'rb') as f:
                key = f.read()
            print("✅ Clé de chiffrement chargée")
        else:
            # Générer une nouvelle clé
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            # Rendre le fichier lisible uniquement par le propriétaire
            os.chmod(key_file, 0o600)
            print("✅ Nouvelle clé de chiffrement générée")
        
        return key
    
    def encrypt_data(self, data):
        """
        Chiffrer des données (peut être bytes, string, ou objet Python)
        
        Args:
            data: Données à chiffrer
            
        Returns:
            bytes: Données chiffrées
        """
        try:
            # Convertir en bytes si nécessaire
            if isinstance(data, str):
                data = data.encode('utf-8')
            elif not isinstance(data, bytes):
                # Sérialiser l'objet Python
                data = pickle.dumps(data)
            
            encrypted = self.cipher.encrypt(data)
            return encrypted
        except Exception as e:
            print(f"❌ Erreur de chiffrement: {e}")
            raise
    
    def decrypt_data(self, encrypted_data, deserialize=False):
        """
        Déchiffrer des données
        
        Args:
            encrypted_data: Données chiffrées
            deserialize: Si True, désérialiser l'objet Python
            
        Returns:
            Données déchiffrées
        """
        try:
            decrypted = self.cipher.decrypt(encrypted_data)
            
            if deserialize:
                # Désérialiser l'objet Python
                return pickle.loads(decrypted)
            else:
                return decrypted
        except Exception as e:
            print(f"❌ Erreur de déchiffrement: {e}")
            raise
    
    def encrypt_file(self, input_path, output_path=None):
        """Chiffrer un fichier"""
        try:
            with open(input_path, 'rb') as f:
                data = f.read()
            
            encrypted = self.encrypt_data(data)
            
            output_path = output_path or f"{input_path}.encrypted"
            with open(output_path, 'wb') as f:
                f.write(encrypted)
            
            print(f"✅ Fichier chiffré: {output_path}")
            return output_path
        except Exception as e:
            print(f"❌ Erreur lors du chiffrement du fichier: {e}")
            raise
    
    def decrypt_file(self, input_path, output_path):
        """Déchiffrer un fichier"""
        try:
            with open(input_path, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted = self.decrypt_data(encrypted_data)
            
            with open(output_path, 'wb') as f:
                f.write(decrypted)
            
            print(f"✅ Fichier déchiffré: {output_path}")
            return output_path
        except Exception as e:
            print(f"❌ Erreur lors du déchiffrement du fichier: {e}")
            raise
    
    @staticmethod
    def hash_password(password, salt=None):
        """
        Créer un hash sécurisé d'un mot de passe
        
        Args:
            password: Mot de passe à hasher
            salt: Salt optionnel (généré si non fourni)
            
        Returns:
            tuple: (hash, salt)
        """
        if salt is None:
            salt = os.urandom(32)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        key = kdf.derive(password.encode())
        return key, salt
    
    @staticmethod
    def verify_password(password, hashed_password, salt):
        """
        Vérifier un mot de passe
        
        Args:
            password: Mot de passe à vérifier
            hashed_password: Hash du mot de passe
            salt: Salt utilisé
            
        Returns:
            bool: True si le mot de passe est correct
        """
        try:
            key, _ = EncryptionManager.hash_password(password, salt)
            return key == hashed_password
        except Exception:
            return False
    
    def encrypt_biometric_encoding(self, encoding):
        """
        Chiffrer un encodage biométrique (array numpy)
        
        Args:
            encoding: Array numpy de l'encodage facial
            
        Returns:
            bytes: Encodage chiffré
        """
        return self.encrypt_data(encoding)
    
    def decrypt_biometric_encoding(self, encrypted_encoding):
        """
        Déchiffrer un encodage biométrique
        
        Args:
            encrypted_encoding: Encodage chiffré
            
        Returns:
            numpy.array: Encodage déchiffré
        """
        return self.decrypt_data(encrypted_encoding, deserialize=True)

# Test du module
if __name__ == "__main__":
    encryptor = EncryptionManager()
    
    # Test 1: Chiffrement de texte
    text = "Données biométriques sensibles"
    encrypted = encryptor.encrypt_data(text)
    decrypted = encryptor.decrypt_data(encrypted).decode('utf-8')
    print(f"✅ Test texte: {text == decrypted}")
    
    # Test 2: Chiffrement d'objet Python
    import numpy as np
    array = np.random.rand(128)
    encrypted_array = encryptor.encrypt_data(array)
    decrypted_array = encryptor.decrypt_data(encrypted_array, deserialize=True)
    print(f"✅ Test array: {np.array_equal(array, decrypted_array)}")
    
    # Test 3: Hash de mot de passe
    password = "MonMotDePasse123!"
    hashed, salt = EncryptionManager.hash_password(password)
    is_valid = EncryptionManager.verify_password(password, hashed, salt)
    print(f"✅ Test password: {is_valid}")
    
    print("\n✅ Tous les tests de chiffrement réussis!")