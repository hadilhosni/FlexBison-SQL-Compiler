# -*- coding: utf-8 -*-
import subprocess
import json
import sys
import re
from pathlib import Path
from typing import Any, Dict, Optional


COMPILER_DIR = Path(__file__).parent.parent / "compiler"
COMPILER_EXE = COMPILER_DIR / "sql_compiler.exe" if sys.platform == "win32" else COMPILER_DIR / "sql_compiler"

# Mots-clés SQL réservés
KEYWORDS = {
    "SELECT", "FROM", "WHERE", "INSERT", "INTO", "VALUES", "UPDATE", "SET",
    "DELETE", "CREATE", "TABLE", "ALTER", "DROP", "ADD", "COLUMN",
    "ORDER", "BY", "GROUP", "HAVING", "JOIN", "ON", "AND", "OR", "NOT",
    "INNER", "LEFT", "RIGHT", "OUTER", "PRIMARY", "KEY", "FOREIGN", "DISTINCT",
    "LIMIT", "OFFSET", "ASC", "DESC", "AS", "INT", "VARCHAR", "FLOAT", "DATE", 
    "BOOL", "COUNT", "SUM", "AVG", "MIN", "MAX", "CASE", "WHEN", "THEN", "ELSE", "END"
}


def analyze_sql(query: str) -> Dict[str, Any]:
    """Analyse SQL avec détection d'erreurs lexicales et syntaxiques UNIQUEMENT (pas sémantique)."""
    
    if not query.strip():
        return _format_response(
            ok=False,
            statement_type="EMPTY",
            tokens=[],
            errors=[{
                "type": "lexicale",
                "position": {"ligne": 1, "colonne": 0},
                "message": "Requête vide"
            }],
            tables=[],
            suggestion="Entrez une requête SQL valide",
            query=query
        )
    
    # Essayer d'abord le compilateur C Flex/Bison
    if COMPILER_EXE.exists():
        return _analyze_with_c_compiler(query)
    
    # Fallback: analyse Python lexicale + syntaxique SEULEMENT
    return _analyze_with_python(query)


def _analyze_with_python(query: str) -> dict[str, Any]:
    """Analyse Python avec SEULEMENT erreurs lexicales et syntaxiques."""
    
    tokens = _tokenize(query)
    statement_type = _detect_statement_type(query)
    
    # Vérifications lexicales (priorité haute)
    lexical_errors = _check_lexical_errors(query, tokens)
    if lexical_errors:
        tables = _extract_tables(statement_type, query)
        return _format_response(
            ok=False,
            statement_type=statement_type,
            tokens=tokens,
            errors=lexical_errors,
            tables=tables,
            suggestion=_generate_suggestion(statement_type, lexical_errors, tables, query),
            query=query
        )
    
    # Vérifications syntaxiques
    syntax_errors = _check_syntax_errors(statement_type, query, tokens)
    if syntax_errors:
        tables = _extract_tables(statement_type, query)
        return _format_response(
            ok=False,
            statement_type=statement_type,
            tokens=tokens,
            errors=syntax_errors,
            tables=tables,
            suggestion=_generate_suggestion(statement_type, syntax_errors, tables, query),
            query=query
        )
    
    # Extraction des tables
    tables = _extract_tables(statement_type, query)
    
    # ✓ PAS D'analyse sémantique
    return _format_response(
        ok=True,
        statement_type=statement_type,
        tokens=tokens,
        errors=[],
        tables=tables,
        suggestion=_generate_suggestion(statement_type, [], tables, query),
        query=query
    )


def _check_lexical_errors(query: str, tokens: list) -> list[dict]:
    """Détecte erreurs lexicales - Couvre L001-L005."""
    errors = []
    upper = query.upper()
    
    # ========== L001/L002: Misspelled keywords ==========
    # Comprehensive typo detection for ALL SQL keywords
    problem_keywords = [
        # SELECT typos: SELEC, SELET, SELCT, SEECT, SLECT, LECT
        (r'\bSELEC\b', 'SELEC', 'SELECT'),
        (r'\bSELET\b', 'SELET', 'SELECT'),
        (r'\bSELCT\b', 'SELCT', 'SELECT'),
        (r'\bSEECT\b', 'SEECT', 'SELECT'),
        (r'\bSLECT\b', 'SLECT', 'SELECT'),
        (r'\bLECT\b', 'LECT', 'SELECT'),
        (r'\bSSELECT\b', 'SSELECT', 'SELECT'),
        (r'\bSSLECT\b', 'SSLECT', 'SELECT'),
        
        # UPDATE typos: UPDAT, UPDAE, UPDTE, UPATE, UDATE, PDATE
        (r'\bUPDAT\b', 'UPDAT', 'UPDATE'),
        (r'\bUPDAE\b', 'UPDAE', 'UPDATE'),
        (r'\bUPDTE\b', 'UPDTE', 'UPDATE'),
        (r'\bUPATE\b', 'UPATE', 'UPDATE'),
        (r'\bUDATE\b', 'UDATE', 'UPDATE'),
        (r'\bPDATE\b', 'PDATE', 'UPDATE'),
        
        # INSERT typos: INSER, INSET, INSRT, INERT, ISERT, SERT
        (r'\bINSER\b', 'INSER', 'INSERT'),
        (r'\bINSET\b', 'INSET', 'INSERT'),
        (r'\bINSRT\b', 'INSRT', 'INSERT'),
        (r'\bINERT\b', 'INERT', 'INSERT'),
        (r'\bISERT\b', 'ISERT', 'INSERT'),
        (r'\bSERT\b', 'SERT', 'INSERT'),
        
        # DELETE typos: DELET, DELEE, DELTE, DEETE, DLETE, ELETE
        (r'\bDELET\b', 'DELET', 'DELETE'),
        (r'\bDELEE\b', 'DELEE', 'DELETE'),
        (r'\bDELTE\b', 'DELTE', 'DELETE'),
        (r'\bDEETE\b', 'DEETE', 'DELETE'),
        (r'\bDLETE\b', 'DLETE', 'DELETE'),
        (r'\bELETE\b', 'ELETE', 'DELETE'),
        
        # CREATE typos: CREAT, CREAE, CRETE, CRATE, CEATE, REATE
        (r'\bCREAT\b', 'CREAT', 'CREATE'),
        (r'\bCREAE\b', 'CREAE', 'CREATE'),
        (r'\bCRETE\b', 'CRETE', 'CREATE'),
        (r'\bCRATE\b', 'CRATE', 'CREATE'),
        (r'\bCEATE\b', 'CEATE', 'CREATE'),
        (r'\bREATE\b', 'REATE', 'CREATE'),
        
        # DROP typos: DRO, DRP, DOP, ROP
        (r'\bDRO\b', 'DRO', 'DROP'),
        (r'\bDRP\b', 'DRP', 'DROP'),
        (r'\bDOP\b', 'DOP', 'DROP'),
        (r'\bROP\b', 'ROP', 'DROP'),
        
        # ALTER typos: ALTE, ALER, ATER, LTER
        (r'\bALTE\b', 'ALTE', 'ALTER'),
        (r'\bALER\b', 'ALER', 'ALTER'),
        (r'\bATER\b', 'ATER', 'ALTER'),
        (r'\bLTER\b', 'LTER', 'ALTER'),
        
        # FROM typos: FRO, FRM, FOM, ROM
        (r'\bFRO\b', 'FRO', 'FROM'),
        (r'\bFRM\b', 'FRM', 'FROM'),
        (r'\bFOM\b', 'FOM', 'FROM'),
        (r'\bROM\b', 'ROM', 'FROM'),
        
        # WHERE typos: WHER, WHEE, WHRE, WERE, HERE
        (r'\bWHER\b', 'WHER', 'WHERE'),
        (r'\bWHEE\b', 'WHEE', 'WHERE'),
        (r'\bWHRE\b', 'WHRE', 'WHERE'),
        (r'\bWERE\b', 'WERE', 'WHERE'),
        (r'\bHERE\b', 'HERE', 'WHERE'),
        
        # AND typos: AN, AD, ND
        (r'\bAN\b', 'AN', 'AND'),
        (r'\bAD\b', 'AD', 'AND'),
        (r'\bND\b', 'ND', 'AND'),
        
        # NOT typos: NO, NO (single typo for NOT)
        (r'\bNO\b', 'NO', 'NOT'),
        
        # TABLE typos: TABL, TABE, TALE, TBLE, ABLE
        (r'\bTABL\b', 'TABL', 'TABLE'),
        (r'\bTABE\b', 'TABE', 'TABLE'),
        (r'\bTALE\b', 'TALE', 'TABLE'),
        (r'\bTBLE\b', 'TBLE', 'TABLE'),
        (r'\bABLE\b', 'ABLE', 'TABLE'),
        
        # ADD typos: AD, DD (but NOT ADD itself - that's correct!)
        (r'\bDD\b', 'DD', 'ADD'),
        
        # BETWEEN typos: BETWEE, BETWEN, BEWTEEN
        (r'\bBETWEE\b', 'BETWEE', 'BETWEEN'),
        (r'\bBETWEN\b', 'BETWEN', 'BETWEEN'),
        (r'\bBEWTEEN\b', 'BEWTEEN', 'BETWEEN'),
        
        # DISTINCT typos: DSTINCT
        (r'\bDSTINCT\b', 'DSTINCT', 'DISTINCT'),
        
        # COUNT typos: CUNT, CONT, COUT, COU
        (r'\bCUNT\b', 'CUNT', 'COUNT'),
        (r'\bCONT\b', 'CONT', 'COUNT'),
        (r'\bCOUT\b', 'COUT', 'COUNT'),
        (r'\bCOU\b', 'COU', 'COUNT'),
        
        # LIKE typos: LKE, LIE, KE
        (r'\bLKE\b', 'LKE', 'LIKE'),
        (r'\bLIE\b', 'LIE', 'LIKE'),
        (r'\bKE\b', 'KE', 'LIKE'),
        
        # INNER typos: INER, INNE, INEE
        (r'\bINER\b', 'INER', 'INNER'),
        (r'\bINNE\b', 'INNE', 'INNER'),
        (r'\bINEE\b', 'INEE', 'INNER'),
        
        # UNION typos: UNON, UNIO, NNION, UNOIN
        (r'\bUNON\b', 'UNON', 'UNION'),
        (r'\bUNIO\b', 'UNIO', 'UNION'),
        (r'\bNNION\b', 'NNION', 'UNION'),
        (r'\bUNOIN\b', 'UNOIN', 'UNION'),
        
        # DESC typos: DSC, DES, DC, SC
        (r'\bDSC\b', 'DSC', 'DESC'),
        
        # AS typos: A (risky but context matters)
        # Note: 'A' alone could be a column, so we only check in SELECT clause context
        # This will be handled with more context in a separate function if needed
        
        # ASC typos: ACS, ACE, ASE (not implemented to avoid confusion with AS)
        # ASC is less common so skip for now
    ]
    
    for pattern, wrong_keyword, correct_keyword in problem_keywords:
        if re.search(pattern, upper):
            pos = re.search(pattern, upper).start()
            errors.append({
                "type": "lexicale",
                "position": {"ligne": 1, "colonne": pos},
                "message": f"Mot-clé SQL mal orthographié: '{wrong_keyword}' -> Correction: '{correct_keyword}'"
            })
            return errors
    
    # ========== L003: Invalid symbols ==========
    # Detect invalid characters like #, $, %, @, etc. (outside of strings)
    # First, find all quoted strings to skip them
    quoted_ranges = []
    for match in re.finditer(r"'[^']*'|\"[^\"]*\"", query):
        quoted_ranges.append((match.start(), match.end()))
    
    def is_in_quotes(pos):
        """Check if position is inside quoted string"""
        for start, end in quoted_ranges:
            if start < pos < end:
                return True
        return False
    
    # Now check for invalid symbols outside quotes
    # NOTE: % is allowed for SQL LIKE wildcards
    invalid_symbols = [
        (r'[#]', '#'),
        (r'[$]', '$'),
        (r'[@]', '@'),
        (r'[&\[\]{}\~\^\`]', None),  # Will use matched char (% is allowed for LIKE)
    ]
    
    for pattern, default_char in invalid_symbols:
        matches = re.finditer(pattern, query)
        for match in matches:
            pos = match.start()
            # Skip if inside quotes
            if is_in_quotes(pos):
                continue
            
            char = match.group(0) if default_char is None else default_char
            errors.append({
                "type": "lexicale",
                "position": {"ligne": 1, "colonne": pos},
                "message": f"Caractère invalide: '{char}'. Caractères autorisés: A-Z, a-z, 0-9, _, -, *, (, ), =, <, >, !, ., ,, ;, ', \""
            })
            return errors
    
    # ========== L004: Missing quotes for string values ==========
    # Pattern 1: = identifier without quotes (in WHERE, SET, etc.)
    unquoted_pattern1 = r'=\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*[;,)\n]'
    for match in re.finditer(unquoted_pattern1, query):
        value = match.group(1)
        if value.upper() not in KEYWORDS and value not in {"true", "false"} and not value.isdigit():
            pos = match.start(1)
            errors.append({
                "type": "lexicale",
                "position": {"ligne": 1, "colonne": pos},
                "message": f"Valeur texte '{value}' doit être entre guillemets: '{value}'"
            })
            return errors
    
    # Pattern 2: SET name=John (without quotes)
    set_pattern = r'SET\s+([a-zA-Z_]\w*)\s*=\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*'
    for match in re.finditer(set_pattern, query):
        value = match.group(2)
        if value.upper() not in KEYWORDS and value not in {"true", "false"} and not value.isdigit():
            pos = match.start(2)
            errors.append({
                "type": "lexicale",
                "position": {"ligne": 1, "colonne": pos},
                "message": f"Valeur texte '{value}' doit être entre guillemets: '{value}'"
            })
            return errors
    
    # Pattern 3: WHERE nom=Ali (text value without quotes)
    where_pattern = r'WHERE\s+([a-zA-Z_]\w*)\s*=\s*([a-zA-Z_][a-zA-Z0-9_]*)'
    for match in re.finditer(where_pattern, query):
        value = match.group(2)
        if value.upper() not in KEYWORDS and value not in {"true", "false"} and not value.isdigit():
            pos = match.start(2)
            errors.append({
                "type": "lexicale",
                "position": {"ligne": 1, "colonne": pos},
                "message": f"Valeur texte '{value}' doit être entre guillemets: '{value}'"
            })
            return errors
    
    # ========== L005: Invalid identifier (starts with digit) ==========
    # Pattern: digits followed by letters
    invalid_ids = re.findall(r'\b(\d+[a-zA-Z_]\w*)\b', query)
    if invalid_ids:
        pos = query.find(invalid_ids[0])
        errors.append({
            "type": "lexicale",
            "position": {"ligne": 1, "colonne": pos},
            "message": f"Identifiant invalide: '{invalid_ids[0]}' - ne peut pas commencer par un chiffre"
        })
        return errors
    
    return errors


def _check_syntax_errors(statement_type: str, query: str, tokens: list) -> list[dict]:
    """Détecte erreurs syntaxiques selon les grammaires universelles SQL."""
    errors = []
    upper = query.upper()
    
    if statement_type == "SELECT":
        return _validate_select(query, upper, errors)
    elif statement_type == "INSERT":
        return _validate_insert(query, upper, errors)
    elif statement_type == "UPDATE":
        return _validate_update(query, upper, errors)
    elif statement_type == "DELETE":
        return _validate_delete(query, upper, errors)
    elif statement_type == "CREATE":
        return _validate_create(query, upper, errors)
    elif statement_type == "ALTER":
        return _validate_alter(query, upper, errors)
    elif statement_type == "DROP":
        return _validate_drop(query, upper, errors)
    
    return errors


def _validate_select(query: str, upper: str, errors: list) -> list[dict]:
    """SELECT [DISTINCT] {* OU colonnes} FROM table [WHERE] [GROUP BY] [HAVING] [ORDER BY] [LIMIT]"""
    
    # FROM obligatoire
    if "FROM" not in upper:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("SELECT")},
            "message": "Mot-clé FROM manquant: SELECT doit avoir FROM (SELECT * FROM table)"
        })
        return errors
    
    # SELECT doit avoir colonnes ou *
    if re.search(r'SELECT\s+FROM', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("SELECT")},
            "message": "SELECT incomplet: doit avoir une colonne ou * avant FROM"
        })
        return errors
    
    # FROM suivi d'un mot-clé
    from_match = re.search(r'FROM\s+([A-Za-z_]\w*)', upper)
    if from_match and from_match.group(1) in {"WHERE", "GROUP", "ORDER", "HAVING", "LIMIT", "INNER", "LEFT", "RIGHT", "FULL", "UNION"}:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("FROM")},
            "message": f"Nom de table manquant après FROM (mot-clé trouvé '{from_match.group(1)}' au lieu d'une table)"
        })
        return errors
    
    # Vérifier les tokens invalides après FROM table_name
    # Pattern: FROM table_name INVALID_TOKEN (où INVALID_TOKEN n'est pas WHERE, GROUP BY, ORDER BY, HAVING, LIMIT, etc.)
    from_table_match = re.search(r'FROM\s+([A-Za-z_]\w*)\s+([A-Za-z_]\w*)', upper)
    if from_table_match:
        table_name = from_table_match.group(1)
        next_token = from_table_match.group(2)
        valid_keywords = {"WHERE", "GROUP", "ORDER", "HAVING", "LIMIT", "INNER", "LEFT", "RIGHT", "FULL", "CROSS", "UNION", "EXCEPT", "INTERSECT", "AND", "OR"}
        
        if next_token not in valid_keywords:
            # C'est probablement une tentative de WHERE/ON sans le mot-clé
            errors.append({
                "type": "syntaxique",
                "position": {"ligne": 1, "colonne": upper.find(next_token, upper.find("FROM"))},
                "message": f"Token invalide après '{table_name}': '{next_token}' doit être précédé par WHERE, GROUP BY, ORDER BY, etc. (ou c'est une table jointe)"
            })
            return errors
    
    # WHERE sans condition
    where_match = re.search(r'WHERE\s*([;)]|$)', upper)
    if where_match:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("WHERE")},
            "message": "WHERE incomplet: condition manquante"
        })
        return errors
    
    # WHERE avec colonne sans opérateur
    where_col_match = re.search(r'WHERE\s+([A-Za-z_]\w*)\s*(?:AND|OR|GROUP|ORDER|HAVING|LIMIT|$|[;])', upper)
    if where_col_match:
        col_name = where_col_match.group(1)
        if not re.search(rf'WHERE\s+[A-Za-z_]\w*\s*[=<>!]|IN\s*\(|LIKE|BETWEEN', query[query.upper().find("WHERE"):]):
            errors.append({
                "type": "syntaxique",
                "position": {"ligne": 1, "colonne": upper.find("WHERE")},
                "message": f"WHERE incomplet: '{col_name}' doit avoir un opérateur (=, <, >, IN, LIKE, BETWEEN, etc.)"
            })
            return errors
    
    # WHERE avec opérateur mais pas de valeur
    if re.search(r'WHERE\s+[A-Za-z_]\w*\s*[=<>!]+\s*[;)\s]*$', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("WHERE")},
            "message": "WHERE: opérateur sans valeur - ajoutez une valeur après l'opérateur"
        })
        return errors
    
    # BETWEEN incomplet: BETWEEN sans aucune valeur
    if re.search(r'BETWEEN\s*[;)\s]*$', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("BETWEEN")},
            "message": "BETWEEN incomplet: utilisez BETWEEN value1 AND value2"
        })
        return errors
    
    # BETWEEN incomplet: BETWEEN valeur1 (sans AND)
    if re.search(r'BETWEEN\s+[A-Za-z0-9_\']+\s*[;)\s]*$', upper) and 'AND' not in upper[upper.find('BETWEEN'):]:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("BETWEEN")},
            "message": "BETWEEN incomplet: utilisez BETWEEN value1 AND value2"
        })
        return errors
    
    # BETWEEN incomplet: BETWEEN valeur1 AND (sans valeur2)
    if re.search(r'BETWEEN\s+[A-Za-z0-9_\']+\s+AND\s*[;)\s]*$', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("BETWEEN")},
            "message": "BETWEEN incomplet: ajoutez la deuxième valeur après AND"
        })
        return errors
    
    # Vérifier l'ordre des clauses: WHERE < GROUP BY < HAVING < ORDER BY < LIMIT
    where_pos = upper.find("WHERE") if "WHERE" in upper else float('inf')
    group_pos = upper.find("GROUP") if "GROUP" in upper else float('inf')
    having_pos = upper.find("HAVING") if "HAVING" in upper else float('inf')
    order_pos = upper.find("ORDER") if "ORDER" in upper else float('inf')
    limit_pos = upper.find("LIMIT") if "LIMIT" in upper else float('inf')
    
    if where_pos < group_pos and group_pos < where_pos:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": group_pos},
            "message": "Erreur d'ordre: WHERE doit venir AVANT GROUP BY"
        })
        return errors
    
    if group_pos < having_pos and having_pos < group_pos:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": having_pos},
            "message": "Erreur d'ordre: HAVING doit venir APRÈS GROUP BY"
        })
        return errors
    
    # GROUP sans BY
    if "GROUP" in upper and "BY" not in query[upper.find("GROUP"):upper.find("BY") + 2] if "BY" in query[upper.find("GROUP"):] else True:
        group_match = re.search(r'GROUP\s+([A-Za-z_])', upper)
        if group_match:
            errors.append({
                "type": "syntaxique",
                "position": {"ligne": 1, "colonne": upper.find("GROUP")},
                "message": "GROUP doit être suivi de BY (GROUP BY colonne)"
            })
            return errors
    
    # ORDER sans BY
    if "ORDER" in upper and "BY" not in query[upper.find("ORDER"):]:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("ORDER")},
            "message": "ORDER doit être suivi de BY (ORDER BY colonne [ASC|DESC])"
        })
        return errors
    
    # JOIN sans ON
    if "JOIN" in upper and "ON" not in upper:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("JOIN")},
            "message": "JOIN doit avoir une clause ON (JOIN table ON condition_jointure)"
        })
        return errors
    
    return errors


def _validate_insert(query: str, upper: str, errors: list) -> list[dict]:
    """INSERT INTO table [(cols)] {VALUES (...) OU SELECT ...}"""
    
    if "INTO" not in upper:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": 0},
            "message": "INSERT doit avoir INTO: INSERT INTO table [(colonnes)] VALUES (valeurs)"
        })
        return errors
    
    # Vérifier qu'il y a un nom de table après INTO
    if not re.search(r'INTO\s+[a-zA-Z_]\w*', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("INTO") + 4},
            "message": "Nom de table manquant: INSERT INTO doit avoir un nom de table (ex: INSERT INTO users (colonnes) VALUES (valeurs))"
        })
        return errors
    
    # VALUES ou SELECT obligatoire
    if "VALUES" not in upper and "SELECT" not in upper:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": 0},
            "message": "INSERT doit avoir VALUES (...) ou SELECT ..."
        })
        return errors
    
    # Vérifier nombre colonnes = nombre valeurs
    cols_match = re.search(r'INTO\s+\w+\s*\(([^)]+)\)', upper)
    vals_match = re.search(r'VALUES\s*\(([^)]+)\)', upper)
    
    if cols_match and vals_match:
        cols_count = len([c.strip() for c in cols_match.group(1).split(',')])
        vals_count = len([v.strip() for v in vals_match.group(1).split(',')])
        
        if cols_count != vals_count:
            errors.append({
                "type": "syntaxique",
                "position": {"ligne": 1, "colonne": 0},
                "message": f"Erreur: {cols_count} colonne(s) mais {vals_count} valeur(s). Ils doivent être égaux."
            })
            return errors
    
    return errors


def _validate_update(query: str, upper: str, errors: list) -> list[dict]:
    """UPDATE table SET colonne=valeur [WHERE conditions]"""
    
    if "SET" not in upper:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": 0},
            "message": "UPDATE doit avoir SET: UPDATE table SET colonne = valeur [WHERE ...]"
        })
        return errors
    
    # SET sans colonne ou sans valeur
    set_match = re.search(r'SET\s+([A-Za-z_]\w*)\s*=\s*([,;]|$)', upper)
    if set_match:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("SET")},
            "message": f"SET incomplet: '{set_match.group(1)}' n'a pas de valeur"
        })
        return errors
    
    return errors


def _validate_delete(query: str, upper: str, errors: list) -> list[dict]:
    """DELETE FROM table [WHERE conditions]"""
    
    if "FROM" not in upper:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": 0},
            "message": "DELETE doit avoir FROM: DELETE FROM table [WHERE conditions]"
        })
        return errors
    
    # FROM suivi d'un mot-clé
    from_match = re.search(r'FROM\s+([A-Za-z_]\w*)', upper)
    if from_match and from_match.group(1) in {"WHERE", "GROUP", "ORDER", "LIMIT", "INNER", "LEFT", "RIGHT"}:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("FROM")},
            "message": f"Nom de table manquant après FROM (mot-clé trouvé '{from_match.group(1)}')"
        })
        return errors
    
    return errors


def _validate_create(query: str, upper: str, errors: list) -> list[dict]:
    """CREATE TABLE nom_table (col1 type [contrainte], col2 type, ...)"""
    
    if "TABLE" not in upper:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": 0},
            "message": "CREATE doit avoir TABLE: CREATE TABLE nom_table (colonnes)"
        })
        return errors
    
    # Vérifier la structure: CREATE TABLE nom (colonnes)
    if not re.search(r'CREATE\s+TABLE\s+([A-Za-z_]\w*)\s*\(', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("CREATE")},
            "message": "CREATE TABLE: structure incorrecte. Syntaxe: CREATE TABLE nom (colonne1 type, colonne2 type, ...)"
        })
        return errors
    
    # Vérifier qu'il y a du contenu entre parenthèses
    match = re.search(r'CREATE\s+TABLE\s+([A-Za-z_]\w*)\s*\(([^)]*)\)', upper)
    if match and not match.group(2).strip():
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": query.find("(")},
            "message": "CREATE TABLE: définition des colonnes ne peut pas être vide"
        })
        return errors
    
    return errors


def _validate_alter(query: str, upper: str, errors: list) -> list[dict]:
    """ALTER TABLE nom_table {ADD col type | DROP COLUMN col | MODIFY COLUMN col type | RENAME TO nouveau_nom}"""
    
    if "TABLE" not in upper:
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": 0},
            "message": "ALTER doit avoir TABLE: ALTER TABLE nom {ADD | DROP COLUMN | MODIFY COLUMN | RENAME}"
        })
        return errors
    
    # Vérifier qu'il y a un opérateur: ADD, DROP, MODIFY, RENAME
    if not re.search(r'TABLE\s+([A-Za-z_]\w*)\s+(?:ADD|DROP|MODIFY|RENAME)', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": upper.find("TABLE") + 5},
            "message": "ALTER TABLE: doit avoir ADD, DROP COLUMN, MODIFY COLUMN ou RENAME"
        })
        return errors
    
    return errors


def _validate_drop(query: str, upper: str, errors: list) -> list[dict]:
    """DROP {TABLE | DATABASE | VIEW | INDEX} nom [IF EXISTS]"""
    
    if not re.search(r'DROP\s+(?:TABLE|DATABASE|VIEW|INDEX)', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": 0},
            "message": "DROP: doit avoir TABLE, DATABASE, VIEW ou INDEX"
        })
        return errors
    
    # Vérifier qu'il y a un nom après le type
    if not re.search(r'DROP\s+(?:TABLE|DATABASE|VIEW|INDEX)\s+(?:IF\s+EXISTS\s+)?([A-Za-z_]\w*)', upper):
        errors.append({
            "type": "syntaxique",
            "position": {"ligne": 1, "colonne": 0},
            "message": "DROP: nom de l'objet manquant"
        })
        return errors
    
    return errors


def _extract_field_data(statement_type: str, query: str) -> dict[str, Any]:
    """
    Extrait les informations des colonnes/données selon le type de requête.
    Retourne: {field_names: [], operation_details: {...}}
    """
    upper = query.upper()
    field_names = []
    operation_details = {}
    
    if statement_type == "SELECT":
        # Extraire les colonnes sélectionnées entre SELECT et FROM
        match = re.search(r'SELECT\s+(?:DISTINCT\s+)?(.+?)\s+FROM', upper)
        if match:
            columns_str = match.group(1).strip()
            if columns_str == "*":
                field_names = ["*"]
            else:
                # Diviser par virgules et nettoyer
                columns = [col.strip() for col in columns_str.split(",")]
                field_names = [col.lower() for col in columns if col.strip()]
        operation_details = {
            "type": "Sélection",
            "columns_count": len(field_names) if field_names else 0,
            "columns_list": field_names
        }
    
    elif statement_type == "INSERT":
        # Extraire la table et les colonnes insérées
        table_match = re.search(r'INTO\s+([a-zA-Z_]\w*)', upper)
        table_name = table_match.group(1).lower() if table_match else "?"
        
        # Extraire les colonnes
        cols_match = re.search(r'INTO\s+[a-zA-Z_]\w*\s*\(([^)]+)\)', upper)
        if cols_match:
            columns_str = cols_match.group(1).strip()
            field_names = [col.strip().lower() for col in columns_str.split(",")]
        
        # Extraire les valeurs
        values_match = re.search(r'VALUES\s*\(([^)]+)\)', query)
        values_list = []
        if values_match:
            values_str = values_match.group(1)
            # Gérer les valeurs entre quotes et les nombres
            values_list = re.findall(r"'[^']*'|\"[^\"]*\"|[^,]+", values_str)
            values_list = [v.strip().strip("'\"") for v in values_list]
        
        operation_details = {
            "type": "Insertion",
            "table": table_name,
            "columns": field_names,
            "values": values_list,
            "columns_count": len(field_names)
        }
    
    elif statement_type == "UPDATE":
        # Extraire la table et les colonnes modifiées
        table_match = re.search(r'UPDATE\s+([a-zA-Z_]\w*)', upper)
        table_name = table_match.group(1).lower() if table_match else "?"
        
        # Extraire les colonnes du SET
        set_match = re.search(r'SET\s+(.+?)(?:WHERE|$)', upper)
        if set_match:
            set_clause = set_match.group(1).strip()
            # Extraire col1=val1, col2=val2, ...
            assignments = re.findall(r'([a-zA-Z_]\w*)\s*=', set_clause)
            field_names = [col.lower() for col in assignments]
        
        # Extraire la condition WHERE
        where_match = re.search(r'WHERE\s+(.+?)(?:;|$)', query)
        where_clause = where_match.group(1).strip() if where_match else ""
        
        operation_details = {
            "type": "Mise à jour",
            "table": table_name,
            "updated_columns": field_names,
            "where_clause": where_clause,
            "columns_count": len(field_names)
        }
    
    elif statement_type == "DELETE":
        # Extraire la table et la condition WHERE
        table_match = re.search(r'FROM\s+([a-zA-Z_]\w*)', upper)
        table_name = table_match.group(1).lower() if table_match else "?"
        
        where_match = re.search(r'WHERE\s+(.+?)(?:;|$)', query)
        where_clause = where_match.group(1).strip() if where_match else "TOUTES LES LIGNES"
        
        operation_details = {
            "type": "Suppression",
            "table": table_name,
            "where_clause": where_clause,
            "warning": "Supprimer toutes les lignes!" if where_clause == "TOUTES LES LIGNES" else ""
        }
    
    elif statement_type == "CREATE":
        # Extraire la table et les colonnes
        table_match = re.search(r'TABLE\s+([a-zA-Z_]\w*)', upper)
        table_name = table_match.group(1).lower() if table_match else "?"
        
        # Extraire les colonnes entre parenthèses
        cols_match = re.search(r'TABLE\s+[a-zA-Z_]\w*\s*\((.+)\)', query, re.DOTALL)
        if cols_match:
            columns_str = cols_match.group(1)
            # Extraire les noms de colonnes
            columns = re.findall(r'([a-zA-Z_]\w*)\s+(?:INT|VARCHAR|FLOAT|DATE|BOOL|TEXT|DECIMAL)', columns_str, re.IGNORECASE)
            field_names = [col.lower() for col in columns]
        
        operation_details = {
            "type": "Création de table",
            "table": table_name,
            "columns": field_names,
            "columns_count": len(field_names)
        }
    
    elif statement_type == "ALTER":
        # Extraire la table et l'action
        table_match = re.search(r'TABLE\s+([a-zA-Z_]\w*)', upper)
        table_name = table_match.group(1).lower() if table_match else "?"
        
        # Déterminer l'action: ADD, DROP, MODIFY, RENAME
        if "ADD" in upper:
            add_match = re.search(r'ADD\s+(?:COLUMN\s+)?([a-zA-Z_]\w*)', upper)
            action = f"Ajouter colonne: {add_match.group(1).lower()}" if add_match else "Ajouter colonne"
        elif "DROP" in upper:
            drop_match = re.search(r'DROP\s+(?:COLUMN\s+)?([a-zA-Z_]\w*)', upper)
            action = f"Supprimer colonne: {drop_match.group(1).lower()}" if drop_match else "Supprimer colonne"
        elif "MODIFY" in upper:
            modify_match = re.search(r'MODIFY\s+(?:COLUMN\s+)?([a-zA-Z_]\w*)', upper)
            action = f"Modifier colonne: {modify_match.group(1).lower()}" if modify_match else "Modifier colonne"
        elif "RENAME" in upper:
            rename_match = re.search(r'RENAME\s+(?:COLUMN\s+)?([a-zA-Z_]\w*)', upper)
            action = f"Renommer colonne: {rename_match.group(1).lower()}" if rename_match else "Renommer colonne"
        else:
            action = "Modifier table"
        
        operation_details = {
            "type": "Modification de table",
            "table": table_name,
            "action": action
        }
    
    elif statement_type == "DROP":
        # Extraire la table
        table_match = re.search(r'DROP\s+TABLE\s+(?:IF\s+EXISTS\s+)?([a-zA-Z_]\w*)', upper)
        table_name = table_match.group(1).lower() if table_match else "?"
        
        operation_details = {
            "type": "Suppression de table",
            "table": table_name,
            "warning": "⚠️ ATTENTION: Cette action supprime définitivement la table!"
        }
    
    return {
        "field_names": field_names,
        "operation_details": operation_details
    }


def _format_response(ok: bool, statement_type: str, tokens: list, errors: list, 
                    tables: list, suggestion: str, query: str = "") -> dict[str, Any]:
    """Formate la réponse."""
    
    description = ""
    if statement_type == "SELECT":
        tables_str = ", ".join(tables) if tables else "non identifié"
        description = f"Sélection de données depuis {tables_str}"
    elif statement_type == "INSERT":
        tables_str = ", ".join(tables) if tables else "non identifié"
        description = f"Insertion de données dans {tables_str}"
    elif statement_type == "UPDATE":
        tables_str = ", ".join(tables) if tables else "non identifié"
        description = f"Mise à jour des données dans {tables_str}"
    elif statement_type == "DELETE":
        tables_str = ", ".join(tables) if tables else "non identifié"
        description = f"Suppression de données dans {tables_str}"
    elif statement_type == "CREATE":
        description = "Création d'une nouvelle table"
    elif statement_type == "ALTER":
        description = "Modification de la structure d'une table"
    elif statement_type == "DROP":
        description = "Suppression d'une table"
    
    # Extraire les données des colonnes
    field_data = _extract_field_data(statement_type, query)
    
    return {
        "ok": ok,
        "validated": not bool(errors),
        "statementType": statement_type,
        "typeLabel": _get_type_label(statement_type),
        "description": description,
        "tokens": tokens,
        "tables": tables,
        "field_names": field_data["field_names"],
        "operation_details": field_data["operation_details"],
        "errors": errors,
        "errorCount": len(errors),
        "suggestion": suggestion,
    }


def _tokenize(query: str) -> list[dict[str, Any]]:
    """Tokenización."""
    tokens = []
    pattern = r"'[^']*'|\"[^\"]*\"|\d+\.\d+|\d+|[a-zA-Z_]\w*|>=|<=|<>|!=|[=<>!+\-*/%]|[(),;.]"
    
    for match in re.finditer(pattern, query, re.IGNORECASE):
        text = match.group()
        col_start = match.start()
        
        if text[0] in ("'", '"'):
            tok_type = "CHAÎNE"
        elif text[0].isdigit():
            tok_type = "NOMBRE"
        elif text.upper() in KEYWORDS:
            tok_type = "MOT-CLÉ"
        elif text in ("=", "<", ">", "<=", ">=", "<>", "!=", "+", "-", "*", "/", "%"):
            tok_type = "OPÉRATEUR"
        elif text in ("(", ")", ",", ";", "."):
            tok_type = "SYMBOLE"
        else:
            tok_type = "IDENTIFIANT"
        
        tokens.append({
            "type": tok_type,
            "valeur": text,
            "position": {"ligne": 1, "colonne": col_start}
        })
    
    return tokens


def _detect_statement_type(query: str) -> str:
    """Détecte le type de requête."""
    upper = query.strip().upper()
    
    # Nettoyer les espaces excessifs
    upper = ' '.join(upper.split())
    
    # Chercher les mots-clés SQL au début (en ignorant les espaces)
    if upper.startswith("SELECT"):
        return "SELECT"
    elif upper.startswith("INSERT"):
        return "INSERT"
    elif upper.startswith("UPDATE"):
        return "UPDATE"
    elif upper.startswith("DELETE"):
        return "DELETE"
    elif upper.startswith("CREATE"):
        return "CREATE"
    elif upper.startswith("ALTER"):
        return "ALTER"
    elif upper.startswith("DROP"):
        return "DROP"
    # Chercher les mots-clés même s'il y a du texte avant
    elif "SELECT" in upper:
        return "SELECT"
    elif "INSERT" in upper:
        return "INSERT"
    elif "UPDATE" in upper:
        return "UPDATE"
    elif "DELETE" in upper:
        return "DELETE"
    elif "CREATE" in upper:
        return "CREATE"
    elif "ALTER" in upper:
        return "ALTER"
    elif "DROP" in upper:
        return "DROP"
    else:
        return "UNKNOWN"


def _extract_tables(statement_type: str, query: str) -> list[str]:
    """Extrae nombres de tablas."""
    tables = []
    upper = query.upper()
    
    if statement_type == "SELECT":
        # Pattern plus flexible pour supporter les accents et noms variés
        match = re.search(r'FROM\s+([a-zA-Z_][a-zA-Z0-9_]*)', upper, re.UNICODE)
        if match:
            tables.append(match.group(1).lower())
        
        join_matches = re.findall(r'JOIN\s+([a-zA-Z_][a-zA-Z0-9_]*)', upper, re.UNICODE)
        tables.extend([m.lower() for m in join_matches])
    
    elif statement_type == "INSERT":
        match = re.search(r'INTO\s+([a-zA-Z_][a-zA-Z0-9_]*)', upper, re.UNICODE)
        if match:
            tables.append(match.group(1).lower())
    
    elif statement_type == "UPDATE":
        match = re.search(r'UPDATE\s+([a-zA-Z_][a-zA-Z0-9_]*)', upper, re.UNICODE)
        if match:
            tables.append(match.group(1).lower())
    
    elif statement_type == "DELETE":
        match = re.search(r'FROM\s+([a-zA-Z_][a-zA-Z0-9_]*)', upper, re.UNICODE)
        if match:
            tables.append(match.group(1).lower())
    
    elif statement_type in ("CREATE", "ALTER", "DROP"):
        match = re.search(r'TABLE\s+([a-zA-Z_][a-zA-Z0-9_]*)', upper, re.UNICODE)
        if match:
            tables.append(match.group(1).lower())
    
    return list(set(tables))


def _get_type_label(stmt_type: str) -> str:
    """Labels."""
    labels = {
        "SELECT": "Sélection (SELECT)",
        "INSERT": "Insertion (INSERT)",
        "UPDATE": "Mise à jour (UPDATE)",
        "DELETE": "Suppression (DELETE)",
        "CREATE": "Création (CREATE)",
        "ALTER": "Modification (ALTER)",
        "DROP": "Suppression de table (DROP)"
    }
    return labels.get(stmt_type, "Inconnu")


def _generate_suggestion(statement_type: str, errors: list, tables: list, query: str = "") -> str:
    """Génère suggestions avec requête corrigée si nécessaire."""
    if not errors:
        if statement_type == "SELECT":
            tables_str = ", ".join(tables) if tables else "tables"
            return f"✓ Valide. Requête SELECT pour {tables_str}. Améliorez avec WHERE, ORDER BY, GROUP BY."
        elif statement_type == "INSERT":
            tables_str = ", ".join(tables) if tables else "la table"
            return f"✓ Valide. Insertion dans {tables_str}."
        elif statement_type == "UPDATE":
            tables_str = ", ".join(tables) if tables else "la table"
            return f"✓ Valide. Mise à jour dans {tables_str}."
        elif statement_type == "DELETE":
            tables_str = ", ".join(tables) if tables else "la table"
            return f"✓ Valide. Suppression dans {tables_str}."
        elif statement_type == "CREATE":
            return "✓ Valide. Nouvelle table sera créée."
        elif statement_type == "ALTER":
            return "✓ Valide. Table modifiée."
        elif statement_type == "DROP":
            return "✓ Valide. Table sera supprimée!"
        else:
            return "✓ Requête non standard mais valide."
    
    # Erreurs
    if errors:
        error = errors[0]
        error_msg = f"✗ Erreur {error['type']}: {error['message']}"
        
        # Générer une requête corrigée
        corrected = _generate_corrected_query(query, error)
        if corrected and corrected != query:
            error_msg += f"\n\n📝 Requête corrigée:\n[CODE]{corrected}[/CODE]"
        
        return error_msg
    
    return "✗ Erreur inconnue"


def _generate_corrected_query(query: str, error: dict) -> str:
    """Génère une requête corrigée basée sur l'erreur."""
    upper = query.upper()
    
    # Cas: Token invalide après FROM (e.g., "FROM users age >= ;")
    if "Token invalide après" in error.get('message', ''):
        # Chercher le pattern: FROM table_name INVALID_TOKEN
        from_table_match = re.search(r'FROM\s+([A-Za-z_]\w*)\s+([A-Za-z_]\w*)', upper)
        if from_table_match:
            table_name = from_table_match.group(1)
            invalid_token = from_table_match.group(2)
            # Remplacer par WHERE
            result = re.sub(
                rf'(FROM\s+{re.escape(table_name)})\s+{re.escape(invalid_token)}',
                rf'\1 WHERE {invalid_token}',
                query,
                flags=re.IGNORECASE
            )
            # Si on a un opérateur sans valeur après, ajouter une valeur
            result_stripped = result.rstrip(';').rstrip()
            if result_stripped.endswith(('>=', '<=', '=', '>', '<', '!=')):
                if result_stripped.endswith('>='):
                    result = result_stripped + " 18;"
                elif result_stripped.endswith('<='):
                    result = result_stripped + " 100;"
                elif result_stripped.endswith(('=', '!=')):
                    result = result_stripped + " valeur;"
                elif result_stripped.endswith('>'):
                    result = result_stripped + " 0;"
                elif result_stripped.endswith('<'):
                    result = result_stripped + " 100;"
            elif not result.endswith(';'):
                result = result + ";"
            return result
    
    # Cas: WHERE opérateur sans valeur (e.g., "WHERE age >=")
    if "WHERE" in upper and ("opérateur sans valeur" in error.get('message', '')):
        # Chercher l'opérateur sans valeur - enlever le ; et les espaces
        cleaned = query.rstrip(';').rstrip()
        if cleaned.endswith(('>=', '<=', '=', '>', '<', '!=')):
            # Ajouter une valeur d'exemple
            if cleaned.endswith('>='):
                return cleaned + " 18;"
            elif cleaned.endswith('<='):
                return cleaned + " 100;"
            elif cleaned.endswith('='):
                return cleaned + " valeur;"
            elif cleaned.endswith('>'):
                return cleaned + " 0;"
            elif cleaned.endswith('<'):
                return cleaned + " 100;"
            elif cleaned.endswith('!='):
                return cleaned + " valeur;"
    
    # Cas: INSERT INTO sans nom de table (e.g., "INSERT INTO (name, email) VALUES (...)")
    if "Nom de table manquant" in error.get('message', ''):
        # Chercher INSERT INTO directement suivi par (
        result = re.sub(
            r'(INSERT\s+INTO)\s+\(',
            r'\1 table (',
            query,
            flags=re.IGNORECASE
        )
        if not result.endswith(';'):
            result = result + ";"
        return result
    
    # Cas: FROM manquant dans SELECT
    statement_type = _detect_statement_type(query)
    if statement_type == "SELECT":
        if "FROM" not in upper and "SELECT" in upper:
            # Ajouter FROM avec la première table trouvée
            if tables := _extract_tables("SELECT", query):
                return query.rstrip(';') + f" FROM {tables[0]};"
    
    # Cas: SELECT incomplet
    if statement_type == "SELECT" and "FROM" in upper:
        match = re.search(r'SELECT\s+(?:DISTINCT\s+)?(.+?)\s+FROM', upper)
        if match:
            cols_part = match.group(1).strip()
            if not cols_part or cols_part == "":
                # SELECT vide, ajouter *
                return query[:match.end(1)] + "*" + query[match.end(1):]
    
    # Retourner la requête originale si pas de correction possible
    return query



def _analyze_with_c_compiler(query: str) -> dict[str, Any]:
    """Utilise compilateur C - avec fallback sur erreur."""
    try:
        result = subprocess.run([str(COMPILER_EXE), query], capture_output=True, text=True, timeout=5)
        
        # Vérifier si compilateur a crash ou erreur système
        if result.returncode != 0 or not result.stdout.strip():
            # Fallback sur analyse Python
            return _analyze_with_python(query)
        
        try:
            output = json.loads(result.stdout)
            # Si parsing réussi, utiliser résultats compilateur
            statement_type = _detect_statement_type(query)
            tokens = _tokenize(query)
            tables = _extract_tables(statement_type, query)
            
            return _format_response(
                ok=output.get("ok", True),
                statement_type=statement_type,
                tokens=tokens,
                errors=output.get("errors", []),
                tables=tables,
                suggestion=output.get("suggestion", "✓ Compilé avec succès"),
                query=query
            )
        except json.JSONDecodeError:
            # JSON invalide - fallback Python
            return _analyze_with_python(query)
    
    except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
        # Compilateur non disponible - fallback sur Python
        return _analyze_with_python(query)
