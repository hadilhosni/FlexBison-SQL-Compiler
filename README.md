# SQL Compass - Compilateur SQL avec Flex/Bison

Projet de compilation réalisé avec **Flex** (analyse lexicale) et **Bison** (analyse syntaxique) pour l'interprétation et la manipulation de requêtes SQL.

---

## 📋 Spécifications du Projet

### Objectifs
1. **Analyse lexicale** avec Flex - Tokenization des requêtes SQL
2. **Analyse syntaxique** avec Bison - Validation de la grammaire SQL
3. **Actions sémantiques** pour:
   - Calculer le nombre de champs à sélectionner
   - Détecter et signaler les erreurs à l'utilisateur
   - Générer une représentation JSON structurée

### Requêtes SQL Supportées
- **SELECT** - Sélection avec WHERE, ORDER BY, GROUP BY, HAVING, JOIN
- **INSERT** - Insertion de données
- **UPDATE** - Modification de données
- **DELETE** - Suppression de données
- **CREATE TABLE** - Création de tables
- **ALTER TABLE** - Modification de structure (ADD/DROP COLUMN)
- **DROP TABLE** - Suppression de tables

---

## 🏗️ Architecture

```
SQL Compass
├── Compilateur C (Flex/Bison)
│   ├── sql.l (Lexer Flex)
│   ├── sql.y (Parser Bison)
│   └── main.c (Orchestration)
├── Backend API (FastAPI)
│   ├── main.py (Serveur API)
│   └── app/
│       ├── compiler_c.py (Interface compilateur C)
│       ├── nl2sql.py (Traduction langage naturel → SQL)
│       └── assistant.py (Assistant intelligent)
├── Frontend Web
│   ├── static/index.html (Interface)
│   ├── static/styles.css (Styles)
│   └── static/app.js (Logique client)
└── Scripts
    ├── build.bat (Compilation Windows)
    └── build.sh (Compilation Linux/Mac)
```

### Composants Clés

**Backend (FastAPI)**
- `main.py` - Serveur principal exposant 3 endpoints API
- `app/compiler_c.py` - Interfaçage avec le compilateur C
- `app/nl2sql.py` - Conversion langage naturel → SQL
- `app/assistant.py` - Assistant intelligent avec réponses contextuelles

**Compilateur (Flex/Bison)**
- `compiler/sql.l` - Lexer: reconnaissance de tokens
- `compiler/sql.y` - Parser: validation grammaire SQL
- `compiler/main.c` - Programme principal générant JSON
- `compiler/build.bat` - Compilation Windows (MinGW)
- `compiler/build.sh` - Compilation Linux/Mac

**Frontend (Web)**
- Interface HTML5 moderne avec JavaScript
- Support audio/saisie vocale
- Communication AJAX avec backend

---

## 📦 Prérequis

### Pour le Compilateur Flex/Bison

**Windows (MinGW)**
```powershell
# Via Chocolatey (recommandé)
choco install mingw flex bison

# OU via Windows Package Manager
winget install mingw
winget install gnuwin32.flex
winget install gnuwin32.bison
```

**Linux/Debian**
```bash
sudo apt-get install -y build-essential flex bison gcc
```

**macOS**
```bash
brew install flex bison gcc
```

### Pour le Backend Python
- Python 3.13+
- Dépendances dans `requirements.txt`:
  - FastAPI
  - Uvicorn
  - Pydantic

---

## 🚀 Installation & Démarrage

### 1. Compiler le Compilateur C

```bash
# Windows
cd compiler
.\build.bat

# Linux/Mac
cd compiler
bash build.sh
```

Cela génère `sql_compiler.exe` (Windows) ou `sql_compiler` (Linux/Mac).

### 2. Configurer l'Environnement Python

```bash
# Créer l'environnement virtuel
python -m venv .venv

# Activer l'environnement
# Windows
.\.venv\Scripts\Activate.ps1
# Linux/Mac
source .venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

### 3. Démarrer le Serveur

```bash
# Depuis le répertoire racine
python main.py

# Le serveur écoute sur http://localhost:8000
# Interface web: http://localhost:8000
# Docs API: http://localhost:8000/docs
```

### 4. Tester les Requêtes

Via interface web (http://localhost:8000) ou API directement:

```bash
# Analyse SQL
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"query": "SELECT * FROM users WHERE age > 18;"}'

# Conversion langage naturel
curl -X POST http://localhost:8000/api/nl2sql \
  -H "Content-Type: application/json" \
  -d '{"text": "Affiche les utilisateurs de plus de 18 ans"}'

# Assistant intelligent
curl -X POST http://localhost:8000/api/assistant \
  -H "Content-Type: application/json" \
  -d '{"message": "Comment écrire une requête SELECT?"}'
```

---

## 📝 Exemples de Requêtes Supportées

### SELECT
```sql
SELECT * FROM users WHERE age > 18;
SELECT name, email FROM users WHERE age >= 21 ORDER BY name DESC;
SELECT DISTINCT country FROM customers;
SELECT COUNT(*) FROM orders;
SELECT user_id, SUM(amount) FROM sales GROUP BY user_id HAVING SUM(amount) > 1000;
SELECT u.name, o.id FROM users u 
  INNER JOIN orders o ON u.id = o.user_id 
  WHERE o.status = 'shipped';
```

### INSERT
```sql
INSERT INTO users (name, email, age) VALUES ('Alice', 'alice@mail.com', 25);
```

### UPDATE
```sql
UPDATE users SET status = 'active', updated_at = '2025-04-16' WHERE id = 10;
```

### DELETE
```sql
DELETE FROM users WHERE id = 7;
```

### CREATE TABLE
```sql
CREATE TABLE users (
    id INT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    created_at TIMESTAMP
);
```

### ALTER TABLE
```sql
ALTER TABLE users ADD COLUMN phone VARCHAR(20);
ALTER TABLE users DROP COLUMN legacy_field;
```

### DROP TABLE
```sql
DROP TABLE users;
```

---

## 🔍 Analyse d'Erreurs

Le compilateur détecte et rapporte:

**Erreurs Lexicales**
- Caractères non reconnus
- Strings mal fermées
- Nombres invalides

**Erreurs Syntaxiques**
- Mots-clés mal placés
- Parenthèses non équilibrées
- Ordre des clauses invalide

**Format de réponse JSON**
```json
{
  "ok": false,
  "statement_type": "SELECT",
  "errors": [
    {
      "type": "syntaxe",
      "position": {"ligne": 1, "colonne": 8},
      "message": "Mot-clé attendu"
    }
  ],
  "tokens": [...],
  "tables": [],
  "fields": 0,
  "suggestion": "Vérifiez la structure de la requête"
}
```

---

## 📂 Structure des Fichiers

```
proje4/
├── main.py                 # Serveur FastAPI principal
├── requirements.txt        # Dépendances Python
├── test_data.json          # Données de test
├── README.md               # Documentation (ce fichier)
├── app/
│   ├── __init__.py
│   ├── compiler_c.py       # Interface compilateur C
│   ├── nl2sql.py           # Traduction NL → SQL
│   └── assistant.py        # Assistant intelligent
├── compiler/
│   ├── sql.l               # Lexer Flex
│   ├── sql.y               # Parser Bison
│   ├── main.c              # Programme principal
│   ├── build.bat           # Build Windows
│   ├── build.sh            # Build Linux/Mac
│   └── README.md           # Documentation compilateur
├── scripts/
│   ├── start_sql_compass.ps1      # Script démarrage PowerShell
│   └── start_windows_mcp.ps1      # Script MCP
└── static/
    ├── index.html          # Interface web
    ├── styles.css          # Styles
    └── app.js              # Logique client
```

---

## 🛠️ API Endpoints

### POST /api/analyze
Analyse une requête SQL avec détection d'erreurs.

**Request:**
```json
{"query": "SELECT * FROM users;"}
```

**Response:**
```json
{
  "ok": true,
  "statement_type": "SELECT",
  "fields": 2,
  "tokens": ["SELECT", "*", "FROM", "users"],
  "tables": ["users"],
  "errors": []
}
```

### POST /api/nl2sql
Traduit du langage naturel vers SQL.

**Request:**
```json
{"text": "Affiche tous les utilisateurs"}
```

**Response:**
```json
{
  "ok": true,
  "sql": "SELECT * FROM users;",
  "confidence": 0.95
}
```

### POST /api/assistant
Obtient une réponse de l'assistant intelligent.

**Request:**
```json
{"message": "Comment créer une table?"}
```

**Response:**
```json
{
  "ok": true,
  "response": "Pour créer une table, utilisez CREATE TABLE..."
}
```

### GET /
Serve l'interface web.

---

## 🐛 Dépannage

| Problème | Solution |
|----------|----------|
| `sql_compiler.exe not found` | Compiler d'abord: `cd compiler && .\build.bat` |
| Port 8000 déjà utilisé | Modifier dans `main.py` ou arrêter le service occupant |
| Erreurs MinGW/Flex/Bison | Vérifier installation et variables PATH |
| Module imports manquants | `pip install -r requirements.txt` |

---

## 📄 Données de Test

Le fichier `test_data.json` contient des données de test pour valider le compilateur.

---

## 🤝 Contributions

Projet académique - Compilation 2025-2026

---

## 📜 Licence

Projet éducatif
