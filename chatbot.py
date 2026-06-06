import requests
import json
import re
from database import get_db_connection

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3" # Changement du modèle vers Llama 3

def _query_ollama(prompt):
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False
        })
        response.raise_for_status() # Lève une exception pour les codes d'état HTTP d'erreur
        data = response.json()
        # Ollama peut parfois ajouter du texte avant/après le JSON, on essaie de l'extraire
        if "response" in data:
            return data["response"]
        elif "content" in data:
            return data["content"]
        else:
            return str(data) # Retourne la réponse brute si le format est inattendu
    except requests.exceptions.ConnectionError:
        return "Je n'arrive pas à me connecter au service Ollama. Assurez-vous qu'il est bien lancé sur http://localhost:11434 et que le modèle llama3 est disponible."
    except requests.exceptions.RequestException as e:
        return f"Une erreur est survenue lors de la communication avec Ollama : {e}"
    except KeyError:
        return "La réponse d'Ollama n'est pas au format attendu."

def _extract_intent_and_entities_with_llama3(question):
    # Prompt pour Llama 3 afin d'extraire l'intention et les entités en langage naturel structuré
    prompt = f"""En tant qu'assistant de bibliothèque, analyse la question suivante et identifie l'intention principale de l'utilisateur ainsi que les entités pertinentes. Réponds en utilisant le format suivant: 'Intention: <intention>, Entités: <clé1>: <valeur1>, <clé2>: <valeur2>'. Si aucune entité n'est trouvée, laisse la section 'Entités' vide. Si l'intention est inconnue, utilise 'inconnu'. Ne génère aucun texte supplémentaire, aucune explication, aucun commentaire.

Intentions possibles:
- rechercher_id (pour trouver un livre par son ID)
- rechercher_auteur (pour trouver des livres par auteur)
- rechercher_titre (pour trouver des livres par titre)
- rechercher_quantite (pour trouver la quantité disponible d'un livre par titre)
- rechercher_annee (pour trouver des livres publiés une certaine année)
- recommandation (pour demander une recommandation de livre)
- inconnu (si la question ne correspond à aucune intention claire)

Exemples:
Question: 'Donne-moi les livres de Frank Herbert'
Réponse: Intention: rechercher_auteur, Entités: auteur: Frank Herbert

Question: 'Combien d'exemplaires du livre Dune sont disponibles ?'
Réponse: Intention: rechercher_quantite, Entités: titre: Dune

Question: 'Quel est le livre avec l'ID 5?'
Réponse: Intention: rechercher_id, Entités: id: 5

Question: 'Donne-moi un livre publié en 1950'
Réponse: Intention: rechercher_annee, Entités: annee: 1950

Question: 'Recommande-moi un bon livre'
Réponse: Intention: recommandation, Entités:

Question: 'Bonjour'
Réponse: Intention: inconnu, Entités:

Question: '{question}'
Réponse:"""
    
    ollama_response = _query_ollama(prompt)
    
    intention = "inconnu"
    entites = {}

    # Parsing de la réponse de Llama 3
    intent_match = re.search(r"Intention: (\w+)", ollama_response)
    if intent_match:
        intention = intent_match.group(1)
    
    entities_str_match = re.search(r"Entités: (.*)", ollama_response)
    if entities_str_match and entities_str_match.group(1).strip():
        entities_str = entities_str_match.group(1).strip()
        # Split par virgule, puis par deux-points pour chaque paire clé-valeur
        for pair in entities_str.split(', '):
            if ': ' in pair:
                key, value = pair.split(': ', 1)
                entites[key.strip().lower()] = value.strip()
    
    return {"intention": intention, "entites": entites}

def repondre_question(question):
    conn = get_db_connection()
    cursor = conn.cursor()
    reponse = ""

    # --- Tenter d'abord l'extraction via Regex pour les cas clairs et rapides ---
    # Recherche par ID
    match_id = re.search(r"id\s*=?\s*(\d+)", question.lower())
    if match_id:
        livre_id = match_id.group(1)
        cursor.execute("SELECT * FROM livres WHERE id = ?", (livre_id,))
        livre = cursor.fetchone()
        conn.close()
        if livre:
            return f"Le livre avec l'ID {livre_id} est '{livre['titre']}' de {livre['auteur']}. Il y a {livre['quantite_disponible']} exemplaires disponibles (statut : {livre['statut']})."
        else:
            return f"Aucun livre trouvé avec l'ID {livre_id} dans la bibliothèque."

    # --- Si Regex ne trouve rien de direct, utiliser Llama 3 pour une analyse plus profonde ---
    parsed_query = _extract_intent_and_entities_with_llama3(question)
    intention = parsed_query.get("intention")
    entites = parsed_query.get("entites", {})

    if intention == "rechercher_auteur":
        auteur = entites.get("auteur")
        if auteur:
            cursor.execute("SELECT * FROM livres WHERE lower(auteur) LIKE ?", (f'%{auteur.lower()}%',))
            livres = cursor.fetchall()
            if livres:
                details = ", ".join([f"'{l['titre']}' ({l['annee_publication']})" for l in livres])
                reponse = f"Les livres de {auteur} dans la bibliothèque sont : {details}."
            else:
                reponse = f"Aucun livre trouvé de l'auteur '{auteur}' dans la bibliothèque."
        else:
            reponse = "Veuillez spécifier le nom de l'auteur."

    elif intention == "rechercher_titre":
        titre = entites.get("titre")
        if titre:
            cursor.execute("SELECT * FROM livres WHERE lower(titre) LIKE ?", (f'%{titre.lower()}%',))
            livres = cursor.fetchall()
            if livres:
                details = ", ".join([f"'{l['titre']}' par {l['auteur']} ({l['quantite_disponible']} disponibles)" for l in livres])
                reponse = f"J'ai trouvé les livres suivants contenant '{titre}' dans la bibliothèque : {details}."
            else:
                reponse = f"Aucun livre trouvé avec le titre '{titre}' dans la bibliothèque."
        else:
            reponse = "Veuillez spécifier le titre du livre."

    elif intention == "rechercher_quantite":
        titre = entites.get("titre")
        if titre:
            cursor.execute("SELECT titre, quantite_disponible FROM livres WHERE lower(titre) LIKE ?", (f'%{titre.lower()}%',))
            livres = cursor.fetchall()
            if livres:
                details = ", ".join([f"'{l['titre']}' : {l['quantite_disponible']} exemplaires disponibles" for l in livres])
                reponse = f"Pour les livres contenant '{titre}' dans la bibliothèque : {details}."
            else:
                reponse = f"Aucun livre trouvé avec le titre '{titre}' dans la bibliothèque."
        else:
            reponse = "Veuillez spécifier le titre du livre pour vérifier la quantité."

    elif intention == "rechercher_annee":
        annee = entites.get("annee")
        if annee and annee.isdigit(): # S'assurer que l'année est numérique
            cursor.execute("SELECT * FROM livres WHERE annee_publication = ?", (annee,))
            livres = cursor.fetchall()
            if livres:
                details = ", ".join([f"'{l['titre']}' par {l['auteur']}" for l in livres])
                reponse = f"Les livres publiés en {annee} dans la bibliothèque sont : {details}."
            else:
                reponse = f"Aucun livre trouvé publié en {annee} dans la bibliothèque."
        else:
            reponse = "Veuillez spécifier une année de publication valide (ex: 1950)."

    elif intention == "recommandation":
        cursor.execute("SELECT titre, auteur, categorie FROM livres")
        all_livres = cursor.fetchall()
        
        if all_livres:
            livres_list_str = "\n".join([f"- {l['titre']} par {l['auteur']} ({l['categorie']})" for l in all_livres])
            prompt_ollama = f"Tu es un assistant de bibliothèque. L'utilisateur demande une recommandation. Voici la liste des livres disponibles dans la bibliothèque:\n{livres_list_str}\n\nRecommande un ou plusieurs livres de cette liste à l'utilisateur en français, en expliquant brièvement pourquoi. Sois concis et utile. Ne mentionne pas de livres qui ne sont pas dans cette liste.\nQuestion de l'utilisateur: {question}"
            reponse = _query_ollama(prompt_ollama)
        else:
            reponse = "Désolé, je n'ai aucun livre dans la bibliothèque à vous recommander pour le moment."

    else: # intention == "inconnu" ou autre cas non géré spécifiquement
        reponse = "Désolé, je n'ai pas compris votre question ou je n'ai pas trouvé d'informations pertinentes dans la bibliothèque. Pouvez-vous reformuler ?"

    conn.close()
    if not reponse:
        return "Désolé, je n'ai pas pu traiter votre demande. Pouvez-vous reformuler ?"
    return reponse