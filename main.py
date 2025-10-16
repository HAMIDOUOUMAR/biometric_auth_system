"""
Point d'entrée principal du système d'authentification biométrique
Système d'authentification biométrique avec IA pour l'Afrique
"""
import sys
import argparse
from pathlib import Path

# Ajouter le répertoire courant au path
sys.path.append(str(Path(__file__).parent))

def print_banner():
    """Afficher la bannière du système"""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║   🔐 SYSTÈME D'AUTHENTIFICATION BIOMÉTRIQUE AVEC IA 🔐       ║
    ║                                                               ║
    ║   Développé pour améliorer la sécurité en Afrique            ║
    ║   Version 1.0.0                                               ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def setup_system():
    """Configuration initiale du système"""
    print("\n🔧 Configuration initiale du système...\n")
    
    try:
        from database.db_manager import DatabaseManager
        from security.encryption import EncryptionManager
        
        # Créer la base de données
        print("📊 Initialisation de la base de données...")
        with DatabaseManager() as db:
            db.create_tables()
        print("✅ Base de données initialisée\n")
        
        # Créer les clés de chiffrement
        print("🔐 Génération des clés de chiffrement...")
        encryptor = EncryptionManager()
        print("✅ Clés de chiffrement générées\n")
        
        print("✅ Configuration terminée avec succès!\n")
        print("Vous pouvez maintenant utiliser le système avec:")
        print("  python main.py --gui       (Interface graphique)")
        print("  python main.py --api       (API REST)")
        print("  python main.py --cli       (Mode ligne de commande)")
        
    except Exception as e:
        print(f"❌ Erreur lors de la configuration: {e}")
        sys.exit(1)

def launch_gui():
    """Lancer l'interface graphique"""
    print("\n🖥️  Lancement de l'interface graphique...\n")
    
    try:
        from ui.main_ui import main as gui_main
        gui_main()
    except ImportError as e:
        print(f"❌ Erreur d'importation: {e}")
        print("Assurez-vous que tous les modules sont installés:")
        print("  pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erreur lors du lancement de l'interface: {e}")
        sys.exit(1)

def launch_api():
    """Lancer l'API REST"""
    print("\n🌐 Lancement de l'API REST...\n")
    
    try:
        from api.flask_api import app
        import config
        
        print(f"🚀 API démarrée sur http://{config.API_HOST}:{config.API_PORT}")
        print("\nEndpoints disponibles:")
        print(f"  POST /api/register        - Enregistrer un utilisateur")
        print(f"  POST /api/authenticate    - Authentifier un utilisateur")
        print(f"  GET  /api/users           - Liste des utilisateurs")
        print(f"  GET  /api/user/<id>       - Info utilisateur")
        print(f"  GET  /api/stats           - Statistiques système")
        print(f"  DELETE /api/user/<id>     - Supprimer utilisateur\n")
        
        app.run(
            host=config.API_HOST,
            port=config.API_PORT,
            debug=config.API_DEBUG
        )
    except ImportError as e:
        print(f"❌ Erreur d'importation: {e}")
        print("Assurez-vous que Flask est installé:")
        print("  pip install flask flask-cors")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erreur lors du lancement de l'API: {e}")
        sys.exit(1)

def launch_cli():
    """Lancer le mode ligne de commande interactif"""
    print("\n💻 Mode ligne de commande\n")
    
    try:
        from security.authentication import BiometricAuthenticator
        
        auth_system = BiometricAuthenticator()
        
        # Initialiser la base de données
        auth_system.db.connect()
        auth_system.db.create_tables()
        auth_system.db.disconnect()
        
        while True:
            print("\n" + "="*60)
            print("MENU PRINCIPAL")
            print("="*60)
            print("1. 📝 Enregistrer un nouvel utilisateur")
            print("2. 🔐 Authentifier un utilisateur")
            print("3. 👥 Liste des utilisateurs")
            print("4. 📊 Voir les statistiques")
            print("5. 📜 Historique d'authentification")
            print("6. 🔄 Mettre à jour les données biométriques")
            print("7. ❌ Désactiver un utilisateur")
            print("0. 🚪 Quitter")
            print("="*60)
            
            choice = input("\nVotre choix: ").strip()
            
            if choice == "1":
                register_user_cli(auth_system)
            elif choice == "2":
                authenticate_user_cli(auth_system)
            elif choice == "3":
                list_users_cli(auth_system)
            elif choice == "4":
                show_stats_cli(auth_system)
            elif choice == "5":
                show_history_cli(auth_system)
            elif choice == "6":
                update_biometric_cli(auth_system)
            elif choice == "7":
                delete_user_cli(auth_system)
            elif choice == "0":
                print("\n👋 Au revoir!\n")
                break
            else:
                print("\n❌ Choix invalide")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        sys.exit(1)

def register_user_cli(auth_system):
    """Enregistrer un utilisateur en CLI"""
    print("\n" + "="*60)
    print("ENREGISTREMENT D'UN NOUVEL UTILISATEUR")
    print("="*60)
    
    name = input("Nom complet: ").strip()
    if not name:
        print("❌ Le nom est obligatoire")
        return
    
    email = input("Email (optionnel): ").strip() or None
    phone = input("Téléphone (optionnel): ").strip() or None
    
    print("\nTypes biométriques disponibles:")
    print("1. Reconnaissance faciale")
    print("2. Empreinte digitale")
    print("3. Les deux")
    
    bio_choice = input("Votre choix (1-3): ").strip()
    
    bio_types = []
    if bio_choice == "1":
        bio_types = ["face"]
    elif bio_choice == "2":
        bio_types = ["fingerprint"]
    elif bio_choice == "3":
        bio_types = ["face", "fingerprint"]
    else:
        print("❌ Choix invalide")
        return
    
    result = auth_system.register_user(
        name=name,
        email=email,
        phone=phone,
        biometric_types=bio_types
    )
    
    if result:
        print("\n✅ Utilisateur enregistré avec succès!")
        print(f"ID: {result['user_id']}")
    else:
        print("\n❌ Échec de l'enregistrement")
    
    input("\nAppuyez sur Entrée pour continuer...")

def authenticate_user_cli(auth_system):
    """Authentifier un utilisateur en CLI"""
    print("\n" + "="*60)
    print("AUTHENTIFICATION")
    print("="*60)
    
    users = auth_system.list_users()
    
    if not users:
        print("\n❌ Aucun utilisateur enregistré")
        input("\nAppuyez sur Entrée pour continuer...")
        return
    
    print("\nUtilisateurs disponibles:")
    for i, user in enumerate(users, 1):
        bio_types = ", ".join(user.get("biometric_types", []))
        print(f"{i}. {user['name']} ({user['user_id']}) - {bio_types}")
    
    choice = input("\nSélectionnez un utilisateur (numéro): ").strip()
    
    try:
        user_index = int(choice) - 1
        selected_user = users[user_index]
        user_id = selected_user["user_id"]
    except (ValueError, IndexError):
        print("❌ Choix invalide")
        input("\nAppuyez sur Entrée pour continuer...")
        return
    
    bio_types = selected_user.get("biometric_types", [])
    
    if len(bio_types) > 1:
        print(f"\nTypes disponibles: {', '.join(bio_types)}")
        bio_type = input("Type d'authentification (face/fingerprint): ").strip()
    else:
        bio_type = bio_types[0]
    
    result = auth_system.authenticate_user(user_id, bio_type)
    
    if result["success"]:
        print("\n✅ AUTHENTIFICATION RÉUSSIE")
        print(f"Confiance: {result.get('confidence', 0):.2f}%")
    else:
        print("\n❌ AUTHENTIFICATION ÉCHOUÉE")
        print(f"Raison: {result.get('message', 'Inconnue')}")
    
    input("\nAppuyez sur Entrée pour continuer...")

def list_users_cli(auth_system):
    """Lister les utilisateurs en CLI"""
    print("\n" + "="*60)
    print("LISTE DES UTILISATEURS")
    print("="*60)
    
    users = auth_system.list_users()
    
    if not users:
        print("\n❌ Aucun utilisateur enregistré")
    else:
        for user in users:
            bio_types = ", ".join(user.get("biometric_types", []))
            print(f"\n📌 {user['name']}")
            print(f"   ID: {user['user_id']}")
            print(f"   Email: {user.get('email', 'N/A')}")
            print(f"   Biométrie: {bio_types}")
            print(f"   Créé le: {user.get('created_at', 'N/A')[:10]}")
    
    print(f"\nTotal: {len(users)} utilisateur(s)")
    input("\nAppuyez sur Entrée pour continuer...")

def show_stats_cli(auth_system):
    """Afficher les statistiques en CLI"""
    print("\n" + "="*60)
    print("STATISTIQUES DU SYSTÈME")
    print("="*60)
    
    report = auth_system.generate_report()
    
    user_stats = report.get("user_statistics", {})
    print(f"\n👥 Utilisateurs:")
    print(f"   Total: {user_stats.get('total_users', 0)}")
    print(f"   Actifs: {user_stats.get('active_users', 0)}")
    
    bio_stats = report.get("biometric_types", {})
    print(f"\n🔍 Types biométriques:")
    for bio_type, count in bio_stats.items():
        print(f"   {bio_type.capitalize()}: {count}")
    
    auth_stats = report.get("authentication_statistics", {})
    print(f"\n🔐 Authentifications:")
    total = sum(auth_stats.values())
    print(f"   Total: {total}")
    for status, count in auth_stats.items():
        percentage = (count / total * 100) if total > 0 else 0
        print(f"   {status}: {count} ({percentage:.1f}%)")
    
    input("\nAppuyez sur Entrée pour continuer...")

def show_history_cli(auth_system):
    """Afficher l'historique en CLI"""
    print("\n" + "="*60)
    print("HISTORIQUE D'AUTHENTIFICATION")
    print("="*60)
    
    user_id = input("\nID utilisateur: ").strip()
    
    if not user_id:
        print("❌ ID requis")
        input("\nAppuyez sur Entrée pour continuer...")
        return
    
    history = auth_system.get_authentication_history(user_id, limit=10)
    
    if not history:
        print("\n❌ Aucun historique trouvé")
    else:
        print(f"\n📜 Dernières authentifications:")
        for log in history:
            timestamp = log.get("timestamp", "")[:19]
            status = "✅" if log.get("status") == "SUCCESS" else "❌"
            print(f"\n{status} {timestamp}")
            print(f"   Type: {log.get('biometric_type', 'N/A')}")
            print(f"   Confiance: {log.get('confidence_score', 0):.2f}%")
    
    input("\nAppuyez sur Entrée pour continuer...")

def update_biometric_cli(auth_system):
    """Mettre à jour les données biométriques en CLI"""
    print("\n" + "="*60)
    print("MISE À JOUR BIOMÉTRIQUE")
    print("="*60)
    
    user_id = input("\nID utilisateur: ").strip()
    
    if not user_id:
        print("❌ ID requis")
        input("\nAppuyez sur Entrée pour continuer...")
        return
    
    print("\n1. Reconnaissance faciale")
    print("2. Empreinte digitale")
    
    choice = input("Type à mettre à jour (1-2): ").strip()
    
    bio_type = "face" if choice == "1" else "fingerprint" if choice == "2" else None
    
    if not bio_type:
        print("❌ Choix invalide")
        input("\nAppuyez sur Entrée pour continuer...")
        return
    
    success = auth_system.update_biometric_data(user_id, bio_type)
    
    if success:
        print("\n✅ Données mises à jour")
    else:
        print("\n❌ Échec de la mise à jour")
    
    input("\nAppuyez sur Entrée pour continuer...")

def delete_user_cli(auth_system):
    """Désactiver un utilisateur en CLI"""
    print("\n" + "="*60)
    print("DÉSACTIVATION D'UTILISATEUR")
    print("="*60)
    
    user_id = input("\nID utilisateur: ").strip()
    
    if not user_id:
        print("❌ ID requis")
        input("\nAppuyez sur Entrée pour continuer...")
        return
    
    confirm = input(f"Confirmer la désactivation de {user_id}? (oui/non): ").strip().lower()
    
    if confirm == "oui":
        success = auth_system.delete_user(user_id)
        
        if success:
            print("\n✅ Utilisateur désactivé")
        else:
            print("\n❌ Échec de la désactivation")
    else:
        print("\n❌ Opération annulée")
    
    input("\nAppuyez sur Entrée pour continuer...")

def run_tests():
    """Exécuter les tests du système"""
    print("\n🧪 Exécution des tests...\n")
    
    try:
        # Test 1: Base de données
        print("Test 1: Base de données...")
        from database.db_manager import DatabaseManager
        with DatabaseManager() as db:
            db.create_tables()
        print("✅ Base de données OK\n")
        
        # Test 2: Chiffrement
        print("Test 2: Chiffrement...")
        from security.encryption import EncryptionManager
        import numpy as np
        encryptor = EncryptionManager()
        test_data = np.random.rand(128)
        encrypted = encryptor.encrypt_data(test_data)
        decrypted = encryptor.decrypt_data(encrypted, deserialize=True)
        assert np.array_equal(test_data, decrypted)
        print("✅ Chiffrement OK\n")
        
        # Test 3: Modules biométriques
        print("Test 3: Module reconnaissance faciale...")
        from biometric.face_recognition_module import FaceRecognitionModule
        face_module = FaceRecognitionModule()
        print("✅ Module facial OK\n")
        
        print("Test 4: Module empreintes digitales...")
        from biometric.fingerprint_module import FingerprintModule
        fp_module = FingerprintModule()
        print("✅ Module empreintes OK\n")
        
        # Test 5: Système d'authentification
        print("Test 5: Système d'authentification...")
        from security.authentication import BiometricAuthenticator
        auth_system = BiometricAuthenticator()
        print("✅ Système d'authentification OK\n")
        
        print("="*60)
        print("✅ TOUS LES TESTS SONT PASSÉS AVEC SUCCÈS!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Échec du test: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

def show_info():
    """Afficher les informations du système"""
    info = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                  INFORMATIONS DU SYSTÈME                      ║
    ╚═══════════════════════════════════════════════════════════════╝
    
    📋 NOM: Système d'Authentification Biométrique avec IA
    🌍 OBJECTIF: Améliorer la sécurité des transactions en Afrique
    📦 VERSION: 1.0.0
    
    🔧 FONCTIONNALITÉS:
       ✅ Reconnaissance faciale avec IA
       ✅ Authentification par empreintes digitales
       ✅ Chiffrement AES-256 des données
       ✅ Base de données SQLite sécurisée
       ✅ Interface graphique intuitive
       ✅ API REST pour intégrations
       ✅ Mode ligne de commande
       ✅ Système de logs complet
       ✅ Authentification multi-modale
    
    🛡️ SÉCURITÉ:
       🔐 Chiffrement des données biométriques
       🔒 Protection contre les tentatives multiples
       📝 Historique d'audit complet
       🚫 Verrouillage automatique des comptes
    
    📚 UTILISATION:
       python main.py --gui        Interface graphique
       python main.py --api        API REST
       python main.py --cli        Mode ligne de commande
       python main.py --setup      Configuration initiale
       python main.py --test       Tests système
       python main.py --info       Ces informations
    
    🌐 APPLICATIONS:
       💰 Banques et services financiers
       🏛️ Sécurité nationale
       🏥 Systèmes de santé
       🏢 Contrôle d'accès entreprise
       📱 Applications mobiles
    
    👨‍💻 DÉVELOPPÉ POUR L'AFRIQUE
       Conçu pour s'adapter aux infrastructures locales
       Optimisé pour fonctionner en mode hors ligne
       Compatible avec diverses conditions d'éclairage
    
    ═══════════════════════════════════════════════════════════════
    """
    print(info)

def main():
    """Fonction principale"""
    print_banner()
    
    # Parser les arguments de ligne de commande
    parser = argparse.ArgumentParser(
        description="Système d'authentification biométrique avec IA",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  python main.py --setup     Configurer le système
  python main.py --gui       Lancer l'interface graphique
  python main.py --api       Lancer l'API REST
  python main.py --cli       Mode ligne de commande
  python main.py --test      Exécuter les tests
        """
    )
    
    parser.add_argument(
        "--setup",
        action="store_true",
        help="Configurer le système (première utilisation)"
    )
    
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Lancer l'interface graphique"
    )
    
    parser.add_argument(
        "--api",
        action="store_true",
        help="Lancer l'API REST"
    )
    
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Mode ligne de commande interactif"
    )
    
    parser.add_argument(
        "--test",
        action="store_true",
        help="Exécuter les tests système"
    )
    
    parser.add_argument(
        "--info",
        action="store_true",
        help="Afficher les informations du système"
    )
    
    args = parser.parse_args()
    
    # Exécuter l'action appropriée
    if args.setup:
        setup_system()
    elif args.gui:
        launch_gui()
    elif args.api:
        launch_api()
    elif args.cli:
        launch_cli()
    elif args.test:
        run_tests()
    elif args.info:
        show_info()
    else:
        # Aucun argument: afficher l'aide et le menu interactif
        print("\n💡 Aucune option spécifiée. Que souhaitez-vous faire?\n")
        print("1. 🖥️  Lancer l'interface graphique")
        print("2. 🌐 Lancer l'API REST")
        print("3. 💻 Mode ligne de commande")
        print("4. 🔧 Configuration initiale")
        print("5. 🧪 Tests système")
        print("6. ℹ️  Informations")
        print("0. 🚪 Quitter")
        
        choice = input("\nVotre choix: ").strip()
        
        if choice == "1":
            launch_gui()
        elif choice == "2":
            launch_api()
        elif choice == "3":
            launch_cli()
        elif choice == "4":
            setup_system()
        elif choice == "5":
            run_tests()
        elif choice == "6":
            show_info()
        elif choice == "0":
            print("\n👋 Au revoir!\n")
        else:
            print("\n❌ Choix invalide")
            print("\nUtilisez 'python main.py --help' pour voir toutes les options")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interruption par l'utilisateur")
        print("👋 Au revoir!\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erreur fatale: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)