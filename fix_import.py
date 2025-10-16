import os

# Vérifier la structure
print("🔍 Vérification de la structure...\n")

required_files = {
    "config.py": "✅" if os.path.exists("config.py") else "❌",
    "main.py": "✅" if os.path.exists("main.py") else "❌",
    "database/__init__.py": "✅" if os.path.exists("database/__init__.py") else "❌",
    "database/db_manager.py": "✅" if os.path.exists("database/db_manager.py") else "❌",
}

for file, status in required_files.items():
    print(f"{status} {file}")

# Créer les fichiers manquants
if not os.path.exists("database/__init__.py"):
    with open("database/__init__.py", "w") as f:
        f.write('"""Database module"""\n')
    print("\n✅ database/__init__.py créé")

print("\n💡 Si database/db_manager.py existe mais est vide,")
print("   copiez le code de l'artifact ci-dessus dans ce fichier.")