"""
Lanceur de l'application bancaire avec authentification biométrique
"""
import sys
import os

# Ajouter le répertoire courant au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def print_banner():
    """Afficher la bannière"""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║        🏦 APPLICATION BANCAIRE SÉCURISÉE 🏦                   ║
    ║                                                               ║
    ║   Authentification Biométrique + Gestion des Transactions    ║
    ║   Version 1.0.0                                               ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """Vérifier que tous les modules sont présents"""
    print("\n🔍 Vérification des dépendances...\n")
    
    required_modules = {
        "tkinter": "Interface graphique",
        "cv2": "OpenCV (reconnaissance faciale)",
        "face_recognition": "Reconnaissance faciale",
        "cryptography": "Chiffrement",
        "sqlite3": "Base de données"
    }
    
    missing = []
    
    for module, description in required_modules.items():
        try:
            __import__(module)
            print(f"✅ {description}")
        except ImportError:
            print(f"❌ {description}")
            missing.append(module)
    
    if missing:
        print(f"\n❌ Modules manquants: {', '.join(missing)}")
        print("\nInstallez-les avec:")
        print("  pip install opencv-python face-recognition cryptography")
        return False
    
    print("\n✅ Toutes les dépendances sont installées")
    return True

def check_system_files():
    """Vérifier que tous les fichiers système sont présents"""
    print("\n🔍 Vérification des fichiers système...\n")
    
    required_files = [
        "transaction_system.py",
        "transaction_ui.py",
        "security/authentication.py",
        "database/db_manager.py",
        "security/encryption.py"
    ]
    
    missing = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file}")
            missing.append(file)
    
    if missing:
        print(f"\n❌ Fichiers manquants: {', '.join(missing)}")
        return False
    
    print("\n✅ Tous les fichiers système sont présents")
    return True

def initialize_databases():
    """Initialiser les bases de données"""
    print("\n🔧 Initialisation des bases de données...\n")
    
    try:
        # Initialiser la base de données biométrique
        from database.db_manager import DatabaseManager
        with DatabaseManager() as db:
            db.create_tables()
        print("✅ Base de données biométrique initialisée")
        
        # Initialiser la base de données des transactions
        from transaction_system import TransactionSystem
        trans_sys = TransactionSystem()
        print("✅ Base de données des transactions initialisée")
        
        return True
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")
        return False

def launch_app():
    """Lancer l'application bancaire"""
    print("\n🚀 Lancement de l'application bancaire...\n")
    
    try:
        from transaction_ui import main
        main()
    except Exception as e:
        print(f"❌ Erreur lors du lancement: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Fonction principale"""
    print_banner()
    
    # Vérifications
    if not check_dependencies():
        print("\n⚠️  Installez les dépendances manquantes et relancez.")
        input("\nAppuyez sur Entrée pour quitter...")
        return
    
    if not check_system_files():
        print("\n⚠️  Assurez-vous que tous les fichiers sont présents.")
        input("\nAppuyez sur Entrée pour quitter...")
        return
    
    if not initialize_databases():
        print("\n⚠️  Erreur lors de l'initialisation des bases de données.")
        input("\nAppuyez sur Entrée pour quitter...")
        return
    
    print("\n" + "="*70)
    print("✅ SYSTÈME PRÊT")
    print("="*70)
    print("\n📋 FONCTIONNALITÉS:")
    print("   • Authentification biométrique par reconnaissance faciale")
    print("   • Consultation du solde et des transactions")
    print("   • Virements bancaires")
    print("   • Retraits et dépôts")
    print("   • Paiements mobile money")
    print("   • Historique complet des transactions")
    print("\n🔐 SÉCURITÉ:")
    print("   • Authentification obligatoire avant chaque transaction")
    print("   • Chiffrement des données biométriques")
    print("   • Traçabilité complète des opérations")
    print("\n💡 CONSEILS:")
    print("   • Assurez-vous d'avoir une bonne luminosité")
    print("   • Regardez bien la caméra lors de l'authentification")
    print("   • Utilisez un utilisateur enregistré dans le système")
    print("\n" + "="*70)
    
    response = input("\n▶️  Lancer l'application? (o/n): ").lower()
    
    if response in ['o', 'oui', 'y', 'yes']:
        launch_app()
    else:
        print("\n👋 Au revoir!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Application interrompue par l'utilisateur")
        print("👋 Au revoir!")
    except Exception as e:
        print(f"\n❌ Erreur fatale: {e}")
        import traceback
        traceback.print_exc()
        input("\nAppuyez sur Entrée pour quitter...")