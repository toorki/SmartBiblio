import sqlite3

DATABASE_NAME = 'bibliotheque.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row  # Permet d'accéder aux colonnes par leur nom
    return conn

def create_table():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS livres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titre TEXT NOT NULL,
            auteur TEXT NOT NULL,
            categorie TEXT,
            annee_publication INTEGER,
            quantite_disponible INTEGER NOT NULL DEFAULT 0,
            statut TEXT NOT NULL DEFAULT 'disponible'
        )
    ''')
    conn.commit()
    conn.close()

def ajouter_livre(titre, auteur, categorie, annee_publication, quantite_disponible):
    conn = get_db_connection()
    cursor = conn.cursor()
    statut = 'disponible' if quantite_disponible > 0 else 'emprunté'
    cursor.execute(
        "INSERT INTO livres (titre, auteur, categorie, annee_publication, quantite_disponible, statut) VALUES (?, ?, ?, ?, ?, ?)",
        (titre, auteur, categorie, annee_publication, quantite_disponible, statut)
    )
    conn.commit()
    livre_id = cursor.lastrowid
    conn.close()
    return livre_id

def lister_livres():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM livres")
    livres = cursor.fetchall()
    conn.close()
    return [dict(livre) for livre in livres]


def get_livre_par_id(livre_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM livres WHERE id = ?", (livre_id,))
    livre = cursor.fetchone()
    conn.close()
    return dict(livre) if livre else None

def modifier_livre(livre_id, titre, auteur, categorie, annee_publication, quantite_disponible):
    conn = get_db_connection()
    cursor = conn.cursor()
    statut = 'disponible' if quantite_disponible > 0 else 'emprunté'
    cursor.execute(
        "UPDATE livres SET titre = ?, auteur = ?, categorie = ?, annee_publication = ?, quantite_disponible = ?, statut = ? WHERE id = ?",
        (titre, auteur, categorie, annee_publication, quantite_disponible, statut, livre_id)
    )
    conn.commit()
    conn.close()

def supprimer_livre(livre_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM livres WHERE id = ?", (livre_id,))
    conn.commit()
    conn.close()

def rechercher_livres(critere, valeur):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = f"SELECT * FROM livres WHERE {critere} LIKE ?"
    cursor.execute(query, (f'%{valeur}%',))
    livres = cursor.fetchall()
    conn.close()
    return [dict(livre) for livre in livres]


def livre_existe(titre, auteur, categorie, exclude_id=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT id FROM livres WHERE titre = ? AND auteur = ? AND categorie = ?"
    params = (titre, auteur, categorie)
    if exclude_id:
        query += " AND id != ?"
        params += (exclude_id,)
    cursor.execute(query, params)
    result = cursor.fetchone()
    conn.close()
    return result is not None