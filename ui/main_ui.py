"""
Interface graphique complète avec authentification et espace personnel
Version testée et fonctionnelle
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
from security.authentication import BiometricAuthenticator

# Import optionnel du système de transactions
try:
    from transaction_system import TransactionSystem
    TRANSACTIONS_AVAILABLE = True
except ImportError:
    TRANSACTIONS_AVAILABLE = False
    print("⚠️ Module transactions non disponible")

import config

class BiometricAuthUI:
    def __init__(self, root):
        self.root = root
        self.root.title(config.UI_WINDOW_TITLE)
        self.root.geometry("900x650")
        self.root.resizable(True, True)
        
        # Systèmes
        self.auth_system = BiometricAuthenticator()
        if TRANSACTIONS_AVAILABLE:
            self.trans_system = TransactionSystem()
        else:
            self.trans_system = None
        
        # Utilisateur connecté
        self.current_user = None
        self.user_info = None
        
        # Initialiser la base de données
        self.auth_system.db.connect()
        self.auth_system.db.create_tables()
        self.auth_system.db.disconnect()
        
        # Afficher le menu principal
        self.show_main_menu()
        
        print("✅ Interface graphique initialisée")
    
    def clear_window(self):
        """Nettoyer la fenêtre"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def show_main_menu(self):
        """Afficher le menu principal"""
        self.clear_window()
        self.root.geometry("900x650")
        
        # En-tête
        header = tk.Frame(self.root, bg="#4CAF50", height=100)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="🔐 Système d'Authentification Biométrique",
            font=("Arial", 20, "bold"),
            bg="#4CAF50",
            fg="white"
        ).pack(pady=30)
        
        # Corps
        body = tk.Frame(self.root, bg="#f0f0f0")
        body.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(
            body,
            text="Bienvenue ! Que souhaitez-vous faire ?",
            font=("Arial", 16, "bold"),
            bg="#f0f0f0"
        ).pack(pady=40)
        
        button_frame = tk.Frame(body, bg="#f0f0f0")
        button_frame.pack(pady=20)
        
        # Bouton Se connecter
        tk.Button(
            button_frame,
            text="🔐 Se Connecter\n(Accéder à mon espace)",
            font=("Arial", 13, "bold"),
            bg="#2196F3",
            fg="white",
            padx=40,
            pady=25,
            command=self.show_login_screen,
            width=30,
            height=3
        ).pack(pady=10)
        
        # Bouton Créer un compte
        tk.Button(
            button_frame,
            text="📝 Créer un Compte\n(Nouvel utilisateur)",
            font=("Arial", 13, "bold"),
            bg="#4CAF50",
            fg="white",
            padx=40,
            pady=25,
            command=self.show_admin_panel,
            width=30,
            height=3
        ).pack(pady=10)
        
        # Bouton Administration
        tk.Button(
            button_frame,
            text="⚙️ Administration\n(Gestion système)",
            font=("Arial", 13, "bold"),
            bg="#FF9800",
            fg="white",
            padx=40,
            pady=25,
            command=self.show_admin_panel,
            width=30,
            height=3
        ).pack(pady=10)
    
    def show_login_screen(self):
        """Écran de connexion"""
        self.clear_window()
        
        # En-tête
        header = tk.Frame(self.root, bg="#2196F3", height=100)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="🔐 Connexion - Authentification Biométrique",
            font=("Arial", 22, "bold"),
            bg="#2196F3",
            fg="white"
        ).pack(pady=30)
        
        # Corps
        body = tk.Frame(self.root, bg="#f0f0f0")
        body.pack(fill=tk.BOTH, expand=True, pady=30)
        
        tk.Label(
            body,
            text="Sélectionnez votre compte",
            font=("Arial", 14, "bold"),
            bg="#f0f0f0"
        ).pack(pady=20)
        
        # Sélection utilisateur
        self.user_combo = ttk.Combobox(
            body,
            width=50,
            font=("Arial", 12),
            state="readonly"
        )
        self.user_combo.pack(pady=15)
        
        # Charger les utilisateurs
        self.load_users()
        
        # Boutons
        btn_frame = tk.Frame(body, bg="#f0f0f0")
        btn_frame.pack(pady=30)
        
        tk.Button(
            btn_frame,
            text="🔐 S'Authentifier",
            font=("Arial", 13, "bold"),
            bg="#4CAF50",
            fg="white",
            padx=30,
            pady=15,
            command=self.authenticate_and_login
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            btn_frame,
            text="← Retour",
            font=("Arial", 11),
            bg="#666",
            fg="white",
            padx=20,
            pady=10,
            command=self.show_main_menu
        ).pack(side=tk.LEFT, padx=10)
        
        # Instructions
        instructions = """
        📌 Instructions:
        • Assurez-vous d'avoir un bon éclairage
        • Regardez bien la caméra
        • Appuyez sur ESPACE pour capturer
        """
        tk.Label(
            body,
            text=instructions,
            font=("Arial", 10),
            bg="#f0f0f0",
            fg="#666",
            justify=tk.LEFT
        ).pack(pady=20)
    
    def load_users(self):
        """Charger la liste des utilisateurs"""
        try:
            users = self.auth_system.list_users()
            if not users:
                messagebox.showwarning(
                    "Aucun utilisateur",
                    "Aucun compte trouvé.\nVeuillez créer un compte d'abord."
                )
                self.show_main_menu()
                return
            
            user_list = [f"{u['user_id']} - {u['name']}" for u in users]
            self.user_combo['values'] = user_list
            self.user_combo.current(0)
            
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger les utilisateurs: {e}")
    
    def authenticate_and_login(self):
        """Authentifier et connecter l'utilisateur"""
        selection = self.user_combo.get()
        
        if not selection:
            messagebox.showerror("Erreur", "Sélectionnez un utilisateur")
            return
        
        user_id = selection.split(" - ")[0]
        
        # Authentification biométrique
        print(f"Authentification de {user_id}...")
        result = self.auth_system.authenticate_user(user_id, "face")
        
        if result["success"]:
            self.current_user = user_id
            self.user_info = self.auth_system.get_user_info(user_id)
            
            # Créer le compte bancaire si disponible
            if self.trans_system:
                self.trans_system.create_account_for_user(user_id)
            
            messagebox.showinfo(
                "✅ Authentification Réussie",
                f"Bienvenue {self.user_info['name']} !\n\n"
                f"Confiance: {result.get('confidence', 0):.2f}%\n\n"
                f"Vous allez accéder à votre espace personnel."
            )
            
            # Rediriger vers l'espace personnel
            self.show_personal_space()
        else:
            messagebox.showerror(
                "❌ Authentification Échouée",
                f"Accès refusé\n\n"
                f"Raison: {result.get('message', 'Erreur inconnue')}\n"
                f"Confiance: {result.get('confidence', 0):.2f}%"
            )
    
    def show_personal_space(self):
        """Afficher l'espace personnel"""
        self.clear_window()
        self.root.geometry("1100x750")
        
        # En-tête personnalisé
        header = tk.Frame(self.root, bg="#2196F3", height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text=f"👤 {self.user_info['name']}",
            font=("Arial", 18, "bold"),
            bg="#2196F3",
            fg="white"
        ).pack(side=tk.LEFT, padx=20, pady=20)
        
        tk.Label(
            header,
            text=f"ID: {self.current_user}",
            font=("Arial", 11),
            bg="#2196F3",
            fg="white"
        ).pack(side=tk.LEFT)
        
        tk.Button(
            header,
            text="🚪 Déconnexion",
            font=("Arial", 11, "bold"),
            bg="#f44336",
            fg="white",
            padx=15,
            pady=8,
            command=self.logout
        ).pack(side=tk.RIGHT, padx=20, pady=20)
        
        # Notebook pour les onglets
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Onglet Tableau de bord
        dashboard_frame = self.create_dashboard_tab()
        notebook.add(dashboard_frame, text="🏠 Tableau de Bord")
        
        # Onglet Transactions (si disponible)
        if self.trans_system:
            trans_frame = self.create_transactions_tab()
            notebook.add(trans_frame, text="💳 Mes Transactions")
        
        # Onglet Profil
        profile_frame = self.create_profile_tab()
        notebook.add(profile_frame, text="👤 Mon Profil")
        
        # Onglet Historique
        history_frame = self.create_history_tab()
        notebook.add(history_frame, text="📜 Historique")
        
        # Barre de statut
        status_bar = tk.Label(
            self.root,
            text=f"Connecté en tant que: {self.user_info['name']} • {datetime.now().strftime('%H:%M:%S')}",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg="#e0e0e0"
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_dashboard_tab(self):
        """Créer le tableau de bord"""
        frame = ttk.Frame()
        
        # Titre
        tk.Label(
            frame,
            text=f"Bienvenue, {self.user_info['name']} !",
            font=("Arial", 18, "bold")
        ).pack(pady=20)
        
        # Informations personnelles
        info_frame = tk.LabelFrame(
            frame,
            text="📋 Mes Informations",
            font=("Arial", 13, "bold"),
            padx=20,
            pady=20
        )
        info_frame.pack(fill=tk.X, padx=30, pady=10)
        
        info_data = [
            ("Nom complet:", self.user_info['name']),
            ("ID Utilisateur:", self.user_info['user_id']),
            ("Email:", self.user_info.get('email', 'Non renseigné')),
            ("Téléphone:", self.user_info.get('phone', 'Non renseigné')),
            ("Date d'inscription:", self.user_info['created_at'][:10]),
            ("Types biométriques:", ", ".join(self.user_info.get('biometric_types', []))),
        ]
        
        for i, (label, value) in enumerate(info_data):
            tk.Label(
                info_frame,
                text=label,
                font=("Arial", 11, "bold")
            ).grid(row=i, column=0, sticky=tk.W, pady=5)
            
            tk.Label(
                info_frame,
                text=value,
                font=("Arial", 11)
            ).grid(row=i, column=1, sticky=tk.W, padx=20, pady=5)
        
        # Compte bancaire
        if self.trans_system:
            try:
                account = self.trans_system.get_account_info(self.current_user)
                if account:
                    bank_frame = tk.LabelFrame(
                        frame,
                        text="💰 Mon Compte Bancaire",
                        font=("Arial", 13, "bold"),
                        padx=20,
                        pady=20
                    )
                    bank_frame.pack(fill=tk.X, padx=30, pady=10)
                    
                    tk.Label(
                        bank_frame,
                        text=f"Numéro de compte: {account['account_number']}",
                        font=("Arial", 12)
                    ).pack(anchor=tk.W, pady=5)
                    
                    tk.Label(
                        bank_frame,
                        text=f"Solde disponible: {account['balance']:,.0f} {account['currency']}",
                        font=("Arial", 16, "bold"),
                        fg="#4CAF50"
                    ).pack(anchor=tk.W, pady=5)
                    
                    tk.Label(
                        bank_frame,
                        text=f"Type de compte: {account['account_type']}",
                        font=("Arial", 11)
                    ).pack(anchor=tk.W, pady=5)
            except Exception as e:
                print(f"Erreur chargement compte: {e}")
        
        return frame
    
    def create_transactions_tab(self):
        """Créer l'onglet transactions"""
        frame = ttk.Frame()
        
        tk.Label(
            frame,
            text="Mes Transactions Bancaires",
            font=("Arial", 16, "bold")
        ).pack(pady=20)
        
        # Boutons d'action
        btn_frame = tk.Frame(frame)
        btn_frame.pack(pady=10)
        
        tk.Button(
            btn_frame,
            text="💸 Virement",
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10),
            padx=15,
            pady=8,
            command=self.show_transfer_dialog
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="🔄 Rafraîchir",
            bg="#666",
            fg="white",
            font=("Arial", 10),
            padx=15,
            pady=8,
            command=lambda: self.load_transactions(trans_tree)
        ).pack(side=tk.LEFT, padx=5)
        
        # Liste des transactions
        list_frame = tk.Frame(frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        trans_tree = ttk.Treeview(
            list_frame,
            columns=("Date", "Type", "Montant", "Destinataire", "Solde"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        
        trans_tree.heading("Date", text="Date")
        trans_tree.heading("Type", text="Type")
        trans_tree.heading("Montant", text="Montant (XOF)")
        trans_tree.heading("Destinataire", text="Destinataire")
        trans_tree.heading("Solde", text="Solde Après")
        
        trans_tree.column("Date", width=150)
        trans_tree.column("Type", width=120)
        trans_tree.column("Montant", width=120)
        trans_tree.column("Destinataire", width=200)
        trans_tree.column("Solde", width=120)
        
        trans_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=trans_tree.yview)
        
        # Charger les transactions
        self.load_transactions(trans_tree)
        
        return frame
    
    def load_transactions(self, tree):
        """Charger les transactions dans le treeview"""
        if not self.trans_system:
            return
        
        # Vider
        for item in tree.get_children():
            tree.delete(item)
        
        # Charger
        try:
            transactions = self.trans_system.get_transactions(self.current_user, limit=50)
            
            for trans in transactions:
                date = trans['timestamp'][:16].replace('T', ' ')
                trans_type = trans['transaction_type']
                amount = f"{trans['amount']:,.0f}"
                recipient = trans['recipient'] or "-"
                balance = f"{trans['balance_after']:,.0f}"
                
                tag = "credit" if trans_type in ["DEPOT", "VIREMENT_RECU"] else "debit"
                
                tree.insert(
                    "",
                    tk.END,
                    values=(date, trans_type, amount, recipient, balance),
                    tags=(tag,)
                )
            
            tree.tag_configure("credit", background="#c8e6c9")
            tree.tag_configure("debit", background="#ffcdd2")
        except Exception as e:
            print(f"Erreur chargement transactions: {e}")
    
    def show_transfer_dialog(self):
        """Afficher le dialogue de virement"""
        dialog = tk.Toplevel(self.root)
        dialog.title("💸 Effectuer un Virement")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(
            dialog,
            text="Effectuer un Virement",
            font=("Arial", 14, "bold")
        ).pack(pady=20)
        
        form = tk.Frame(dialog)
        form.pack(pady=10)
        
        tk.Label(form, text="Destinataire:", font=("Arial", 10)).grid(row=0, column=0, sticky=tk.W, pady=5, padx=10)
        recipient_entry = tk.Entry(form, width=30)
        recipient_entry.grid(row=0, column=1, pady=5, padx=10)
        
        tk.Label(form, text="Montant (XOF):", font=("Arial", 10)).grid(row=1, column=0, sticky=tk.W, pady=5, padx=10)
        amount_entry = tk.Entry(form, width=30)
        amount_entry.grid(row=1, column=1, pady=5, padx=10)
        
        tk.Label(form, text="Description:", font=("Arial", 10)).grid(row=2, column=0, sticky=tk.W, pady=5, padx=10)
        desc_entry = tk.Entry(form, width=30)
        desc_entry.grid(row=2, column=1, pady=5, padx=10)
        
        def execute_transfer():
            try:
                recipient = recipient_entry.get().strip()
                amount = float(amount_entry.get())
                description = desc_entry.get().strip() or "Virement"
                
                if not recipient or amount <= 0:
                    messagebox.showerror("Erreur", "Données invalides", parent=dialog)
                    return
                
                result = self.trans_system.make_transaction(
                    self.current_user,
                    "VIREMENT",
                    amount,
                    recipient,
                    description
                )
                
                if result["success"]:
                    messagebox.showinfo(
                        "Succès",
                        f"Virement effectué!\n\n"
                        f"Montant: {amount:,.0f} XOF\n"
                        f"Destinataire: {recipient}\n"
                        f"Nouveau solde: {result['balance_after']:,.0f} XOF",
                        parent=dialog
                    )
                    dialog.destroy()
                else:
                    messagebox.showerror(
                        "Erreur",
                        result.get("error", "Échec de la transaction"),
                        parent=dialog
                    )
            except ValueError:
                messagebox.showerror("Erreur", "Montant invalide", parent=dialog)
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur: {str(e)}", parent=dialog)
        
        tk.Button(
            dialog,
            text="✅ Confirmer le Virement",
            bg="#4CAF50",
            fg="white",
            font=("Arial", 11, "bold"),
            padx=20,
            pady=10,
            command=execute_transfer
        ).pack(pady=20)
        
        tk.Button(
            dialog,
            text="Annuler",
            bg="#666",
            fg="white",
            padx=15,
            pady=8,
            command=dialog.destroy
        ).pack()
    
    def create_profile_tab(self):
        """Créer l'onglet profil"""
        frame = ttk.Frame()
        
        tk.Label(
            frame,
            text="Mon Profil Utilisateur",
            font=("Arial", 16, "bold")
        ).pack(pady=20)
        
        # Afficher les infos détaillées
        info_text = f"""
╔════════════════════════════════════════════════════╗
║              INFORMATIONS PERSONNELLES              ║
╚════════════════════════════════════════════════════╝

Nom complet      : {self.user_info['name']}
ID Utilisateur   : {self.user_info['user_id']}
Email            : {self.user_info.get('email', 'Non renseigné')}
Téléphone        : {self.user_info.get('phone', 'Non renseigné')}

╔════════════════════════════════════════════════════╗
║                   COMPTE                            ║
╚════════════════════════════════════════════════════╝

Date de création : {self.user_info['created_at'][:10]}
Dernière MàJ     : {self.user_info.get('updated_at', 'N/A')[:10]}
Statut           : {'✅ Actif' if self.user_info['is_active'] else '❌ Inactif'}

╔════════════════════════════════════════════════════╗
║                   SÉCURITÉ                          ║
╚════════════════════════════════════════════════════╝

Types biométriques : {', '.join(self.user_info.get('biometric_types', []))}
Tentatives échouées: {self.user_info.get('failed_attempts', 0)}
        """
        
        text_widget = scrolledtext.ScrolledText(
            frame,
            height=22,
            width=70,
            font=("Courier", 10)
        )
        text_widget.pack(pady=20, padx=20)
        text_widget.insert(tk.END, info_text)
        text_widget.config(state=tk.DISABLED)
        
        return frame
    
    def create_history_tab(self):
        """Créer l'onglet historique"""
        frame = ttk.Frame()
        
        tk.Label(
            frame,
            text="Historique de mes Authentifications",
            font=("Arial", 16, "bold")
        ).pack(pady=20)
        
        # Liste
        list_frame = tk.Frame(frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        history_tree = ttk.Treeview(
            list_frame,
            columns=("Date", "Type", "Statut", "Confiance"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        
        history_tree.heading("Date", text="Date/Heure")
        history_tree.heading("Type", text="Type")
        history_tree.heading("Statut", text="Statut")
        history_tree.heading("Confiance", text="Confiance")
        
        history_tree.column("Date", width=200)
        history_tree.column("Type", width=150)
        history_tree.column("Statut", width=150)
        history_tree.column("Confiance", width=150)
        
        history_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=history_tree.yview)
        
        # Charger l'historique
        try:
            history = self.auth_system.get_authentication_history(self.current_user, limit=50)
            
            for log in history:
                timestamp = log.get("timestamp", "")[:19]
                bio_type = log.get("biometric_type", "N/A")
                status = log.get("status", "N/A")
                confidence = log.get("confidence_score", 0)
                
                tag = "success" if status == "SUCCESS" else "failed"
                
                history_tree.insert(
                    "",
                    tk.END,
                    values=(timestamp, bio_type, status, f"{confidence:.2f}%"),
                    tags=(tag,)
                )
            
            history_tree.tag_configure("success", background="#c8e6c9")
            history_tree.tag_configure("failed", background="#ffcdd2")
        except Exception as e:
            print(f"Erreur chargement historique: {e}")
        
        return frame
    
    def logout(self):
        """Déconnexion"""
        confirm = messagebox.askyesno(
            "Déconnexion",
            "Voulez-vous vraiment vous déconnecter?"
        )
        
        if confirm:
            self.current_user = None
            self.user_info = None
            self.show_main_menu()
    
    def show_admin_panel(self):
        """Afficher le panneau d'administration"""
        self.clear_window()
        
        # En-tête
        header = tk.Frame(self.root, bg="#4CAF50", height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="⚙️ Administration",
            font=("Arial", 20, "bold"),
            bg="#4CAF50",
            fg="white"
        ).pack(pady=20)
        
        tk.Button(
            header,
            text="← Menu Principal",
            font=("Arial", 10),
            bg="#666",
            fg="white",
            padx=10,
            pady=5,
            command=self.show_main_menu
        ).place(x=10, y=25)
        
        # Notebook admin
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Onglet Enregistrement
        reg_frame = self.create_registration_form()
        notebook.add(reg_frame, text="📝 Nouvel Utilisateur")
        
        # Onglet Gestion
        mgmt_frame = self.create_management_form()
        notebook.add(mgmt_frame, text="👥 Gestion")
        
        # Barre de statut
        tk.Label(
            self.root,
            text="Mode Administration",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg="#e0e0e0"
        ).pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_registration_form(self):
        """Créer le formulaire d'enregistrement"""
        frame = ttk.Frame()
        
        tk.Label(
            frame,
            text="Enregistrer un Nouvel Utilisateur",
            font=("Arial", 16, "bold")
        ).pack(pady=20)
        
        # Formulaire
        form = ttk.Frame(frame)
        form.pack(pady=20)
        
        ttk.Label(form, text="Nom complet:", font=("Arial", 11)).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        name_entry = ttk.Entry(form, width=30, font=("Arial", 11))
        name_entry.grid(row=0, column=1, padx=10, pady=10)
        
        ttk.Label(form, text="Email:", font=("Arial", 11)).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        email_entry = ttk.Entry(form, width=30, font=("Arial", 11))
        email_entry.grid(row=1, column=1, padx=10, pady=10)
        
        ttk.Label(form, text="Téléphone:", font=("Arial", 11)).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        phone_entry = ttk.Entry(form, width=30, font=("Arial", 11))
        phone_entry.grid(row=2, column=1, padx=10, pady=10)
        
        ttk.Label(form, text="Types biométriques:", font=("Arial", 11)).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        
        bio_frame = ttk.Frame(form)
        bio_frame.grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        face_var = tk.BooleanVar(value=True)
        fingerprint_var = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(bio_frame, text="Reconnaissance faciale", variable=face_var).pack(anchor=tk.W)
        ttk.Checkbutton(bio_frame, text="Empreinte digitale", variable=fingerprint_var).pack(anchor=tk.W)
        
        # Zone de résultat
        result_label = ttk.Label(frame, text="Résultat:", font=("Arial", 11, "bold"))
        result_label.pack(pady=10)
        
        result_text = scrolledtext.ScrolledText(frame, height=10, width=70, font=("Courier", 10))
        result_text.pack(pady=10)
        
        def register():
            name = name_entry.get().strip()
            email = email_entry.get().strip() or None
            phone = phone_entry.get().strip() or None
            
            if not name:
                messagebox.showerror("Erreur", "Le nom est obligatoire")
                return
            
            bio_types = []
            if face_var.get():
                bio_types.append("face")
            if fingerprint_var.get():
                bio_types.append("fingerprint")
            
            if not bio_types:
                messagebox.showerror("Erreur", "Sélectionnez au moins un type biométrique")
                return
            
            result_text.delete(1.0, tk.END)
            result_text.insert(tk.END, "🔄 Enregistrement en cours...\n\n")
            self.root.update()
            
            try:
                result = self.auth_system.register_user(
                    name=name,
                    email=email,
                    phone=phone,
                    biometric_types=bio_types
                )
                
                if result:
                    msg = f"✅ UTILISATEUR ENREGISTRÉ\n\n"
                    msg += f"ID: {result['user_id']}\n"
                    msg += f"Nom: {result['name']}\n"
                    if result.get('email'):
                        msg += f"Email: {result['email']}\n"
                    msg += f"Types: {', '.join(result['biometric_types'])}\n"
                    
                    result_text.insert(tk.END, msg)
                    messagebox.showinfo("Succès", "Utilisateur enregistré!")
                    
                    name_entry.delete(0, tk.END)
                    email_entry.delete(0, tk.END)
                    phone_entry.delete(0, tk.END)
                else:
                    result_text.insert(tk.END, "❌ Échec\n")
                    messagebox.showerror("Erreur", "Échec de l'enregistrement")
            except Exception as e:
                result_text.insert(tk.END, f"❌ Erreur: {str(e)}\n")
                messagebox.showerror("Erreur", str(e))
        
        tk.Button(
            frame,
            text="🚀 Enregistrer",
            font=("Arial", 12, "bold"),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=10,
            command=register
        ).pack(pady=20)
        
        return frame
    
    def create_management_form(self):
        """Créer le formulaire de gestion"""
        frame = ttk.Frame()
        
        tk.Label(
            frame,
            text="Gestion des Utilisateurs",
            font=("Arial", 16, "bold")
        ).pack(pady=20)
        
        # Boutons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        
        def refresh_list():
            for item in user_tree.get_children():
                user_tree.delete(item)
            
            users = self.auth_system.list_users()
            for user in users:
                bio_types = ", ".join(user.get("biometric_types", []))
                created_date = user.get("created_at", "")[:10]
                
                user_tree.insert(
                    "",
                    tk.END,
                    values=(
                        user["user_id"],
                        user["name"],
                        user.get("email", "N/A"),
                        bio_types,
                        created_date
                    )
                )
        
        ttk.Button(btn_frame, text="🔄 Rafraîchir", command=refresh_list).pack(side=tk.LEFT, padx=5)
        
        # Liste
        list_frame = ttk.Frame(frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        user_tree = ttk.Treeview(
            list_frame,
            columns=("ID", "Nom", "Email", "Biométrie", "Date"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        
        user_tree.heading("ID", text="ID")
        user_tree.heading("Nom", text="Nom")
        user_tree.heading("Email", text="Email")
        user_tree.heading("Biométrie", text="Biométrie")
        user_tree.heading("Date", text="Date")
        
        user_tree.column("ID", width=150)
        user_tree.column("Nom", width=150)
        user_tree.column("Email", width=180)
        user_tree.column("Biométrie", width=150)
        user_tree.column("Date", width=150)
        
        user_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=user_tree.yview)
        
        # Charger
        refresh_list()
        
        return frame

def main():
    """Lancer l'application"""
    root = tk.Tk()
    app = BiometricAuthUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()