"""
Interface graphique principale du système d'authentification biométrique
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime
from security.authentication import BiometricAuthenticator
import config

class BiometricAuthUI:
    def __init__(self, root):
        self.root = root
        self.root.title(config.UI_WINDOW_TITLE)
        self.root.geometry(f"{config.UI_WINDOW_WIDTH}x{config.UI_WINDOW_HEIGHT}")
        self.root.resizable(True, True)
        
        # Système d'authentification
        self.auth_system = BiometricAuthenticator()
        
        # Initialiser la base de données
        self.auth_system.db.connect()
        self.auth_system.db.create_tables()
        self.auth_system.db.disconnect()
        
        # Créer l'interface
        self.create_widgets()
        
        print("✅ Interface graphique initialisée")
    
    def create_widgets(self):
        """Créer tous les widgets de l'interface"""
        
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Couleurs
        bg_color = "#f0f0f0"
        primary_color = "#4CAF50"
        secondary_color = "#2196F3"
        danger_color = "#f44336"
        
        self.root.configure(bg=bg_color)
        
        # En-tête
        header_frame = tk.Frame(self.root, bg=primary_color, height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🔐 Système d'Authentification Biométrique",
            font=("Arial", 20, "bold"),
            bg=primary_color,
            fg="white"
        )
        title_label.pack(pady=20)
        
        # Notebook pour les onglets
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Onglet 1: Enregistrement
        self.create_registration_tab()
        
        # Onglet 2: Authentification
        self.create_authentication_tab()
        
        # Onglet 3: Gestion des utilisateurs
        self.create_management_tab()
        
        # Onglet 4: Statistiques
        self.create_stats_tab()
        
        # Barre de statut
        self.status_bar = tk.Label(
            self.root,
            text="Prêt",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            bg="#e0e0e0"
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_registration_tab(self):
        """Créer l'onglet d'enregistrement"""
        reg_frame = ttk.Frame(self.notebook)
        self.notebook.add(reg_frame, text="📝 Enregistrement")
        
        # Titre
        title = tk.Label(
            reg_frame,
            text="Enregistrer un nouvel utilisateur",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=20)
        
        # Formulaire
        form_frame = ttk.Frame(reg_frame)
        form_frame.pack(pady=20)
        
        # Nom
        ttk.Label(form_frame, text="Nom complet:", font=("Arial", 11)).grid(
            row=0, column=0, sticky=tk.W, padx=10, pady=10
        )
        self.reg_name = ttk.Entry(form_frame, width=30, font=("Arial", 11))
        self.reg_name.grid(row=0, column=1, padx=10, pady=10)
        
        # Email
        ttk.Label(form_frame, text="Email:", font=("Arial", 11)).grid(
            row=1, column=0, sticky=tk.W, padx=10, pady=10
        )
        self.reg_email = ttk.Entry(form_frame, width=30, font=("Arial", 11))
        self.reg_email.grid(row=1, column=1, padx=10, pady=10)
        
        # Téléphone
        ttk.Label(form_frame, text="Téléphone:", font=("Arial", 11)).grid(
            row=2, column=0, sticky=tk.W, padx=10, pady=10
        )
        self.reg_phone = ttk.Entry(form_frame, width=30, font=("Arial", 11))
        self.reg_phone.grid(row=2, column=1, padx=10, pady=10)
        
        # Types biométriques
        ttk.Label(form_frame, text="Types biométriques:", font=("Arial", 11)).grid(
            row=3, column=0, sticky=tk.W, padx=10, pady=10
        )
        
        bio_frame = ttk.Frame(form_frame)
        bio_frame.grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        self.face_var = tk.BooleanVar(value=True)
        self.fingerprint_var = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(
            bio_frame,
            text="Reconnaissance faciale",
            variable=self.face_var
        ).pack(anchor=tk.W)
        
        ttk.Checkbutton(
            bio_frame,
            text="Empreinte digitale",
            variable=self.fingerprint_var
        ).pack(anchor=tk.W)
        
        # Bouton d'enregistrement
        register_btn = tk.Button(
            reg_frame,
            text="🚀 Enregistrer l'utilisateur",
            font=("Arial", 12, "bold"),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=10,
            command=self.register_user
        )
        register_btn.pack(pady=20)
        
        # Zone de résultat
        result_label = ttk.Label(reg_frame, text="Résultat:", font=("Arial", 11, "bold"))
        result_label.pack(pady=10)
        
        self.reg_result = scrolledtext.ScrolledText(
            reg_frame,
            height=10,
            width=70,
            font=("Courier", 10)
        )
        self.reg_result.pack(pady=10)
    
    def create_authentication_tab(self):
        """Créer l'onglet d'authentification"""
        auth_frame = ttk.Frame(self.notebook)
        self.notebook.add(auth_frame, text="🔐 Authentification")
        
        # Titre
        title = tk.Label(
            auth_frame,
            text="Authentifier un utilisateur",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=20)
        
        # Formulaire
        form_frame = ttk.Frame(auth_frame)
        form_frame.pack(pady=20)
        
        # Liste des utilisateurs
        ttk.Label(form_frame, text="Sélectionner l'utilisateur:", font=("Arial", 11)).grid(
            row=0, column=0, sticky=tk.W, padx=10, pady=10
        )
        
        self.auth_user_combo = ttk.Combobox(
            form_frame,
            width=30,
            font=("Arial", 11),
            state="readonly"
        )
        self.auth_user_combo.grid(row=0, column=1, padx=10, pady=10)
        
        # Bouton rafraîchir
        refresh_btn = ttk.Button(
            form_frame,
            text="🔄 Rafraîchir",
            command=self.refresh_user_list
        )
        refresh_btn.grid(row=0, column=2, padx=5, pady=10)
        
        # Type biométrique
        ttk.Label(form_frame, text="Type d'authentification:", font=("Arial", 11)).grid(
            row=1, column=0, sticky=tk.W, padx=10, pady=10
        )
        
        self.auth_type_var = tk.StringVar(value="face")
        
        type_frame = ttk.Frame(form_frame)
        type_frame.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        ttk.Radiobutton(
            type_frame,
            text="Reconnaissance faciale",
            variable=self.auth_type_var,
            value="face"
        ).pack(anchor=tk.W)
        
        ttk.Radiobutton(
            type_frame,
            text="Empreinte digitale",
            variable=self.auth_type_var,
            value="fingerprint"
        ).pack(anchor=tk.W)
        
        # Bouton d'authentification
        auth_btn = tk.Button(
            auth_frame,
            text="🔓 Authentifier",
            font=("Arial", 12, "bold"),
            bg="#2196F3",
            fg="white",
            padx=20,
            pady=10,
            command=self.authenticate_user
        )
        auth_btn.pack(pady=20)
        
        # Zone de résultat
        result_label = ttk.Label(auth_frame, text="Résultat:", font=("Arial", 11, "bold"))
        result_label.pack(pady=10)
        
        self.auth_result = scrolledtext.ScrolledText(
            auth_frame,
            height=10,
            width=70,
            font=("Courier", 10)
        )
        self.auth_result.pack(pady=10)
        
        # Rafraîchir la liste au démarrage
        self.refresh_user_list()
    
    def create_management_tab(self):
        """Créer l'onglet de gestion"""
        mgmt_frame = ttk.Frame(self.notebook)
        self.notebook.add(mgmt_frame, text="👥 Gestion")
        
        # Titre
        title = tk.Label(
            mgmt_frame,
            text="Gestion des utilisateurs",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=20)
        
        # Boutons d'action
        btn_frame = ttk.Frame(mgmt_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame,
            text="🔄 Rafraîchir la liste",
            command=self.refresh_management_list
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="📊 Voir historique",
            command=self.view_history
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="🔄 Mettre à jour biométrie",
            command=self.update_biometric
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="❌ Désactiver utilisateur",
            command=self.delete_user
        ).pack(side=tk.LEFT, padx=5)
        
        # Liste des utilisateurs
        list_frame = ttk.Frame(mgmt_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        self.user_tree = ttk.Treeview(
            list_frame,
            columns=("ID", "Nom", "Email", "Biométrie", "Date"),
            show="headings",
            yscrollcommand=scrollbar.set
        )
        
        self.user_tree.heading("ID", text="ID Utilisateur")
        self.user_tree.heading("Nom", text="Nom")
        self.user_tree.heading("Email", text="Email")
        self.user_tree.heading("Biométrie", text="Types Biométriques")
        self.user_tree.heading("Date", text="Date d'inscription")
        
        self.user_tree.column("ID", width=150)
        self.user_tree.column("Nom", width=150)
        self.user_tree.column("Email", width=180)
        self.user_tree.column("Biométrie", width=150)
        self.user_tree.column("Date", width=150)
        
        self.user_tree.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.user_tree.yview)
        
        # Rafraîchir la liste
        self.refresh_management_list()
    
    def create_stats_tab(self):
        """Créer l'onglet des statistiques"""
        stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(stats_frame, text="📊 Statistiques")
        
        # Titre
        title = tk.Label(
            stats_frame,
            text="Statistiques du système",
            font=("Arial", 16, "bold")
        )
        title.pack(pady=20)
        
        # Bouton rafraîchir
        ttk.Button(
            stats_frame,
            text="🔄 Rafraîchir les statistiques",
            command=self.refresh_stats
        ).pack(pady=10)
        
        # Zone de statistiques
        self.stats_text = scrolledtext.ScrolledText(
            stats_frame,
            height=20,
            width=80,
            font=("Courier", 11)
        )
        self.stats_text.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        
        # Charger les statistiques
        self.refresh_stats()
    
    def register_user(self):
        """Enregistrer un nouvel utilisateur"""
        name = self.reg_name.get().strip()
        email = self.reg_email.get().strip() or None
        phone = self.reg_phone.get().strip() or None
        
        if not name:
            messagebox.showerror("Erreur", "Le nom est obligatoire")
            return
        
        bio_types = []
        if self.face_var.get():
            bio_types.append("face")
        if self.fingerprint_var.get():
            bio_types.append("fingerprint")
        
        if not bio_types:
            messagebox.showerror("Erreur", "Sélectionnez au moins un type biométrique")
            return
        
        self.update_status("Enregistrement en cours...")
        self.reg_result.delete(1.0, tk.END)
        self.reg_result.insert(tk.END, "🔄 Enregistrement en cours...\n\n")
        self.root.update()
        
        try:
            result = self.auth_system.register_user(
                name=name,
                email=email,
                phone=phone,
                biometric_types=bio_types
            )
            
            if result:
                msg = f"✅ UTILISATEUR ENREGISTRÉ AVEC SUCCÈS\n\n"
                msg += f"ID: {result['user_id']}\n"
                msg += f"Nom: {result['name']}\n"
                if result.get('email'):
                    msg += f"Email: {result['email']}\n"
                if result.get('phone'):
                    msg += f"Téléphone: {result['phone']}\n"
                msg += f"Types biométriques: {', '.join(result['biometric_types'])}\n"
                msg += f"Date: {result['registered_at']}\n"
                
                self.reg_result.insert(tk.END, msg)
                messagebox.showinfo("Succès", "Utilisateur enregistré avec succès!")
                
                # Réinitialiser le formulaire
                self.reg_name.delete(0, tk.END)
                self.reg_email.delete(0, tk.END)
                self.reg_phone.delete(0, tk.END)
                
                self.update_status("Enregistrement réussi")
            else:
                self.reg_result.insert(tk.END, "❌ Échec de l'enregistrement\n")
                messagebox.showerror("Erreur", "Échec de l'enregistrement")
                self.update_status("Erreur d'enregistrement")
        
        except Exception as e:
            self.reg_result.insert(tk.END, f"❌ Erreur: {str(e)}\n")
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
            self.update_status("Erreur")
    
    def authenticate_user(self):
        """Authentifier un utilisateur"""
        user_selection = self.auth_user_combo.get()
        
        if not user_selection:
            messagebox.showerror("Erreur", "Sélectionnez un utilisateur")
            return
        
        user_id = user_selection.split(" - ")[0]
        auth_type = self.auth_type_var.get()
        
        self.update_status("Authentification en cours...")
        self.auth_result.delete(1.0, tk.END)
        self.auth_result.insert(tk.END, "🔄 Authentification en cours...\n\n")
        self.root.update()
        
        try:
            result = self.auth_system.authenticate_user(user_id, auth_type)
            
            msg = f"{'='*50}\n"
            msg += f"RÉSULTAT DE L'AUTHENTIFICATION\n"
            msg += f"{'='*50}\n\n"
            
            if result["success"]:
                msg += "✅ AUTHENTIFICATION RÉUSSIE\n\n"
                msg += f"Utilisateur: {user_id}\n"
                msg += f"Type: {auth_type}\n"
                msg += f"Confiance: {result.get('confidence', 0):.2f}%\n"
                msg += f"Date/Heure: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                
                messagebox.showinfo("Succès", "Authentification réussie!")
                self.update_status("Authentification réussie")
            else:
                msg += "❌ AUTHENTIFICATION ÉCHOUÉE\n\n"
                msg += f"Raison: {result.get('message', 'Inconnue')}\n"
                msg += f"Confiance: {result.get('confidence', 0):.2f}%\n"
                
                if result.get("locked_until"):
                    msg += f"\n🔒 Compte verrouillé jusqu'à: {result['locked_until']}\n"
                
                messagebox.showerror("Échec", f"Authentification échouée\n{result.get('message', '')}")
                self.update_status("Authentification échouée")
            
            msg += f"\n{'='*50}\n"
            self.auth_result.insert(tk.END, msg)
        
        except Exception as e:
            self.auth_result.insert(tk.END, f"❌ Erreur: {str(e)}\n")
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
            self.update_status("Erreur")
    
    def refresh_user_list(self):
        """Rafraîchir la liste des utilisateurs pour authentification"""
        try:
            users = self.auth_system.list_users()
            
            user_list = []
            for user in users:
                bio_types = ", ".join(user.get("biometric_types", []))
                user_list.append(f"{user['user_id']} - {user['name']} ({bio_types})")
            
            self.auth_user_combo['values'] = user_list
            
            if user_list:
                self.auth_user_combo.current(0)
            
            self.update_status(f"{len(users)} utilisateur(s) trouvé(s)")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger les utilisateurs: {str(e)}")
    
    def refresh_management_list(self):
        """Rafraîchir la liste de gestion des utilisateurs"""
        try:
            # Vider le tableau
            for item in self.user_tree.get_children():
                self.user_tree.delete(item)
            
            # Charger les utilisateurs
            users = self.auth_system.list_users()
            
            for user in users:
                bio_types = ", ".join(user.get("biometric_types", []))
                created_date = user.get("created_at", "")[:10]  # Format YYYY-MM-DD
                
                self.user_tree.insert(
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
            
            self.update_status(f"{len(users)} utilisateur(s) chargé(s)")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger les utilisateurs: {str(e)}")
    
    def view_history(self):
        """Voir l'historique d'authentification d'un utilisateur"""
        selection = self.user_tree.selection()
        
        if not selection:
            messagebox.showwarning("Attention", "Sélectionnez un utilisateur")
            return
        
        item = self.user_tree.item(selection[0])
        user_id = item["values"][0]
        user_name = item["values"][1]
        
        try:
            history = self.auth_system.get_authentication_history(user_id, limit=20)
            
            # Créer une fenêtre pour l'historique
            history_window = tk.Toplevel(self.root)
            history_window.title(f"Historique - {user_name}")
            history_window.geometry("700x400")
            
            # Titre
            title = tk.Label(
                history_window,
                text=f"Historique d'authentification - {user_name}",
                font=("Arial", 14, "bold")
            )
            title.pack(pady=10)
            
            # Tableau
            tree_frame = ttk.Frame(history_window)
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            scrollbar = ttk.Scrollbar(tree_frame)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            history_tree = ttk.Treeview(
                tree_frame,
                columns=("Date", "Type", "Statut", "Confiance"),
                show="headings",
                yscrollcommand=scrollbar.set
            )
            
            history_tree.heading("Date", text="Date/Heure")
            history_tree.heading("Type", text="Type")
            history_tree.heading("Statut", text="Statut")
            history_tree.heading("Confiance", text="Confiance")
            
            history_tree.column("Date", width=180)
            history_tree.column("Type", width=150)
            history_tree.column("Statut", width=120)
            history_tree.column("Confiance", width=120)
            
            history_tree.pack(fill=tk.BOTH, expand=True)
            scrollbar.config(command=history_tree.yview)
            
            # Remplir l'historique
            for log in history:
                timestamp = log.get("timestamp", "")[:19]  # YYYY-MM-DD HH:MM:SS
                bio_type = log.get("biometric_type", "N/A")
                status = log.get("status", "N/A")
                confidence = log.get("confidence_score", 0)
                
                # Couleur selon le statut
                if status == "SUCCESS":
                    tag = "success"
                else:
                    tag = "failed"
                
                history_tree.insert(
                    "",
                    tk.END,
                    values=(timestamp, bio_type, status, f"{confidence:.2f}%"),
                    tags=(tag,)
                )
            
            # Tags de couleur
            history_tree.tag_configure("success", background="#c8e6c9")
            history_tree.tag_configure("failed", background="#ffcdd2")
            
            if not history:
                no_data = tk.Label(
                    history_window,
                    text="Aucun historique disponible",
                    font=("Arial", 11)
                )
                no_data.pack(pady=20)
        
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de charger l'historique: {str(e)}")
    
    def update_biometric(self):
        """Mettre à jour les données biométriques"""
        selection = self.user_tree.selection()
        
        if not selection:
            messagebox.showwarning("Attention", "Sélectionnez un utilisateur")
            return
        
        item = self.user_tree.item(selection[0])
        user_id = item["values"][0]
        user_name = item["values"][1]
        
        # Fenêtre de choix
        update_window = tk.Toplevel(self.root)
        update_window.title("Mise à jour biométrique")
        update_window.geometry("400x250")
        
        tk.Label(
            update_window,
            text=f"Mettre à jour les données de {user_name}",
            font=("Arial", 12, "bold")
        ).pack(pady=20)
        
        tk.Label(
            update_window,
            text="Sélectionnez le type à mettre à jour:",
            font=("Arial", 10)
        ).pack(pady=10)
        
        bio_type_var = tk.StringVar(value="face")
        
        ttk.Radiobutton(
            update_window,
            text="Reconnaissance faciale",
            variable=bio_type_var,
            value="face"
        ).pack(pady=5)
        
        ttk.Radiobutton(
            update_window,
            text="Empreinte digitale",
            variable=bio_type_var,
            value="fingerprint"
        ).pack(pady=5)
        
        def do_update():
            bio_type = bio_type_var.get()
            update_window.destroy()
            
            self.update_status("Mise à jour en cours...")
            
            try:
                success = self.auth_system.update_biometric_data(user_id, bio_type)
                
                if success:
                    messagebox.showinfo("Succès", "Données biométriques mises à jour!")
                    self.refresh_management_list()
                    self.update_status("Mise à jour réussie")
                else:
                    messagebox.showerror("Erreur", "Échec de la mise à jour")
                    self.update_status("Erreur de mise à jour")
            except Exception as e:
                messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
                self.update_status("Erreur")
        
        tk.Button(
            update_window,
            text="Mettre à jour",
            command=do_update,
            bg="#2196F3",
            fg="white",
            padx=20,
            pady=10
        ).pack(pady=20)
    
    def delete_user(self):
        """Désactiver un utilisateur"""
        selection = self.user_tree.selection()
        
        if not selection:
            messagebox.showwarning("Attention", "Sélectionnez un utilisateur")
            return
        
        item = self.user_tree.item(selection[0])
        user_id = item["values"][0]
        user_name = item["values"][1]
        
        # Confirmation
        confirm = messagebox.askyesno(
            "Confirmation",
            f"Voulez-vous vraiment désactiver l'utilisateur {user_name} ({user_id})?\n\n"
            "Cette action peut être irréversible."
        )
        
        if not confirm:
            return
        
        try:
            success = self.auth_system.delete_user(user_id)
            
            if success:
                messagebox.showinfo("Succès", "Utilisateur désactivé")
                self.refresh_management_list()
                self.refresh_user_list()
                self.update_status("Utilisateur désactivé")
            else:
                messagebox.showerror("Erreur", "Échec de la désactivation")
        except Exception as e:
            messagebox.showerror("Erreur", f"Une erreur est survenue: {str(e)}")
    
    def refresh_stats(self):
        """Rafraîchir les statistiques"""
        try:
            self.stats_text.delete(1.0, tk.END)
            
            report = self.auth_system.generate_report()
            
            # En-tête
            stats = f"{'='*60}\n"
            stats += f"   RAPPORT DU SYSTÈME D'AUTHENTIFICATION BIOMÉTRIQUE\n"
            stats += f"{'='*60}\n\n"
            
            stats += f"Généré le: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            stats += f"Version: {report.get('system_version', '1.0.0')}\n\n"
            
            # Statistiques utilisateurs
            user_stats = report.get("user_statistics", {})
            stats += f"{'='*60}\n"
            stats += f"UTILISATEURS\n"
            stats += f"{'='*60}\n"
            stats += f"Total d'utilisateurs: {user_stats.get('total_users', 0)}\n"
            stats += f"Utilisateurs actifs: {user_stats.get('active_users', 0)}\n\n"
            
            # Types biométriques
            bio_stats = report.get("biometric_types", {})
            stats += f"{'='*60}\n"
            stats += f"TYPES BIOMÉTRIQUES ENREGISTRÉS\n"
            stats += f"{'='*60}\n"
            
            if bio_stats:
                for bio_type, count in bio_stats.items():
                    stats += f"{bio_type.capitalize()}: {count}\n"
            else:
                stats += "Aucune donnée biométrique\n"
            
            stats += "\n"
            
            # Statistiques d'authentification
            auth_stats = report.get("authentication_statistics", {})
            stats += f"{'='*60}\n"
            stats += f"AUTHENTIFICATIONS\n"
            stats += f"{'='*60}\n"
            
            if auth_stats:
                total_auth = sum(auth_stats.values())
                stats += f"Total de tentatives: {total_auth}\n\n"
                
                for status, count in auth_stats.items():
                    percentage = (count / total_auth * 100) if total_auth > 0 else 0
                    stats += f"{status}: {count} ({percentage:.1f}%)\n"
                
                # Taux de réussite
                success_count = auth_stats.get("SUCCESS", 0)
                success_rate = (success_count / total_auth * 100) if total_auth > 0 else 0
                stats += f"\n✅ Taux de réussite: {success_rate:.1f}%\n"
            else:
                stats += "Aucune tentative d'authentification\n"
            
            stats += f"\n{'='*60}\n"
            
            self.stats_text.insert(tk.END, stats)
            self.update_status("Statistiques rafraîchies")
        
        except Exception as e:
            self.stats_text.insert(tk.END, f"❌ Erreur lors du chargement des statistiques:\n{str(e)}")
            messagebox.showerror("Erreur", f"Impossible de charger les statistiques: {str(e)}")
    
    def update_status(self, message):
        """Mettre à jour la barre de statut"""
        self.status_bar.config(text=f"{datetime.now().strftime('%H:%M:%S')} - {message}")
        self.root.update()

def main():
    """Lancer l'application"""
    root = tk.Tk()
    app = BiometricAuthUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()