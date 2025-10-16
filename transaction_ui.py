import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import sqlite3


class TransactionUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Système d’authentification biométrique - Transactions")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f0f0f0")

        # Initialisation de la base de données
        self.conn = sqlite3.connect("biometric_auth.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                utilisateur TEXT,
                montant REAL,
                type TEXT,
                date TEXT
            )
        """)
        self.conn.commit()

        # Créer l’interface principale
        self.create_login_screen()

    # Écran de connexion utilisateur
    def create_login_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        header = tk.Frame(self.root, bg="#004080", height=80)
        header.pack(fill="x")

        title = tk.Label(
            header,
            text="🔐 Système d’authentification biométrique",
            font=("Arial", 22, "bold"),
            bg="#004080",
            fg="white"
        )
        title.pack(pady=20)

        body = tk.Frame(self.root, bg="#f0f0f0")
        body.pack(fill="both", expand=True, pady=50)

        login_label = tk.Label(body, text="Connexion", font=("Arial", 18, "bold"), bg="#f0f0f0")
        login_label.pack(pady=10)

        self.username_entry = tk.Entry(body, font=("Arial", 14), width=25)
        self.username_entry.pack(pady=10)
        self.username_entry.insert(0, "Nom d’utilisateur")

        self.password_entry = tk.Entry(body, font=("Arial", 14), width=25, show="*")
        self.password_entry.pack(pady=10)
        self.password_entry.insert(0, "Mot de passe")

        login_btn = tk.Button(
            body,
            text="Se connecter",
            font=("Arial", 14, "bold"),
            bg="#004080",
            fg="white",
            command=self.authenticate_user
        )
        login_btn.pack(pady=20)

    # Vérification utilisateur (simple simulation)
    def authenticate_user(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if username == "admin" and password == "1234":
            self.create_transaction_screen()
        else:
            messagebox.showerror("Erreur", "Identifiants incorrects")

    # Interface de transaction
    def create_transaction_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        header = tk.Frame(self.root, bg="#004080", height=80)
        header.pack(fill="x")

        title = tk.Label(
            header,
            text="💳 Gestion des transactions sécurisées",
            font=("Arial", 22, "bold"),
            bg="#004080",
            fg="white"
        )
        title.pack(pady=20)

        body = tk.Frame(self.root, bg="#f0f0f0")
        body.pack(fill="both", expand=True, pady=30)

        tk.Label(body, text="Utilisateur :", font=("Arial", 14), bg="#f0f0f0").grid(row=0, column=0, padx=10, pady=10)
        self.user_entry = tk.Entry(body, font=("Arial", 14))
        self.user_entry.grid(row=0, column=1, padx=10, pady=10)

        tk.Label(body, text="Montant :", font=("Arial", 14), bg="#f0f0f0").grid(row=1, column=0, padx=10, pady=10)
        self.amount_entry = tk.Entry(body, font=("Arial", 14))
        self.amount_entry.grid(row=1, column=1, padx=10, pady=10)

        tk.Label(body, text="Type :", font=("Arial", 14), bg="#f0f0f0").grid(row=2, column=0, padx=10, pady=10)
        self.type_var = tk.StringVar(value="Dépôt")
        tk.OptionMenu(body, self.type_var, "Dépôt", "Retrait", "Paiement").grid(row=2, column=1, padx=10, pady=10)

        tk.Button(
            body,
            text="Valider la transaction",
            font=("Arial", 14, "bold"),
            bg="#007acc",
            fg="white",
            command=self.save_transaction
        ).grid(row=3, column=0, columnspan=2, pady=20)

        self.transactions_list = tk.Listbox(body, width=70, height=10, font=("Arial", 12))
        self.transactions_list.grid(row=4, column=0, columnspan=2, padx=20, pady=20)

        tk.Button(
            body,
            text="🔄 Actualiser",
            font=("Arial", 12),
            bg="#008040",
            fg="white",
            command=self.load_transactions
        ).grid(row=5, column=0, pady=10)

        tk.Button(
            body,
            text="🚪 Déconnexion",
            font=("Arial", 12),
            bg="#800000",
            fg="white",
            command=self.create_login_screen
        ).grid(row=5, column=1, pady=10)

        self.load_transactions()

    # Sauvegarder une transaction
    def save_transaction(self):
        user = self.user_entry.get()
        montant = self.amount_entry.get()
        type_trans = self.type_var.get()

        if not user or not montant:
            messagebox.showwarning("Attention", "Veuillez remplir tous les champs.")
            return

        try:
            montant = float(montant)
            self.cursor.execute(
                "INSERT INTO transactions (utilisateur, montant, type, date) VALUES (?, ?, ?, datetime('now'))",
                (user, montant, type_trans)
            )
            self.conn.commit()
            messagebox.showinfo("Succès", "Transaction enregistrée avec succès ✅")
            self.load_transactions()
        except ValueError:
            messagebox.showerror("Erreur", "Le montant doit être un nombre valide.")

    # Charger les transactions
    def load_transactions(self):
        self.transactions_list.delete(0, tk.END)
        self.cursor.execute("SELECT utilisateur, montant, type, date FROM transactions ORDER BY date DESC")
        for row in self.cursor.fetchall():
            self.transactions_list.insert(tk.END, f"{row[3]} | {row[0]} | {row[2]} | {row[1]} CFA")


def main():
    """Lancer l'application"""
    root = tk.Tk()
    app = TransactionUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
