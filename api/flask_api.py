"""
API REST Flask pour le système d'authentification biométrique
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime
from security.authentication import BiometricAuthenticator
import config

# Initialiser Flask
app = Flask(__name__)
CORS(app)  # Activer CORS pour les requêtes cross-origin
app.config['SECRET_KEY'] = config.API_SECRET_KEY

# Initialiser le système d'authentification
auth_system = BiometricAuthenticator()

# Initialiser la base de données au démarrage
with auth_system.db as db:
    db.create_tables()



@app.route('/')
def index():
    """Page d'accueil de l'API"""
    return jsonify({
        "name": "Biometric Authentication API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "POST /api/register": "Enregistrer un utilisateur",
            "POST /api/authenticate": "Authentifier un utilisateur",
            "GET /api/users": "Liste des utilisateurs",
            "GET /api/user/<user_id>": "Informations utilisateur",
            "GET /api/user/<user_id>/history": "Historique d'authentification",
            "PUT /api/user/<user_id>/biometric": "Mettre à jour biométrie",
            "DELETE /api/user/<user_id>": "Supprimer utilisateur",
            "GET /api/stats": "Statistiques du système"
        }
    })

@app.route('/api/register', methods=['POST'])
def register_user():
    """
    Enregistrer un nouvel utilisateur
    
    Body JSON:
    {
        "name": "Nom complet",
        "email": "email@example.com",  // optionnel
        "phone": "+22512345678",        // optionnel
        "biometric_types": ["face", "fingerprint"]
    }
    """
    try:
        data = request.get_json()
        
        # Validation
        if not data or 'name' not in data:
            return jsonify({
                "success": False,
                "error": "Le nom est requis"
            }), 400
        
        name = data['name']
        email = data.get('email')
        phone = data.get('phone')
        biometric_types = data.get('biometric_types', ['face'])
        
        # Validation des types biométriques
        valid_types = ['face', 'fingerprint']
        for bio_type in biometric_types:
            if bio_type not in valid_types:
                return jsonify({
                    "success": False,
                    "error": f"Type biométrique invalide: {bio_type}"
                }), 400
        
        # Note: En mode API, la capture biométrique doit être gérée côté client
        # Cette implémentation suppose que les données sont envoyées
        result = auth_system.register_user(
            name=name,
            email=email,
            phone=phone,
            biometric_types=biometric_types
        )
        
        if result:
            return jsonify({
                "success": True,
                "data": result
            }), 201
        else:
            return jsonify({
                "success": False,
                "error": "Échec de l'enregistrement"
            }), 500
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/authenticate', methods=['POST'])
def authenticate_user():
    """
    Authentifier un utilisateur
    
    Body JSON:
    {
        "user_id": "USER_ABC123",
        "biometric_type": "face"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'user_id' not in data:
            return jsonify({
                "success": False,
                "error": "user_id est requis"
            }), 400
        
        user_id = data['user_id']
        biometric_type = data.get('biometric_type', 'face')
        
        result = auth_system.authenticate_user(user_id, biometric_type)
        
        status_code = 200 if result["success"] else 401
        
        return jsonify(result), status_code
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/users', methods=['GET'])
def list_users():
    """
    Lister tous les utilisateurs
    
    Query params:
    - limit: Nombre max de résultats (défaut: 100)
    - offset: Position de départ (défaut: 0)
    """
    try:
        limit = request.args.get('limit', 100, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        users = auth_system.list_users()
        
        # Pagination
        paginated_users = users[offset:offset+limit]
        
        return jsonify({
            "success": True,
            "data": paginated_users,
            "total": len(users),
            "limit": limit,
            "offset": offset
        }), 200
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/user/<user_id>', methods=['GET'])
def get_user(user_id):
    """Obtenir les informations d'un utilisateur"""
    try:
        user = auth_system.get_user_info(user_id)
        
        if user:
            return jsonify({
                "success": True,
                "data": user
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": "Utilisateur non trouvé"
            }), 404
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/user/<user_id>/history', methods=['GET'])
def get_user_history(user_id):
    """
    Obtenir l'historique d'authentification d'un utilisateur
    
    Query params:
    - limit: Nombre de résultats (défaut: 20)
    """
    try:
        limit = request.args.get('limit', 20, type=int)
        
        history = auth_system.get_authentication_history(user_id, limit)
        
        return jsonify({
            "success": True,
            "user_id": user_id,
            "history": history,
            "count": len(history)
        }), 200
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/user/<user_id>/biometric', methods=['PUT'])
def update_biometric(user_id):
    """
    Mettre à jour les données biométriques d'un utilisateur
    
    Body JSON:
    {
        "biometric_type": "face"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'biometric_type' not in data:
            return jsonify({
                "success": False,
                "error": "biometric_type est requis"
            }), 400
        
        biometric_type = data['biometric_type']
        
        success = auth_system.update_biometric_data(user_id, biometric_type)
        
        if success:
            return jsonify({
                "success": True,
                "message": "Données biométriques mises à jour"
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": "Échec de la mise à jour"
            }), 500
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/user/<user_id>', methods=['DELETE'])
def delete_user(user_id):
    """Supprimer (désactiver) un utilisateur"""
    try:
        success = auth_system.delete_user(user_id)
        
        if success:
            return jsonify({
                "success": True,
                "message": "Utilisateur désactivé"
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": "Échec de la suppression"
            }), 500
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Obtenir les statistiques du système"""
    try:
        report = auth_system.generate_report()
        
        return jsonify({
            "success": True,
            "data": report
        }), 200
    
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint de santé pour monitoring"""
    try:
        # Vérifier la connexion à la base de données
        auth_system.db.connect()
        auth_system.db.disconnect()
        
        return jsonify({
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0"
        }), 200
    
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 503

# Gestion des erreurs
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Endpoint non trouvé"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Erreur interne du serveur"
    }), 500

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        "success": False,
        "error": "Méthode HTTP non autorisée"
    }), 405

# Middleware pour logger les requêtes
@app.before_request
def log_request():
    """Logger chaque requête"""
    print(f"{datetime.now()} - {request.method} {request.path}")

@app.after_request
def log_response(response):
    """Logger chaque réponse"""
    print(f"{datetime.now()} - Response: {response.status_code}")
    return response

if __name__ == '__main__':
    print("🌐 Démarrage de l'API REST...")
    print(f"📍 URL: http://{config.API_HOST}:{config.API_PORT}")
    print("\n📚 Documentation disponible sur: /")
    
    app.run(
        host=config.API_HOST,
        port=config.API_PORT,
        debug=config.API_DEBUG
    )