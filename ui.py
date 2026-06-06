import customtkinter
import re
from tkinter import messagebox, ttk
import crud_operations
import chatbot

class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gestion de Bibliothèque avec Chatbot IA")
        self.geometry("1000x700")
        customtkinter.set_appearance_mode("Dark")  # Modes: "System" (default), "Dark", "Light"
        customtkinter.set_default_color_theme("blue")  # Themes: "blue" (default), "green", "dark-blue"

        # Configure grid layout for the main window to make it expandable
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Create tabview, spanning the entire window
        self.tabview = customtkinter.CTkTabview(self)
        self.tabview.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.tabview.add("CRUD Livres")
        self.tabview.add("Chatbot IA")

        # Configure grid for CRUD Livres tab
        self.tabview.tab("CRUD Livres").grid_columnconfigure(0, weight=1)
        self.tabview.tab("CRUD Livres").grid_rowconfigure(0, weight=1) # Make the frame_crud expand

        # Configure grid for Chatbot IA tab
        self.tabview.tab("Chatbot IA").grid_columnconfigure(0, weight=1)
        self.tabview.tab("Chatbot IA").grid_rowconfigure(0, weight=1) # Make the frame_chatbot expand

        # ==================================================================
        # CRUD Livres Tab Content
        # ==================================================================
        self.frame_crud = customtkinter.CTkFrame(self.tabview.tab("CRUD Livres"))
        self.frame_crud.grid(row=0, column=0, padx=10, pady=10, sticky="nsew") # Use grid to fill the tab
        self.frame_crud.grid_columnconfigure(0, weight=1)
        self.frame_crud.grid_rowconfigure(3, weight=1) # Make the list of books expand vertically

        # Formulaire
        self.form_frame = customtkinter.CTkFrame(self.frame_crud)
        self.form_frame.grid(row=0, column=0, pady=10, padx=10, sticky="ew")

        customtkinter.CTkLabel(self.form_frame, text="Titre:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_titre = customtkinter.CTkEntry(self.form_frame)
        self.entry_titre.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        customtkinter.CTkLabel(self.form_frame, text="Auteur:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.entry_auteur = customtkinter.CTkEntry(self.form_frame)
        self.entry_auteur.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        customtkinter.CTkLabel(self.form_frame, text="Catégorie:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.entry_categorie = customtkinter.CTkEntry(self.form_frame)
        self.entry_categorie.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        customtkinter.CTkLabel(self.form_frame, text="Année Publication:").grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.entry_annee = customtkinter.CTkEntry(self.form_frame)
        self.entry_annee.grid(row=3, column=1, padx=5, pady=5, sticky="ew")

        customtkinter.CTkLabel(self.form_frame, text="Quantité:").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.entry_quantite = customtkinter.CTkEntry(self.form_frame)
        self.entry_quantite.grid(row=4, column=1, padx=5, pady=5, sticky="ew")

        self.form_frame.grid_columnconfigure(1, weight=1)

        # Boutons CRUD
        self.button_frame = customtkinter.CTkFrame(self.frame_crud)
        self.button_frame.grid(row=1, column=0, pady=5, padx=10, sticky="ew")

        self.btn_ajouter = customtkinter.CTkButton(self.button_frame, text="Ajouter", command=self.ajouter_livre, fg_color="green", hover_color="darkgreen")
        self.btn_ajouter.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.btn_modifier = customtkinter.CTkButton(self.button_frame, text="Modifier", command=self.modifier_livre, fg_color="blue", hover_color="darkblue")
        self.btn_modifier.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.btn_supprimer = customtkinter.CTkButton(self.button_frame, text="Supprimer", command=self.supprimer_livre, fg_color="red", hover_color="darkred")
        self.btn_supprimer.grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        self.btn_annuler = customtkinter.CTkButton(self.button_frame, text="Annuler", command=self.clear_form, fg_color="gray", hover_color="darkgray")
        self.btn_annuler.grid(row=0, column=3, padx=5, pady=5, sticky="ew")

        self.button_frame.grid_columnconfigure((0,1,2,3), weight=1)

        # Zone de recherche
        self.search_frame = customtkinter.CTkFrame(self.frame_crud)
        self.search_frame.grid(row=2, column=0, pady=10, padx=10, sticky="ew")

        self.search_criteria = customtkinter.CTkComboBox(self.search_frame, values=["id", "titre", "auteur", "categorie", "annee_publication", "statut"])
        self.search_criteria.set("titre")
        self.search_criteria.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.search_value = customtkinter.CTkEntry(self.search_frame, placeholder_text="Valeur de recherche")
        self.search_value.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.btn_rechercher = customtkinter.CTkButton(self.search_frame, text="Rechercher", command=self.rechercher_livres)
        self.btn_rechercher.grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        self.search_frame.grid_columnconfigure(1, weight=1)

        # Liste des livres (Treeview)
        self.livres_list_frame = customtkinter.CTkFrame(self.frame_crud)
        self.livres_list_frame.grid(row=3, column=0, pady=10, padx=10, sticky="nsew")

        # Style pour le Treeview
        style = ttk.Style()
        style.theme_use("default")
        
        # Utilisation de couleurs fixes pour le thème sombre
        bg_color = "#2b2b2b"  # Couleur de fond sombre de CustomTkinter
        fg_color = "#ffffff"  # Couleur de texte clair
        selected_bg_color = "#1f6aa5" # Couleur de sélection (bleu CustomTkinter)
        header_bg_color = "#3b3b3b" # Couleur de fond des en-têtes

        style.configure("Treeview",
                        background=bg_color,
                        foreground=fg_color,
                        fieldbackground=bg_color,
                        bordercolor=bg_color,
                        lightcolor=bg_color,
                        darkcolor=bg_color,
                        rowheight=25)
        style.map("Treeview",
                  background=[("selected", selected_bg_color)],
                  foreground=[("selected", fg_color)])

        style.configure("Treeview.Heading",
                        background=header_bg_color,
                        foreground=fg_color,
                        font=("Arial", 10, "bold"))

        self.livres_table = ttk.Treeview(self.livres_list_frame, columns=("ID", "Titre", "Auteur", "Catégorie", "Année", "Quantité", "Statut"), show="headings")
        self.livres_table.pack(fill="both", expand=True)

        # Définir les en-têtes de colonnes
        self.livres_table.heading("ID", text="ID")
        self.livres_table.heading("Titre", text="Titre")
        self.livres_table.heading("Auteur", text="Auteur")
        self.livres_table.heading("Catégorie", text="Catégorie")
        self.livres_table.heading("Année", text="Année")
        self.livres_table.heading("Quantité", text="Quantité")
        self.livres_table.heading("Statut", text="Statut")

        # Définir la largeur des colonnes
        self.livres_table.column("ID", width=30, anchor="center")
        self.livres_table.column("Titre", width=150, anchor="w")
        self.livres_table.column("Auteur", width=100, anchor="w")
        self.livres_table.column("Catégorie", width=80, anchor="w")
        self.livres_table.column("Année", width=60, anchor="center")
        self.livres_table.column("Quantité", width=60, anchor="center")
        self.livres_table.column("Statut", width=80, anchor="center")

        # Ajouter des barres de défilement
        vsb = ttk.Scrollbar(self.livres_list_frame, orient="vertical", command=self.livres_table.yview)
        vsb.pack(side="right", fill="y")
        self.livres_table.configure(yscrollcommand=vsb.set)

        hsb = ttk.Scrollbar(self.livres_list_frame, orient="horizontal", command=self.livres_table.xview)
        hsb.pack(side="bottom", fill="x")
        self.livres_table.configure(xscrollcommand=hsb.set)

        self.livres_table.bind("<<TreeviewSelect>>", self.on_livre_select)

        self.selected_livre_id = None
        self.refresh_livres_list()

        # ==================================================================
        # Chatbot IA Tab Content
        # ==================================================================
        self.frame_chatbot = customtkinter.CTkFrame(self.tabview.tab("Chatbot IA"))
        self.frame_chatbot.grid(row=0, column=0, padx=10, pady=10, sticky="nsew") # Use grid to fill the tab
        self.frame_chatbot.grid_columnconfigure(0, weight=1)
        self.frame_chatbot.grid_rowconfigure(0, weight=1) # History takes most space
        self.frame_chatbot.grid_rowconfigure(1, weight=0) # Input frame does not expand vertically

        self.chatbot_history = customtkinter.CTkTextbox(self.frame_chatbot, wrap="word", state="disabled")
        self.chatbot_history.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        self.chatbot_input_frame = customtkinter.CTkFrame(self.frame_chatbot)
        self.chatbot_input_frame.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        self.chatbot_input_frame.grid_columnconfigure(0, weight=1)

        self.entry_question = customtkinter.CTkEntry(self.chatbot_input_frame, placeholder_text="Posez votre question ici...")
        self.entry_question.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        self.entry_question.bind("<Return>", self.send_question_event)

        self.btn_send_question = customtkinter.CTkButton(self.chatbot_input_frame, text="Envoyer", command=self.send_question)
        self.btn_send_question.grid(row=0, column=1, padx=5, pady=5)

    def refresh_livres_list(self):
        for item in self.livres_table.get_children():
            self.livres_table.delete(item)

        success, livres = crud_operations.lister_livres_crud()
        if success:
            if livres:
                for livre in livres:
                    self.livres_table.insert("", "end", iid=livre["id"], values=(livre["id"], livre["titre"], livre["auteur"], livre["categorie"], livre["annee_publication"], livre["quantite_disponible"], livre["statut"]))
            else:
                self.livres_table.insert("", "end", values=("", "Aucun livre dans la bibliothèque.", "", "", "", "", ""))
        else:
            self.livres_table.insert("", "end", values=("", f"Erreur lors du chargement des livres: {livres}", "", "", "", "", ""))

    def clear_form(self):
        self.entry_titre.delete(0, "end")
        self.entry_auteur.delete(0, "end")
        self.entry_categorie.delete(0, "end")
        self.entry_annee.delete(0, "end")
        self.entry_quantite.delete(0, "end")
        self.selected_livre_id = None

    def ajouter_livre(self):
        titre = self.entry_titre.get()
        auteur = self.entry_auteur.get()
        categorie = self.entry_categorie.get()
        annee = self.entry_annee.get()
        quantite = self.entry_quantite.get()

        success, message = crud_operations.ajouter_livre_crud(titre, auteur, categorie, annee, quantite)
        if success:
            messagebox.showinfo("Succès", message)
            self.clear_form()
            self.refresh_livres_list()
        else:
            messagebox.showerror("Erreur", message)

    def modifier_livre(self):
        if not self.selected_livre_id:
            messagebox.showwarning("Attention", "Veuillez sélectionner un livre à modifier.")
            return

        titre = self.entry_titre.get()
        auteur = self.entry_auteur.get()
        categorie = self.entry_categorie.get()
        annee = self.entry_annee.get()
        quantite = self.entry_quantite.get()

        success, message = crud_operations.modifier_livre_crud(self.selected_livre_id, titre, auteur, categorie, annee, quantite)
        if success:
            messagebox.showinfo("Succès", message)
            self.clear_form()
            self.refresh_livres_list()
        else:
            messagebox.showerror("Erreur", message)

    def supprimer_livre(self):
        if not self.selected_livre_id:
            messagebox.showwarning("Attention", "Veuillez sélectionner un livre à supprimer.")
            return

        if messagebox.askyesno("Confirmation", f"Voulez-vous vraiment supprimer le livre avec l\"ID {self.selected_livre_id} ?"):
            success, message = crud_operations.supprimer_livre_crud(self.selected_livre_id)
            if success:
                messagebox.showinfo("Succès", message)
                self.clear_form()
                self.refresh_livres_list()
            else:
                messagebox.showerror("Erreur", message)

    def rechercher_livres(self):
        critere = self.search_criteria.get()
        valeur = self.search_value.get()

        for item in self.livres_table.get_children():
            self.livres_table.delete(item)

        if not valeur:
            self.refresh_livres_list()
            return

        success, livres = crud_operations.rechercher_livres_crud(critere, valeur)
        if success:
            if livres:
                for livre in livres:
                    self.livres_table.insert("", "end", iid=livre["id"], values=(livre["id"], livre["titre"], livre["auteur"], livre["categorie"], livre["annee_publication"], livre["quantite_disponible"], livre["statut"]))
            else:
                self.livres_table.insert("", "end", values=("", f"Aucun livre trouvé pour le critère \'{critere}\' avec la valeur \'{valeur}\'.", "", "", "", "", ""))
        else:
            self.livres_table.insert("", "end", values=("", f"Erreur lors de la recherche: {livres}", "", "", "", "", ""))

    def on_livre_select(self, event):
        selected_item = self.livres_table.focus()
        if selected_item:
            livre_id = selected_item
            success, livre = crud_operations.get_livre_par_id_crud(livre_id)
            if success:
                self.selected_livre_id = livre_id
                self.entry_titre.delete(0, "end")
                self.entry_titre.insert(0, livre["titre"])
                self.entry_auteur.delete(0, "end")
                self.entry_auteur.insert(0, livre["auteur"])
                self.entry_categorie.delete(0, "end")
                self.entry_categorie.insert(0, livre["categorie"])
                self.entry_annee.delete(0, "end")
                self.entry_annee.insert(0, str(livre["annee_publication"]))
                self.entry_quantite.delete(0, "end")
                self.entry_quantite.insert(0, str(livre["quantite_disponible"]))
            else:
                messagebox.showerror("Erreur", "Impossible de charger les détails du livre.")

    def send_question_event(self, event):
        self.send_question()

    def send_question(self):
        question = self.entry_question.get()
        if not question:
            return

        self.chatbot_history.configure(state="normal")
        self.chatbot_history.insert("end", f"Vous: {question}\n", "user_tag")
        self.entry_question.delete(0, "end")

        # Obtenir la réponse du chatbot
        reponse_chatbot = chatbot.repondre_question(question)

        self.chatbot_history.insert("end", f"Chatbot: {reponse_chatbot}\n\n", "chatbot_tag")
        self.chatbot_history.configure(state="disabled")
        self.chatbot_history.see("end") # Scroll to the end


if __name__ == "__main__":
    app = App()
    app.mainloop()