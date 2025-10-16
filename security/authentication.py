"""
Système d'authentification biométrique principal
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from datetime import datetime, timedelta
import uuid
from database.db_manager import DatabaseManager
from security.encryption import EncryptionManager
from biometric.face_recognition_module import FaceRecognitionModule
from biometric.fingerprint_module import FingerprintModule
import config

class BiometricAuthenticator:
    def __init__(self):
        self.db = DatabaseManager()
        self.encryptor = EncryptionManager()
        self.face_module = FaceRecognitionModule()
        self.fingerprint_module = FingerprintModule()
        print("✅ Système d'authentification initialisé")
    
    def register_user(self, name, email=None, phone=None, 
                     biometric_types=["face"]):
        """
        Enregistrer un nouvel utilisateur avec ses données biométriques
        
        Args:
            name: Nom de l'utilisateur
            email: Email (optionnel)
            phone: Téléphone (optionnel)
            biometric_types: Liste des types biométriques à enregistrer
            
        Returns:
            dict: Informations de l'utilisateur ou None si échec
        """
        print(f"\n{'='*50}")
        print(f"📝 ENREGISTREMENT D'UN NOUVEL UTILISATEUR")
        print(f"{'='*50}")
        print(f"Nom: {name}")
        if email:
            print(f"Email: {email}")
        if phone:
            print(f"Téléphone: {phone}")
        print(f"Types biométriques: {', '.join(biometric_types)}")
        print(f"{'='*50}\n")
        
        # Générer un ID unique
        user_id = f"USER_{uuid.uuid4().hex[:12].upper()}"
        
        # Connexion à la base de données
        self.db.connect()
        
        try:
            # Enregistrer l'utilisateur dans la base
            if not self.db.register_user(user_id, name, email, phone):
                print("❌ Échec de l'enregistrement de l'utilisateur")
                return None
            
            # Enregistrer les données biométriques
            biometric_data = {}
            
            for bio_type in biometric_types:
                print(f"\n🔍 Enregistrement: {bio_type.upper()}")
                
                if bio_type == "face":
                    success = self._register_face(user_id)
                    if not success:
                        print(f"⚠️ Échec de l'enregistrement facial")
                        continue
                    biometric_data["face"] = True
                
                elif bio_type == "fingerprint":
                    success = self._register_fingerprint(user_id)
                    if not success:
                        print(f"⚠️ Échec de l'enregistrement de l'empreinte")
                        continue
                    biometric_data["fingerprint"] = True
            
            if not biometric_data:
                print("❌ Aucune donnée biométrique enregistrée")
                return None
            
            print(f"\n{'='*50}")
            print(f"✅ UTILISATEUR ENREGISTRÉ AVEC SUCCÈS")
            print(f"{'='*50}")
            print(f"ID Utilisateur: {user_id}")
            print(f"Données biométriques: {list(biometric_data.keys())}")
            print(f"{'='*50}\n")
            
            return {
                "user_id": user_id,
                "name": name,
                "email": email,
                "phone": phone,
                "biometric_types": list(biometric_data.keys()),
                "registered_at": datetime.now().isoformat()
            }
        
        except Exception as e:
            print(f"❌ Erreur lors de l'enregistrement: {e}")
            return None
        
        finally:
            self.db.disconnect()
    
    def _register_face(self, user_id):
        """Enregistrer les données faciales"""
        print("📷 Capture du visage...")
        print("   Instructions:")
        print("   - Regardez la caméra")
        print("   - Assurez-vous d'avoir un bon éclairage")
        print("   - Appuyez sur ESPACE pour capturer")
        
        # Capturer l'image
        image = self.face_module.capture_face_from_camera()
        
        if image is None:
            return False
        
        # Vérifier la qualité
        quality_info = self.face_module.verify_face_quality(image)
        
        if quality_info["overall_quality"] == "poor":
            print("❌ Qualité d'image insuffisante")
            print(f"   Détails: {quality_info}")
            return False
        
        # Créer l'encodage
        encoding, locations, quality_score = self.face_module.encode_face(image)
        
        if encoding is None:
            return False
        
        # Chiffrer l'encodage
        encrypted_encoding = self.encryptor.encrypt_biometric_encoding(encoding)
        
        # Sauvegarder dans la base
        metadata = {
            "quality": quality_info["overall_quality"],
            "face_location": locations[0],
            "image_size": quality_info["image_size"]
        }
        
        success = self.db.save_biometric_data(
            user_id,
            "face",
            encrypted_encoding,
            metadata,
            quality_score
        )
        
        return success
    
    def _register_fingerprint(self, user_id):
        """Enregistrer l'empreinte digitale"""
        print("👆 Enregistrement de l'empreinte...")
        
        template = self.fingerprint_module.enroll_fingerprint(num_samples=3)
        
        if template is None:
            return False
        
        # Chiffrer le template
        encrypted_template = self.encryptor.encrypt_data(template)
        
        # Sauvegarder dans la base
        metadata = {
            "quality_score": template["quality_score"],
            "num_samples": template.get("num_samples", 1)
        }
        
        success = self.db.save_biometric_data(
            user_id,
            "fingerprint",
            encrypted_template,
            metadata,
            template["quality_score"]
        )
        
        return success
    
    def authenticate_user(self, user_id, biometric_type="face", 
                         capture_method="camera"):
        """
        Authentifier un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
            biometric_type: Type de biométrie à utiliser
            capture_method: Méthode de capture
            
        Returns:
            dict: Résultat de l'authentification
        """
        print(f"\n{'='*50}")
        print(f"🔐 AUTHENTIFICATION BIOMÉTRIQUE")
        print(f"{'='*50}")
        print(f"Utilisateur: {user_id}")
        print(f"Type: {biometric_type}")
        print(f"{'='*50}\n")
        
        self.db.connect()
        
        try:
            # Vérifier que l'utilisateur existe
            user = self.db.get_user(user_id)
            
            if user is None:
                print(f"❌ Utilisateur {user_id} non trouvé")
                self._log_authentication(user_id, biometric_type, "FAILED", 0.0)
                return {
                    "success": False,
                    "message": "Utilisateur non trouvé",
                    "confidence": 0.0
                }
            
            # Vérifier si l'utilisateur est verrouillé
            if user["locked_until"]:
                locked_until = datetime.fromisoformat(user["locked_until"])
                if datetime.now() < locked_until:
                    print(f"🔒 Compte verrouillé jusqu'à {locked_until}")
                    return {
                        "success": False,
                        "message": "Compte verrouillé",
                        "locked_until": user["locked_until"]
                    }
            
            # Récupérer les données biométriques
            bio_data = self.db.get_biometric_data(user_id, biometric_type)
            
            if not bio_data:
                print(f"❌ Aucune donnée {biometric_type} pour cet utilisateur")
                return {
                    "success": False,
                    "message": f"Aucune donnée {biometric_type} enregistrée"
                }
            
            # Authentification selon le type
            if biometric_type == "face":
                result = self._authenticate_face(user_id, bio_data[0])
            elif biometric_type == "fingerprint":
                result = self._authenticate_fingerprint(user_id, bio_data[0])
            else:
                return {
                    "success": False,
                    "message": "Type biométrique non supporté"
                }
            
            # Mettre à jour les tentatives échouées
            if result["success"]:
                self.db.update_failed_attempts(user_id, increment=False)
            else:
                self.db.update_failed_attempts(user_id, increment=True)
                
                # Vérifier si le compte doit être verrouillé
                user = self.db.get_user(user_id)
                if user["failed_attempts"] >= config.MAX_AUTHENTICATION_ATTEMPTS:
                    lockout_time = datetime.now() + timedelta(
                        minutes=config.LOCKOUT_DURATION_MINUTES
                    )
                    self.cursor.execute("""
                        UPDATE users 
                        SET locked_until = ?
                        WHERE user_id = ?
                    """, (lockout_time.isoformat(), user_id))
                    self.db.connection.commit()
                    print(f"🔒 Compte verrouillé jusqu'à {lockout_time}")
            
            # Logger l'authentification
            self._log_authentication(
                user_id,
                biometric_type,
                "SUCCESS" if result["success"] else "FAILED",
                result.get("confidence", 0.0)
            )
            
            print(f"\n{'='*50}")
            if result["success"]:
                print(f"✅ AUTHENTIFICATION RÉUSSIE")
                print(f"Confiance: {result.get('confidence', 0):.2f}%")
            else:
                print(f"❌ AUTHENTIFICATION ÉCHOUÉE")
                print(f"Raison: {result.get('message', 'Inconnue')}")
            print(f"{'='*50}\n")
            
            return result
        
        except Exception as e:
            print(f"❌ Erreur lors de l'authentification: {e}")
            return {
                "success": False,
                "message": f"Erreur: {str(e)}"
            }
        
        finally:
            self.db.disconnect()
    
    def _authenticate_face(self, user_id, stored_data):
        """Authentifier par reconnaissance faciale"""
        print("📷 Capture du visage pour authentification...")
        
        # Capturer l'image
        test_image = self.face_module.capture_face_from_camera()
        
        if test_image is None:
            return {
                "success": False,
                "message": "Échec de capture",
                "confidence": 0.0
            }
        
        # Déchiffrer l'encodage stocké
        try:
            stored_encoding = self.encryptor.decrypt_biometric_encoding(
                stored_data["encrypted_data"]
            )
        except Exception as e:
            print(f"❌ Erreur de déchiffrement: {e}")
            return {
                "success": False,
                "message": "Erreur de déchiffrement",
                "confidence": 0.0
            }
        
        # Comparer les visages
        is_match, confidence = self.face_module.compare_faces(
            stored_encoding,
            test_image
        )
        
        return {
            "success": is_match,
            "confidence": confidence,
            "message": "Correspondance trouvée" if is_match else "Aucune correspondance",
            "biometric_type": "face"
        }
    
    def _authenticate_fingerprint(self, user_id, stored_data):
        """Authentifier par empreinte digitale"""
        print("👆 Capture de l'empreinte pour authentification...")
        
        # Capturer l'empreinte
        captured_fingerprint = self.fingerprint_module.simulate_fingerprint_capture()
        
        # Déchiffrer le template stocké
        try:
            stored_template = self.encryptor.decrypt_data(
                stored_data["encrypted_data"],
                deserialize=True
            )
        except Exception as e:
            print(f"❌ Erreur de déchiffrement: {e}")
            return {
                "success": False,
                "message": "Erreur de déchiffrement",
                "confidence": 0.0
            }
        
        # Vérifier l'empreinte
        is_match, confidence, quality = self.fingerprint_module.verify_fingerprint(
            captured_fingerprint,
            stored_template
        )
        
        return {
            "success": is_match,
            "confidence": confidence,
            "quality": quality,
            "message": "Correspondance trouvée" if is_match else "Aucune correspondance",
            "biometric_type": "fingerprint"
        }
    
    def _log_authentication(self, user_id, biometric_type, status, confidence):
        """Logger une tentative d'authentification"""
        self.db.log_authentication(
            user_id,
            biometric_type,
            status,
            confidence
        )
    
    def get_user_info(self, user_id):
        """
        Obtenir les informations d'un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
            
        Returns:
            dict: Informations de l'utilisateur
        """
        self.db.connect()
        try:
            user = self.db.get_user(user_id)
            if user:
                bio_data = self.db.get_biometric_data(user_id)
                user["biometric_types"] = list(set([b["biometric_type"] for b in bio_data]))
            return user
        finally:
            self.db.disconnect()
    
    def list_users(self):
        """
        Lister tous les utilisateurs enregistrés
        
        Returns:
            list: Liste des utilisateurs
        """
        self.db.connect()
        try:
            users = self.db.get_all_users()
            
            # Ajouter les types biométriques pour chaque utilisateur
            for user in users:
                bio_data = self.db.get_biometric_data(user["user_id"])
                user["biometric_types"] = list(set([b["biometric_type"] for b in bio_data]))
            
            return users
        finally:
            self.db.disconnect()
    
    def get_authentication_history(self, user_id, limit=10):
        """
        Obtenir l'historique d'authentification d'un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
            limit: Nombre de résultats
            
        Returns:
            list: Historique des authentifications
        """
        self.db.connect()
        try:
            self.db.cursor.execute("""
                SELECT * FROM authentication_logs
                WHERE user_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (user_id, limit))
            
            logs = self.db.cursor.fetchall()
            return [dict(log) for log in logs]
        finally:
            self.db.disconnect()
    
    def delete_user(self, user_id):
        """
        Supprimer un utilisateur et ses données biométriques
        
        Args:
            user_id: ID de l'utilisateur
            
        Returns:
            bool: Succès de la suppression
        """
        self.db.connect()
        try:
            # Supprimer l'utilisateur (CASCADE supprimera aussi les données biométriques)
            self.db.cursor.execute("""
                UPDATE users 
                SET is_active = 0
                WHERE user_id = ?
            """, (user_id,))
            self.db.connection.commit()
            
            print(f"✅ Utilisateur {user_id} désactivé")
            return True
        except Exception as e:
            print(f"❌ Erreur lors de la suppression: {e}")
            return False
        finally:
            self.db.disconnect()
    
    def update_biometric_data(self, user_id, biometric_type):
        """
        Mettre à jour les données biométriques d'un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
            biometric_type: Type de biométrie à mettre à jour
            
        Returns:
            bool: Succès de la mise à jour
        """
        print(f"\n🔄 Mise à jour des données {biometric_type} pour {user_id}")
        
        self.db.connect()
        try:
            # Supprimer les anciennes données
            self.db.cursor.execute("""
                DELETE FROM biometric_data
                WHERE user_id = ? AND biometric_type = ?
            """, (user_id, biometric_type))
            self.db.connection.commit()
            
            # Enregistrer les nouvelles données
            if biometric_type == "face":
                success = self._register_face(user_id)
            elif biometric_type == "fingerprint":
                success = self._register_fingerprint(user_id)
            else:
                print(f"❌ Type biométrique non supporté: {biometric_type}")
                return False
            
            if success:
                print(f"✅ Données {biometric_type} mises à jour")
            else:
                print(f"❌ Échec de la mise à jour")
            
            return success
        
        except Exception as e:
            print(f"❌ Erreur lors de la mise à jour: {e}")
            return False
        finally:
            self.db.disconnect()
    
    def generate_report(self):
        """
        Générer un rapport du système
        
        Returns:
            dict: Rapport complet
        """
        self.db.connect()
        try:
            # Statistiques des utilisateurs
            self.db.cursor.execute("""
                SELECT COUNT(*) as total_users,
                       SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) as active_users
                FROM users
            """)
            user_stats = dict(self.db.cursor.fetchone())
            
            # Statistiques d'authentification
            self.db.cursor.execute("""
                SELECT status, COUNT(*) as count
                FROM authentication_logs
                GROUP BY status
            """)
            auth_stats = {row["status"]: row["count"] for row in self.db.cursor.fetchall()}
            
            # Types biométriques utilisés
            self.db.cursor.execute("""
                SELECT biometric_type, COUNT(*) as count
                FROM biometric_data
                GROUP BY biometric_type
            """)
            bio_stats = {row["biometric_type"]: row["count"] for row in self.db.cursor.fetchall()}
            
            report = {
                "generated_at": datetime.now().isoformat(),
                "user_statistics": user_stats,
                "authentication_statistics": auth_stats,
                "biometric_types": bio_stats,
                "system_version": "1.0.0"
            }
            
            return report
        finally:
            self.db.disconnect()

# Test du système
if __name__ == "__main__":
    print("🧪 Test du système d'authentification\n")
    
    # Initialiser le système
    auth_system = BiometricAuthenticator()
    
    # Créer les tables
    auth_system.db.connect()
    auth_system.db.create_tables()
    auth_system.db.disconnect()
    
    print("\n✅ Système d'authentification prêt!")
    print("\nFonctionnalités disponibles:")
    print("  - register_user(): Enregistrer un utilisateur")
    print("  - authenticate_user(): Authentifier un utilisateur")
    print("  - list_users(): Lister les utilisateurs")
    print("  - get_authentication_history(): Historique")
    print("  - generate_report(): Générer un rapport")