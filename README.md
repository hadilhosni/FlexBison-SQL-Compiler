# Compilateur SQL avec Flex/Bison

Ce répertoire contient le compilateur SQL complet écrit en **Flex** (analyse lexicale) et **Bison** (analyse syntaxique), conformément aux exigences du projet.

## Fichiers

- **sql.l**: Lexer Flex - reconnaît les mots-clés, identifiants, opérateurs, littéraux
- **sql.y**: Parser Bison - valide la grammaire SQL complète
- **main.c**: Programme principal - orchestrent la compilation et génèrent JSON
- **build.bat**: Script de compilation Windows (MinGW)
- **build.sh**: Script de compilation Linux/Mac

## Requêtes SQL Supportées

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

## Compilation

### Windows (avec MinGW)

#### 1. Installer MinGW et les outils

Via **Chocolatey** (recommandé):
```powershell
choco install mingw flex bison
```

Ou via **Windows Package Manager**:
```powershell
winget install mingw
winget install gnuwin32.flex
winget install gnuwin32.bison
```

Ou **manuellement**:
- Télécharger MinGW depuis http://www.mingw.org/
- Télécharger Flex depuis https://sourceforge.net/projects/gnuwin32/files/flex/
- Télécharger Bison depuis https://sourceforge.net/projects/gnuwin32/files/bison/
- Ajouter les dossiers `bin` au PATH Windows

#### 2. Compiler le projet

```powershell
cd compiler
.\build.bat
```

Cela génère `sql_compiler.exe`.

#### 3. Tester le compilateur

```powershell
.\sql_compiler.exe "SELECT * FROM users WHERE id = 1;"
.\sql_compiler.exe "INSERT INTO products (name, price) VALUES ('Laptop', 999.99);"
.\sql_compiler.exe "CREATE TABLE orders (id INT, user_id INT, amount FLOAT);"
```

### Linux/Mac

#### 1. Installer les dépendances

Ubuntu/Debian:
```bash
sudo apt-get update
sudo apt-get install -y build-essential flex bison
```

macOS (avec Homebrew):
```bash
brew install flex bison gcc
```

#### 2. Compiler

```bash
cd compiler
chmod +x build.sh
./build.sh
```

Cela génère l'exécutable `sql_compiler`.

#### 3. Tester

```bash
./sql_compiler "SELECT * FROM users;"
```

## Intégration avec FastAPI

Le compilateur C est appelé depuis `app/compiler_c.py`, qui:

1. Vérifie que l'exécutable existe
2. Exécute le compilateur avec la requête
3. Parse la sortie JSON
4. Enrichit avec des checks sémantiques Python supplémentaires
5. Retourne un résultat unifié au frontend

Le backend FastAPI reste indépendant de l'implémentation du compilateur.

## Structure des fichiers générés

Après compilation (`build.bat` ou `build.sh`):

```
compiler/
├── lex.yy.c          (Lexer généré par Flex)
├── sql.tab.c         (Parser généré par Bison)
├── sql.tab.h         (Déclarations parser)
├── sql_compiler.exe  (Exécutable Windows) ou
├── sql_compiler      (Exécutable Linux/Mac)
```

**Note**: Les fichiers `lex.yy.c` et `sql.tab.c\*` sont générés automatiquement et ne doivent pas être commités.

## Améliorations futures

- Support des sous-requêtes (`SELECT ... WHERE id IN (SELECT ...)`)
- Fonctions agrégées avancées (`STDDEV`, `VARIANCE`)
- Window functions (`ROW_NUMBER()`, `RANK()`)
- CTE (Common Table Expressions)
- Transactions (`BEGIN`, `COMMIT`, `ROLLBACK`)
- Index (`CREATE INDEX`)
- Views (`CREATE VIEW`)

## Troubleshooting

### "flex: not found"
**Solution**: Installez Flex (voir section Compilation).

### "bison: not found"
**Solution**: Installez Bison (voir section Compilation).

### "gcc: not found"
**Solution**: Installez MinGW ou GCC (voir section Compilation).

### Erreur de compilation
Assurez-vous que les fichiers `sql.l`, `sql.y`, et `main.c` sont dans le même répertoire.

### Le compilateur ne reconnaît pas certaines requêtes
Vérifiez la grammaire SQL dans `sql.y`. Les requêtes très complexes peuvent nécessiter un support additionnel.

## Références

- [Flex Manual](https://westes.github.io/flex/manual/)
- [Bison Manual](https://www.gnu.org/software/bison/manual/)
- [MinGW Documentation](http://www.mingw.org/wiki/Getting_Started)


# 1. Compiler Flex/Bison
cd compiler
.\build.bat
cd ..

# 2. Lancer le serveur
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload

# 3. Accès: http://127.0.0.1:8000
