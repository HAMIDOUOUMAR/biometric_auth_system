"""
Système de transactions bancaires simulé avec authentification biométrique
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

class TransactionSystem:
    def __init__(self, db_path="data/transactions.db"):
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        self.init_database()
    
    def connect(self):
        """Connexion à la base de données"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
    
    def disconnect(self):
        """Fermer la connexion"""
        if self.connection:
            self.connection.close()
    
    def init_database(self):
        """Initialiser les tables"""
        self.connect()
        
        # Table des comptes bancaires
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS bank_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT UNIQUE NOT NULL,
                account_number TEXT UNIQUE NOT NULL,
                balance REAL DEFAULT 10000.00,
                currency TEXT DEFAULT 'XOF',
                account_type TEXT DEFAULT 'COURANT',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        # Table des transactions
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                transaction_type TEXT NOT NULL,
                amount REAL NOT NULL,
                recipient TEXT,
                description TEXT,
                balance_before REAL,
                balance_after REAL,
                status TEXT DEFAULT 'COMPLETED',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        # Table des bénéficiaires
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS beneficiaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                beneficiary_name TEXT NOT NULL,
                beneficiary_account TEXT NOT NULL,
                bank_name TEXT,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        self.connection.commit()
        self.disconnect()
        print("✅ Base de données des transactions initialisée")
    
    def create_account_for_user(self, user_id, initial_balance=10000.00):
        """Créer un compte bancaire pour un utilisateur"""
        self.connect()
        
        try:
            # Vérifier si le compte existe déjà
            self.cursor.execute("""
                SELECT * FROM bank_accounts WHERE user_id = ?
            """, (user_id,))
            
            if self.cursor.fetchone():
                print(f"✅ Compte déjà existant pour {user_id}")
                self.disconnect()
                return True
            
            # Générer un numéro de compte
            account_number = f"TG{random.randint(10000000, 99999999)}"
            
            self.cursor.execute("""
                INSERT INTO bank_accounts (user_id, account_number, balance)
                VALUES (?, ?, ?)
            """, (user_id, account_number, initial_balance))
            
            self.connection.commit()
            print(f"✅ Compte créé: {account_number} - Solde: {initial_balance} XOF")
            
            # Créer quelques transactions fictives
            self._create_sample_transactions(user_id)
            
            self.disconnect()
            return True
        
        except Exception as e:
            print(f"❌ Erreur: {e}")
            self.disconnect()
            return False
    
    def _create_sample_transactions(self, user_id):
        """Créer des transactions d'exemple"""
        sample_transactions = [
            ("DEPOT", 5000, None, "Salaire mensuel"),
            ("RETRAIT", 2000, None, "Retrait GAB"),
            ("VIREMENT", 1500, "Jean Kouassi", "Remboursement"),
            ("DEPOT", 3000, None, "Virement reçu"),
            ("PAIEMENT", 500, "MTN Mobile Money", "Recharge téléphonique"),
        ]
        
        current_balance = 10000.00
        
        for trans_type, amount, recipient, desc in sample_transactions:
            # Calculer le nouveau solde
            if trans_type in ["DEPOT", "VIREMENT_RECU"]:
                new_balance = current_balance + amount
            else:
                new_balance = current_balance - amount
            
            # Date aléatoire dans les 30 derniers jours
            days_ago = random.randint(1, 30)
            timestamp = datetime.now() - timedelta(days=days_ago)
            
            self.cursor.execute("""
                INSERT INTO transactions 
                (user_id, transaction_type, amount, recipient, description, 
                 balance_before, balance_after, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (user_id, trans_type, amount, recipient, desc, 
                  current_balance, new_balance, timestamp))
            
            current_balance = new_balance
        
        # Mettre à jour le solde final
        self.cursor.execute("""
            UPDATE bank_accounts 
            SET balance = ?
            WHERE user_id = ?
        """, (current_balance, user_id))
        
        self.connection.commit()
    
    def get_account_info(self, user_id):
        """Récupérer les informations du compte"""
        self.connect()
        
        self.cursor.execute("""
            SELECT * FROM bank_accounts WHERE user_id = ?
        """, (user_id,))
        
        account = self.cursor.fetchone()
        self.disconnect()
        
        return dict(account) if account else None
    
    def get_transactions(self, user_id, limit=10):
        """Récupérer l'historique des transactions"""
        self.connect()
        
        self.cursor.execute("""
            SELECT * FROM transactions 
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (user_id, limit))
        
        transactions = self.cursor.fetchall()
        self.disconnect()
        
        return [dict(t) for t in transactions]
    
    def make_transaction(self, user_id, trans_type, amount, recipient=None, description=None):
        """Effectuer une transaction"""
        self.connect()
        
        try:
            # Récupérer le solde actuel
            account = self.get_account_info(user_id)
            if not account:
                return {"success": False, "error": "Compte non trouvé"}
            
            current_balance = account['balance']
            
            # Vérifier le solde pour les retraits/paiements
            if trans_type in ["RETRAIT", "VIREMENT", "PAIEMENT"]:
                if current_balance < amount:
                    return {
                        "success": False,
                        "error": "Solde insuffisant",
                        "balance": current_balance
                    }
                new_balance = current_balance - amount
            else:
                new_balance = current_balance + amount
            
            # Enregistrer la transaction
            self.cursor.execute("""
                INSERT INTO transactions 
                (user_id, transaction_type, amount, recipient, description,
                 balance_before, balance_after)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (user_id, trans_type, amount, recipient, description,
                  current_balance, new_balance))
            
            # Mettre à jour le solde
            self.cursor.execute("""
                UPDATE bank_accounts 
                SET balance = ?
                WHERE user_id = ?
            """, (new_balance, user_id))
            
            self.connection.commit()
            self.disconnect()
            
            return {
                "success": True,
                "transaction_id": self.cursor.lastrowid,
                "balance_before": current_balance,
                "balance_after": new_balance,
                "amount": amount,
                "type": trans_type
            }
        
        except Exception as e:
            self.disconnect()
            return {"success": False, "error": str(e)}
    
    def add_beneficiary(self, user_id, beneficiary_name, beneficiary_account, bank_name=None):
        """Ajouter un bénéficiaire"""
        self.connect()
        
        try:
            self.cursor.execute("""
                INSERT INTO beneficiaries (user_id, beneficiary_name, beneficiary_account, bank_name)
                VALUES (?, ?, ?, ?)
            """, (user_id, beneficiary_name, beneficiary_account, bank_name))
            
            self.connection.commit()
            self.disconnect()
            
            return {"success": True, "message": "Bénéficiaire ajouté"}
        
        except Exception as e:
            self.disconnect()
            return {"success": False, "error": str(e)}
    
    def get_beneficiaries(self, user_id):
        """Récupérer les bénéficiaires"""
        self.connect()
        
        self.cursor.execute("""
            SELECT * FROM beneficiaries WHERE user_id = ?
        """, (user_id,))
        
        beneficiaries = self.cursor.fetchall()
        self.disconnect()
        
        return [dict(b) for b in beneficiaries]
    
    def get_account_stats(self, user_id):
        """Statistiques du compte"""
        self.connect()
        
        # Total dépenses
        self.cursor.execute("""
            SELECT SUM(amount) as total
            FROM transactions
            WHERE user_id = ? AND transaction_type IN ('RETRAIT', 'VIREMENT', 'PAIEMENT')
            AND timestamp >= date('now', '-30 days')
        """, (user_id,))
        total_expenses = self.cursor.fetchone()['total'] or 0
        
        # Total revenus
        self.cursor.execute("""
            SELECT SUM(amount) as total
            FROM transactions
            WHERE user_id = ? AND transaction_type IN ('DEPOT', 'VIREMENT_RECU')
            AND timestamp >= date('now', '-30 days')
        """, (user_id,))
        total_income = self.cursor.fetchone()['total'] or 0
        
        # Nombre de transactions
        self.cursor.execute("""
            SELECT COUNT(*) as count
            FROM transactions
            WHERE user_id = ?
        """, (user_id,))
        transaction_count = self.cursor.fetchone()['count']
        
        self.disconnect()
        
        return {
            "total_expenses": total_expenses,
            "total_income": total_income,
            "transaction_count": transaction_count,
            "net_flow": total_income - total_expenses
        }

# Test
if __name__ == "__main__":
    print("🧪 Test du système de transactions\n")
    
    trans_sys = TransactionSystem()
    
    # Créer un compte test
    test_user = "USER_TEST123"
    trans_sys.create_account_for_user(test_user)
    
    # Récupérer les infos
    account = trans_sys.get_account_info(test_user)
    print(f"\n📊 Compte: {account['account_number']}")
    print(f"💰 Solde: {account['balance']} {account['currency']}")
    
    # Transactions
    transactions = trans_sys.get_transactions(test_user)
    print(f"\n📜 Historique ({len(transactions)} transactions)")
    
    # Stats
    stats = trans_sys.get_account_stats(test_user)
    print(f"\n📈 Statistiques (30 jours):")
    print(f"   Revenus: {stats['total_income']} XOF")
    print(f"   Dépenses: {stats['total_expenses']} XOF")
    
    print("\n✅ Test réussi!")