import database

def valider_livre(titre, auteur, quantite_disponible):
    if not titre or not auteur:
        return False, "Le titre et l'auteur sont obligatoires."
    try:
        quantite_disponible = int(quantite_disponible)
        if quantite_disponible < 0:
            return False, "La quantité disponible ne peut pas être négative."
    except ValueError:
        return False, "La quantité disponible doit être un nombre entier."
    return True, ""

def ajouter_livre_crud(titre, auteur, categorie, annee_publication, quantite_disponible):
    valide, message = valider_livre(titre, auteur, quantite_disponible)
    if not valide:
        return False, message

    if database.livre_existe(titre, auteur, categorie):
        return False, "Un livre avec ce titre, cet auteur et cette catégorie existe déjà."

    try:
        livre_id = database.ajouter_livre(titre, auteur, categorie, int(annee_publication), int(quantite_disponible))
        return True, f"Livre ajouté avec l'ID: {livre_id}"
    except Exception as e:
        return False, f"Erreur lors de l'ajout du livre: {e}"

def modifier_livre_crud(livre_id, titre, auteur, categorie, annee_publication, quantite_disponible):
    valide, message = valider_livre(titre, auteur, quantite_disponible)
    if not valide:
        return False, message

    if database.livre_existe(titre, auteur, categorie, exclude_id=livre_id):
        return False, "Un autre livre avec ce titre, cet auteur et cette catégorie existe déjà."

    try:
        database.modifier_livre(livre_id, titre, auteur, categorie, int(annee_publication), int(quantite_disponible))
        return True, "Livre modifié avec succès."
    except Exception as e:
        return False, f"Erreur lors de la modification du livre: {e}"

def supprimer_livre_crud(livre_id):
    try:
        database.supprimer_livre(livre_id)
        return True, "Livre supprimé avec succès."
    except Exception as e:
        return False, f"Erreur lors de la suppression du livre: {e}"

def lister_livres_crud():
    try:
        return True, database.lister_livres()
    except Exception as e:
        return False, f"Erreur lors de la récupération des livres: {e}"

def get_livre_par_id_crud(livre_id):
    try:
        livre = database.get_livre_par_id(livre_id)
        if livre:
            return True, livre
        else:
            return False, "Livre non trouvé."
    except Exception as e:
        return False, f"Erreur lors de la récupération du livre: {e}"

def rechercher_livres_crud(critere, valeur):
    try:
        livres = database.rechercher_livres(critere, valeur)
        return True, livres
    except Exception as e:
        return False, f"Erreur lors de la recherche des livres: {e}"