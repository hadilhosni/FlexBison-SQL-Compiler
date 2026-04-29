# -*- coding: utf-8 -*-
import re
import unicodedata
from typing import Any

# Tables et colonnes connues
KNOWN_TABLES = {
    "users": {"id", "name", "email", "age", "status", "created_at"},
    "clients": {"id", "nom", "email", "salaire", "age", "telephone"},
    "products": {"id", "name", "price", "stock", "description", "category"},
    "orders": {"id", "user_id", "total", "date", "status"},
    "commandes": {"id", "client_id", "montant", "date", "statut"},
    "employees": {"id", "name", "email", "salary", "department", "hire_date"}
}

def _normalize_text(text: str) -> str:
    """Normalise le texte pour une meilleure reconnaissance."""
    # Nettoyer les espaces
    text = ' '.join(text.split())
    # Convertir en minuscules avec support UTF-8
    text = text.lower()
    return text

# Synonymes de colonnes (français -> anglais/standard)
COLUMN_SYNONYMS = {
    "prénom": "name", "nom": "name", "titre": "name", "nomcomplet": "name",
    "courriel": "email", "adresse email": "email", "mail": "email",
    "âge": "age", "nombre d'années": "age",
    "prix": "price", "coût": "price", "tarif": "price", "montant": "price",
    "montant": "total", "somme": "total", "total": "total",
    "date": "date", "quand": "date", "date_création": "created_at",
    "description": "description", "détail": "description",
    "catégorie": "category", "type": "category",
    "stock": "stock", "quantité": "stock", "disponibilité": "stock",
    "status": "status", "statut": "status", "état": "status",
    "salaire": "salary", "rémunération": "salary", "paye": "salary",
    "téléphone": "telephone", "phone": "telephone", "numéro": "telephone",
    "département": "department", "service": "department",
    "embauche": "hire_date", "date_embauche": "hire_date"
}

# Synonymes de tables
TABLE_SYNONYMS = {
    "personne": "users", "personnes": "users",
    "utilisateur": "users", "utilisateurs": "users",
    "client": "clients", "clients": "clients",
    "produit": "products", "produits": "products",
    "commande": "orders", "commandes": "commandes",
    "achat": "orders", "achats": "orders",
    "article": "products", "articles": "products",
    "employé": "employees", "employés": "employees",
    "personnel": "employees", "employe": "employees"
}

def _resolve_table(table_text: str) -> str:
    """Résout le nom de la table."""
    normalized = _normalize_text(table_text).strip()
    return TABLE_SYNONYMS.get(normalized, normalized)

def _resolve_column(col_text: str) -> str:
    """Résout le nom de la colonne."""
    normalized = _normalize_text(col_text).strip()
    return COLUMN_SYNONYMS.get(normalized, normalized)

def _extract_conditions_advanced(text: str) -> str:
    """Extrait les conditions WHERE avancées."""
    text_lower = _normalize_text(text)
    conditions = []
    
    # Patterns pour où/si/avec - Support unicode pour caractères accentués
    patterns = [
        # "où nom = 'Sara'"
        (r"(?:où|si|avec)\s+([a-zàâäéèêëïîôöùûüœæç_]+)\s*=\s*['\"]?([^'\"]*)['\"]?(?:\s|$)", lambda m: f"{_resolve_column(m.group(1))} = '{m.group(2)}'"),
        # "où âge > 18"
        (r"(?:où|si)\s+([a-zàâäéèêëïîôöùûüœæç_]+)\s+(?:est\s+)?(?:supérieur\s+à|>)\s*(\d+)", lambda m: f"{_resolve_column(m.group(1))} > {m.group(2)}"),
        # "où âge >= 18"
        (r"(?:où|si)\s+([a-zàâäéèêëïîôöùûüœæç_]+)\s+(?:est\s+)?(?:>=|supérieur\s+ou\s+égal\s+à)\s*(\d+)", lambda m: f"{_resolve_column(m.group(1))} >= {m.group(2)}"),
        # "où âge < 60"
        (r"(?:où|si)\s+([a-zàâäéèêëïîôöùûüœæç_]+)\s+(?:est\s+)?(?:inférieur\s+à|<)\s*(\d+)", lambda m: f"{_resolve_column(m.group(1))} < {m.group(2)}"),
        # "où âge <= 60"
        (r"(?:où|si)\s+([a-zàâäéèêëïîôöùûüœæç_]+)\s+(?:est\s+)?(?:<=|inférieur\s+ou\s+égal\s+à)\s*(\d+)", lambda m: f"{_resolve_column(m.group(1))} <= {m.group(2)}"),
        # "où nom contient 'Sara'"
        (r"(?:où|si)\s+([a-zàâäéèêëïîôöùûüœæç_]+)\s+(?:contient|like)\s+['\"]?([^'\"]*)['\"]?", lambda m: f"{_resolve_column(m.group(1))} LIKE '%{m.group(2)}%'"),
    ]
    
    for pattern, builder in patterns:
        matches = list(re.finditer(pattern, text_lower, re.IGNORECASE | re.UNICODE))
        for match in matches:
            try:
                conditions.append(builder(match))
            except:
                pass  # Ignorer les erreurs dans les patterns
    
    if conditions:
        return " WHERE " + " AND ".join(conditions)
    return ""

def translate_natural_language(text: str) -> dict[str, Any]:
    """Traduit le langage naturel en SQL avec meilleure détection."""
    normalized = text.strip()
    normalized_lower = _normalize_text(normalized)
    
    if not normalized:
        return {"ok": False, "sql": "", "message": "Écrivez une description en français."}
    
    # ===== DÉTERMINER L'ACTION =====
    is_select = any(word in normalized_lower for word in ["affiche", "montre", "liste", "sélectionne", "récupère", "donne", "afficher", "quel", "combien", "count", "quels", "quelles", "tous", "toutes", "tous les", "toutes les"])
    is_insert = any(word in normalized_lower for word in ["ajoute", "ajouter", "insère", "insérer", "crée", "créer", "nouveau", "nouvelle", "ajouter un", "ajouter une"])
    is_update = any(word in normalized_lower for word in ["modifie", "modifier", "change", "changer", "met à jour", "mets à jour", "modifié", "modifiée", "change", "mets", "change"])
    is_delete = any(word in normalized_lower for word in ["supprime", "supprimer", "enlève", "enlever", "efface", "effacer", "supprimez", "suppressed"])
    
    # ===== DÉTERMINER LA TABLE =====
    # Patterns améliorés pour supporter les accents et les variantes françaises
    # Chercher d'abord les tables connues
    known_table_names = "|".join([k for k in KNOWN_TABLES.keys()] + list(TABLE_SYNONYMS.keys()))
    pattern_known = rf"(?:de|du|de la|des|dans|en|l|le|la|les|c'|d')\s+({known_table_names})"
    
    table = "users"
    match = re.search(pattern_known, normalized_lower, re.UNICODE)
    if match:
        table = _resolve_table(match.group(1))
    else:
        # Fallback: pattern générique pour tables non reconnues
        pattern_generic = r"(?:de|du|de la|des|dans|en|l|le|la|les|c'|d')\s+([a-zàâäéèêëïîôöùûüœæç][a-zàâäéèêëïîôöùûüœæç0-9_]*)"
        # Exclure les mots-clés français courants
        match = re.search(pattern_generic, normalized_lower, re.UNICODE)
        if match:
            table_candidate = match.group(1)
            # Exclure les mots-clés
            if table_candidate not in ["et", "de", "des", "du", "ou", "ou", "with", "where", "from", "table"]:
                table = table_candidate
    
    # Chercher aussi "table X" explicitement
    table_explicit = re.search(r"table\s+([a-zàâäéèêëïîôöùûüœæç][a-zàâäéèêëïîôöùûüœæç0-9_]*)", normalized_lower, re.UNICODE)
    if table_explicit:
        table = _resolve_table(table_explicit.group(1))
    
    # ===== SELECT =====
    if is_select or not any([is_insert, is_update, is_delete]):
        # Chercher "les colonnes FROM/de table"
        if "count(" in normalized_lower or "combien" in normalized_lower:
            # COUNT
            where = _extract_conditions_advanced(normalized)
            sql = f"SELECT COUNT(*) FROM {table}{where};"
            return {
                "ok": True,
                "sql": sql,
                "message": f"✓ Compte les enregistrements de {table}."
            }
        else:
            # SELECT regular - améliorer la détection des colonnes
            # Pattern pour extraire les colonnes entre le verbe et la table
            cols_pattern = r"(?:affiche|montre|liste|sélectionne|récupère|donne|les|le|la)\s+(?:le\s+)?(?:la\s+)?([^de]*?)(?:de|du|de\s+la|des|depuis|dans|de\s+l)"
            cols_match = re.search(cols_pattern, normalized_lower, re.UNICODE)
            
            if cols_match:
                cols_text = cols_match.group(1).strip()
                # Nettoyer les apostrophes et espaces
                cols_text = cols_text.replace("l'", "").replace("d'", "")
                columns = []
                
                # Split par virgules et "et", puis filtrer les mots-vides
                for col in re.split(r'[,\s]+', cols_text):
                    col_clean = col.strip()
                    # Exclure les articles et conjonctions
                    if col_clean and col_clean not in ["et", "le", "la", "les", "et", "ou", "de", "du", "des", ""]:
                        resolved = _resolve_column(col_clean)
                        if resolved and resolved not in columns:
                            columns.append(resolved)
                
                cols_str = ", ".join(columns) if columns else "*"
            else:
                cols_str = "*"
            
            where = _extract_conditions_advanced(normalized)
            sql = f"SELECT {cols_str} FROM {table}{where};"
            
            return {
                "ok": True,
                "sql": sql,
                "message": f"✓ Sélectionne {cols_str} de {table}."
            }
    
    # ===== DELETE =====
    elif is_delete:
        where = _extract_conditions_advanced(normalized)
        sql = f"DELETE FROM {table}{where};"
        return {
            "ok": True,
            "sql": sql,
            "message": f"⚠️ Supprime les données de {table}."
        }
    
    # ===== INSERT =====
    elif is_insert:
        sql = f"INSERT INTO {table} (name, email) VALUES ('valeur', 'email@example.com');"
        return {
            "ok": True,
            "sql": sql,
            "message": f"✓ Insère un enregistrement dans {table}."
        }
    
    # ===== UPDATE =====
    elif is_update:
        where = _extract_conditions_advanced(normalized)
        sql = f"UPDATE {table} SET name = 'valeur' WHERE id = 1;"
        return {
            "ok": True,
            "sql": sql,
            "message": f"✓ Modifie les enregistrements de {table}."
        }
    
    # Fallback
    return {
        "ok": True,
        "sql": f"SELECT * FROM {table};",
        "message": "✓ Traduction générale - vérifiez la requête."
    }
