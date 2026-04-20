# Références et Principes de Conception - SQL Compass

## 1. PRINCIPES ARCHITECTURAUX

### 1.1 Architecture Client-Serveur
- **Frontend**: Vanilla JavaScript (pas de framework lourd)
- **Backend**: FastAPI (Python - légèreté + performance)
- **Communication**: HTTP/REST via JSON
- **Avantage**: Séparation complète des préoccupations, frontend statique, backend modulaire

### 1.2 Pipeline de Traitement SQL à Trois Phases
```
Entrée (texte SQL) → Analyse Lexicale → Analyse Syntaxique → Analyse Sémantique → Résultat
```
- Phase 1: Tokenization (lexical analysis)
- Phase 2: Validation syntaxique (grammaire SQL)
- Phase 3: Analyse sémantique (colonnes, tables, opérations)
- **Rationale**: Respecte les principes de compilation standard (inspiré des compilateurs C/Yacc)

### 1.3 Modularité et Responsabilité Unique
- `compiler_c.py`: Logique SQL uniquement (analyse, validation, génération d'erreurs)
- `nl2sql.py`: Traduction langage naturel → SQL
- `assistant.py`: Génération de réponses conversationnelles
- `main.py`: Orchestration des endpoints
- **Avantage**: Chaque module indépendant, testable, maintenable

---

## 2. TECHNOLOGIES EMPLOYÉES

### 2.1 Backend - Python
- **Framework**: FastAPI
  - Raison: Haute performance, async support, documentation auto (Swagger)
  - Léger comparé à Django
  - Parfait pour API REST simple

- **Parsing SQL**: Regex + State Machine
  - Raison: Contrôle fin sur le parsing
  - Adaptable aux besoins spécifiques
  - Pas de dépendance à une library SQL complexe

### 2.2 Frontend - Vanilla JavaScript
- **Pas de framework**: Réduction de dépendances
- **Web Speech API**: Reconnaissance vocale navigateur (chrome, firefox, edge)
- **Fetch API**: Communication HTTP asynchrone
- **DOM Manipulation**: Mise à jour UI dynamique
- **Avantage**: Performance, pas de build step, léger

### 2.3 Styles - CSS3
- **Layout**: CSS Grid + Flexbox (modern, responsive)
- **Variables CSS**: Cohérence de couleurs/espacements
- **Sans dépendances**: Maintenance facile

---

## 3. PATTERNS ET BONNES PRATIQUES

### 3.1 Pattern: Tokenization + Validation
```
SQL Input → Tokenize (split into tokens)
          → Validate (check grammar rules)
          → Extract (tables, columns, conditions)
          → Generate Analysis
```
- **Source d'inspiration**: Compilateurs standard (Dragon Book)
- **Application**: Fichier `compiler_c.py` lines 100-300

### 3.2 Pattern: Synonyms + Resolution
```
User Input (French) → Normalize → Resolve Synonyms → Standard Form
```
- **Exemple**: "utilisateurs" → "users" (TABLE_SYNONYMS)
- **Exemple**: "prénom" → "name" (COLUMN_SYNONYMS)
- **Avantage**: Flexibilité naturelle du langage

### 3.3 Pattern: Error Detection + Suggestions
```
Analyze Query → Detect Error → Generate Corrected Variant → Return Both
```
- **Exemple**: "FROM users age >= 18" → Error "Token invalide après FROM"
              → Suggestion "FROM users WHERE age >= 18"
- **UX Benefit**: L'utilisateur peut copier la suggestion directement

### 3.4 Pattern: API Response Standardization
```json
{
  "ok": boolean,
  "sql": "SELECT ...",
  "field_names": ["col1", "col2"],
  "operation": "SELECT|INSERT|UPDATE|DELETE",
  "operation_details": {...},
  "errors": [...],
  "suggestions": [...]
}
```
- **Raison**: Format unifié facile à traiter côté frontend
- **Extensible**: Peut ajouter des champs sans casser les clients

---

## 4. DÉCISIONS TECHNIQUES CLÉS

### 4.1 Pourquoi Regex pour SQL Parsing?
**Pro:**
- Contrôle fin, pas de black-box
- Adaptable aux cas spécifiques (contraintes du projet)
- Léger, performant
- Pas de dépendances

**Con:**
- Peut être fragile sur edge cases
- Nécessite maintenance

**Alternative rejetée**: sqlparse library
- Raison: Overkill pour besoin simple, moins contrôlable

### 4.2 Pourquoi 3 Phases de Analyse?
**Inspiration**: Phase de compilation standard
1. **Lexical**: Tokenization → détecte structure basique
2. **Syntactic**: Grammaire → valide structure SQL
3. **Semantic**: Type checking + resolution → valide logique

**Avantage**: Chaque phase fait 1 chose bien → erreurs claires

### 4.3 Pourquoi Vanilla JS (pas React/Vue)?
**Contexte**: Projet académique, UI simple
- Pas besoin de state management complexe
- Pas de build step = déploiement facile
- Légèreté maximale
- Compréhension facile pour maintenance

### 4.4 Pourquoi Web Speech API?
**Raison**: 
- Support natif navigateurs modernes
- Pas de serveur tiers
- Privé (traitement client-side)
- Gratuit

---

## 5. FLUX DE DONNÉES DÉTAILLÉ

### 5.1 Flux: Analyse SQL
```
Browser (User Input)
  ↓
JavaScript fetch() → POST /api/analyze
  ↓
FastAPI endpoint
  ↓
compiler_c.analyze_sql()
  ├→ Tokenize (lexical)
  ├→ Validate (syntactic)
  └→ Extract semantic info
  ↓
JSON Response (field_names, operations, errors, suggestions)
  ↓
JavaScript DOM Update
  ↓
Browser Display
```

### 5.2 Flux: Traduction NL→SQL
```
Browser (French text input)
  ↓
JavaScript fetch() → POST /api/nl2sql
  ↓
FastAPI endpoint
  ↓
translate_natural_language()
  ├→ Normalize input
  ├→ Detect action (SELECT/INSERT/UPDATE/DELETE)
  ├→ Resolve table synonyms
  ├→ Resolve column synonyms
  ├→ Extract WHERE conditions
  └→ Build SQL
  ↓
JSON Response {ok, sql, message}
  ↓
JavaScript Display
```

### 5.3 Flux: Reconnaissance Vocale
```
Browser (Microphone)
  ↓
Web Speech API Recognition
  ├→ Listen to audio
  ├→ Convert speech → text
  └→ Return transcript
  ↓
JavaScript sends transcript → /api/nl2sql (or /api/analyze)
  ↓
Rest comme flux NL→SQL
```

---

## 6. CONVENTIONS DE CODE

### 6.1 Nomenclature
- **Python functions**: `snake_case` (analyse_sql)
- **Python classes**: `PascalCase` (SQLAnalyzer)
- **JavaScript functions**: `camelCase` (analyzeSQL)
- **Constants**: `UPPER_SNAKE_CASE` (KNOWN_TABLES)
- **Dictionaries/Objects**: Clés françaises dans API (pour cohérence UI)

### 6.2 Type Hints
- **Python**: Utilise `type: dict[str, Any]` (Python 3.9+)
- **JavaScript**: Pas de types (vanilla), mais commentaires JSDoc si nécessaire

### 6.3 Gestion d'Erreurs
- **Backend**: Try/catch avec messages francophones
- **Frontend**: try/catch + affichage utilisateur-friendly
- **Convention**: Tous les messages en français pour cohérence

### 6.4 Documentation
- **Python**: Docstrings sur chaque fonction
- **JavaScript**: Commentaires pour logique complexe
- **Fichiers config**: README.md exhaustif

---

## 7. OPTIMISATIONS APPLIQUÉES

### 7.1 Performance Backend
- FastAPI (async possible, mais pas utilisé ici car peu de I/O)
- Regex compilées (performance parsing)
- Pas d'appels DB (analyse en-mémoire)

### 7.2 Performance Frontend
- Pas de framework lourd
- Pas de bundle complexity
- Direct DOM updates (pas de VDOM)
- CSS Grid plutôt que position absolute (GPU acceleration)

### 7.3 Sécurité
- ✅ Pas d'injection SQL (parsing, pas d'exécution)
- ✅ CORS enabled (simple FastAPI setting)
- ✅ Input validation (longueur, caractères)
- ⚠️ Note: Pour production, ajouter rate limiting

---

## 8. DÉFIS RENCONTRÉS & SOLUTIONS

### 8.1 Défi: Traduction Français → SQL
**Problème**: Langage naturel = ambiguïté massive
- "Affiche les utilisateurs" → SELECT * FROM users?
- "où les users age > 18" → WHERE age > 18?
- Variations infinies de phrasing

**Tentatives**:
1. Regex patterns simples → Trop rigide ❌
2. Regex améliorés avec synonymes → Mieux mais limité 🟡
3. Solution vraie: Intégration LLM (Claude/GPT) ✅

**Apprentissage**: Les regex ne suffisent jamais pour NLP sérieux.

### 8.2 Défi: Détection d'Erreurs SQL
**Problème**: Identifier quoi est invalide
- Quels sont les erreurs pertinentes?
- Comment les expliquer?
- Comment générer des suggestions?

**Solution appliquée**:
- Liste d'erreurs commune (tokens invalides, tables manquantes)
- Pattern matching pour chaque erreur
- Template de suggestion générique

### 8.3 Défi: Affichage des Résultats
**Problème**: Trop d'info → confusion utilisateur
- Field names vides?
- Operation details manquants?
- Ordre d'affichage?

**Solution**: 
- Restructurer pour info importante d'abord
- Afficher seulement ce qui est utile
- Utiliser visuels (✓ Toutes colonnes, ⚠️ Suppression)

---

## 9. EXTENSIBILITÉ FUTURE

### 9.1 Ajouter Support de Autres Langages
```python
# Créer nl2sql_english.py, nl2sql_spanish.py
# Changer main.py pour router par langue
@app.post("/api/nl2sql/{language}")
def api_nl2sql_lang(language: str, payload: dict):
    if language == "en":
        return translate_english(payload["text"])
    elif language == "es":
        return translate_spanish(payload["text"])
```

### 9.2 Ajouter Support de Autres Dialectes SQL
```python
# compiler_c.py cible MySQL
# Créer compiler_postgresql.py, compiler_sqlite.py
# Router en main.py
```

### 9.3 Intégrer Vrai LLM
```python
# Remplacer translate_natural_language() avec:
def translate_natural_language_llm(text: str):
    prompt = f"Traduis ce français en SQL: {text}"
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    return parse_response(response)
```

### 9.4 Ajouter Exécution Réelle des Queries
```python
import sqlite3
@app.post("/api/execute")
def execute_query(payload: dict):
    sql = payload["sql"]
    # Valider d'abord
    result = analyze_sql(sql)
    if result["errors"]:
        return {"error": "SQL invalide"}
    # Exécuter sur DB
    conn = sqlite3.connect("data.db")
    rows = conn.execute(sql).fetchall()
    return {"rows": rows}
```

---

## 10. BONNES PRATIQUES SUIVIES

✅ **DRY (Don't Repeat Yourself)**
- TABLE_SYNONYMS centralisé (une source de vérité)
- _resolve_table() fonction unique

✅ **KISS (Keep It Simple, Stupid)**
- Pas d'over-engineering
- Chaque composant fait 1 chose

✅ **SOLID**
- Single Responsibility: compiler_c.py = analyse, nl2sql.py = traduction
- Open/Closed: Facile ajouter patterns sans modifier logique core
- Dependency Injection: Functions prennent params au lieu de globals

✅ **Testing**
- Patterns testés manuellement
- API endpoints documentés (Swagger auto FastAPI)

✅ **Documentation**
- Docstrings Python complets
- README.md exhaustif
- Code commenté pour sections complexes

---

## 11. RESSOURCES & INSPIRATIONS OFFICIELLES

### 11.1 Frameworks Backend

#### FastAPI
- **Site Officiel**: https://fastapi.tiangolo.com/
- **Documentation**: https://fastapi.tiangolo.com/tutorial/
- **GitHub**: https://github.com/tiangolo/fastapi
- **PyPI**: https://pypi.org/project/fastapi/
- **Concepts clés utilisés**:
  - Request/Response models
  - JSON serialization
  - CORS configuration
  - Automatic API documentation (Swagger UI)
- **Version recommandée**: 0.95.0+

#### Uvicorn (ASGI Server)
- **Site Officiel**: https://www.uvicorn.org/
- **GitHub**: https://github.com/encode/uvicorn
- **PyPI**: https://pypi.org/project/uvicorn/
- **Documentation**: https://www.uvicorn.org/deployment/
- **Rôle**: Serveur ASGI pour exécuter FastAPI

#### Pydantic (Data Validation)
- **Site Officiel**: https://docs.pydantic.dev/
- **GitHub**: https://github.com/pydantic/pydantic
- **PyPI**: https://pypi.org/project/pydantic/
- **Utilisation**: Type hints et validation (implicite via FastAPI)

---

### 11.2 Frontend - Web Standards

#### Web Speech API (Reconnaissance Vocale)
- **MDN Documentation**: https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API
- **Specification**: https://wicg.github.io/speech-api/
- **Navigateurs supportés**: Chrome, Edge, Firefox, Safari
- **Exemple MDN**: https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API/Using_the_Web_Speech_API

#### Fetch API (HTTP Requests)
- **MDN Fetch API**: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API
- **MDN Using Fetch**: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch
- **Specification**: https://fetch.spec.whatwg.org/

#### DOM API (Document Object Model)
- **MDN Introduction**: https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model
- **MDN Document**: https://developer.mozilla.org/en-US/docs/Web/API/Document
- **MDN Element**: https://developer.mozilla.org/en-US/docs/Web/API/Element

#### CSS Grid & Flexbox
- **MDN CSS Grid**: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Grid_Layout
- **MDN Flexbox**: https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_Flexible_Box_Layout
- **MDN Layout**: https://developer.mozilla.org/en-US/docs/Learn/CSS/CSS_layout
- **CSS-Tricks Guide**: https://css-tricks.com/snippets/css/a-guide-to-flexbox/
- **CSS-Tricks Grid**: https://css-tricks.com/snippets/css/complete-guide-grid/

#### JSON (Data Format)
- **Spec Officielle**: https://www.json.org/
- **MDN JSON**: https://developer.mozilla.org/en-US/docs/Learn/JavaScript/Objects/JSON
- **RFC 8259**: https://tools.ietf.org/html/rfc8259

---

### 11.3 Langages de Programmation

#### Python
- **Site Officiel**: https://www.python.org/
- **Documentation**: https://docs.python.org/3/
- **Version utilisée**: 3.9+
- **Python Enhancement Proposals (PEPs)**:
  - PEP 484: Type Hints (https://www.python.org/dev/peps/pep-0484/)
  - PEP 8: Style Guide (https://www.python.org/dev/peps/pep-0008/)
  - PEP 3107: Function Annotations (https://www.python.org/dev/peps/pep-3107/)

#### JavaScript (ECMAScript)
- **MDN JavaScript**: https://developer.mozilla.org/en-US/docs/Web/JavaScript
- **ECMAScript Spec**: https://tc39.es/ecma262/
- **Version utilisée**: ES6+ (2015+)
- **Concepts utilisés**:
  - Async/Await: https://developer.mozilla.org/en-US/docs/Learn/JavaScript/Asynchronous/Promises
  - Arrow Functions: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Functions/Arrow_functions
  - Template Literals: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Template_literals

#### CSS (Cascading Style Sheets)
- **MDN CSS**: https://developer.mozilla.org/en-US/docs/Web/CSS
- **CSS Specification**: https://www.w3.org/Style/CSS/
- **CSS3 Standard**: https://www.w3.org/TR/css-2023/

---

### 11.4 Bases de Données & SQL

#### SQL Standard
- **ISO/IEC 9075**: https://www.iso.org/standard/63555.html
- **SQL Reference**: https://en.wikipedia.org/wiki/SQL
- **W3Schools SQL Tutorial**: https://www.w3schools.com/sql/

#### MySQL (Dialect utilisé)
- **Site Officiel**: https://www.mysql.com/
- **Documentation**: https://dev.mysql.com/doc/
- **MySQL Reference Manual**: https://dev.mysql.com/doc/refman/8.0/en/
- **Syntax**: https://dev.mysql.com/doc/refman/8.0/en/sql-statements.html

#### SQLite (Alternative légère)
- **Site Officiel**: https://www.sqlite.org/
- **Documentation**: https://www.sqlite.org/docs.html
- **Syntax**: https://www.sqlite.org/lang.html

---

### 11.5 Compilateurs & Parsing (Théorie)

#### Dragon Book (Référence académique)
- **Titre complet**: "Compilers: Principles, Techniques, and Tools"
- **Auteurs**: Aho, Lam, Sethi, Ullman
- **Édition**: 2nd Edition (2006)
- **ISBN**: 978-0321486813
- **Concepts couverts**:
  - Lexical Analysis (Phase 1)
  - Syntax Analysis (Phase 2)
  - Semantic Analysis (Phase 3)
  - Code Generation & Optimization

#### Yacc & Lex (Outils Unix classiques)
- **GNU Bison (Yacc moderne)**: https://www.gnu.org/software/bison/
- **GNU Flex (Lex moderne)**: https://github.com/westes/flex
- **Documentation Yacc/Bison**: https://www.gnu.org/software/bison/manual/
- **Documentation Lex/Flex**: https://westes.github.io/flex/manual/

#### Regular Expressions
- **MDN Regex**: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Regular_Expressions
- **Python re module**: https://docs.python.org/3/library/re.html
- **Regex101 (Tester)**: https://regex101.com/
- **Regular Expression Syntax**: https://www.regular-expressions.info/

---

### 11.6 Architecture & Design Patterns

#### SOLID Principles
- **Wikipedia**: https://en.wikipedia.org/wiki/SOLID
- **Martin Fowler**: https://martinfowler.com/design/principles.html
- **Clean Architecture**: https://www.oreilly.com/library/view/clean-architecture/9780134494272/

#### Microservices Architecture
- **Martin Fowler Microservices**: https://martinfowler.com/articles/microservices.html
- **Microservices Patterns**: https://microservices.io/patterns/index.html

#### REST API Design
- **RESTful Web Services**: https://www.oreilly.com/library/view/restful-web-services/9780596529260/
- **REST API Best Practices**: https://restfulapi.net/
- **HTTP Specification**: https://tools.ietf.org/html/rfc7231

---

### 11.7 Tools & Services

#### Git & Version Control
- **Git Official**: https://git-scm.com/
- **Git Documentation**: https://git-scm.com/doc
- **GitHub**: https://github.com/

#### VS Code
- **Site Officiel**: https://code.visualstudio.com/
- **Documentation**: https://code.visualstudio.com/docs
- **Extensions**: https://marketplace.visualstudio.com/

#### Python Package Management
- **pip Documentation**: https://pip.pypa.io/en/stable/
- **PyPI (Python Package Index)**: https://pypi.org/
- **setuptools**: https://setuptools.pypa.io/

#### npm (Node Package Manager - pour outils frontend optionnels)
- **npm Official**: https://www.npmjs.com/
- **npm Documentation**: https://docs.npmjs.com/
- **npm CLI**: https://docs.npmjs.com/cli/v8/commands/npm

---

### 11.8 Sécurité & Best Practices

#### OWASP (Open Web Application Security Project)
- **Site**: https://owasp.org/
- **Top 10**: https://owasp.org/www-project-top-ten/
- **SQL Injection**: https://owasp.org/www-community/attacks/SQL_Injection
- **Web Security Testing**: https://owasp.org/www-project-web-security-testing-guide/

#### CORS (Cross-Origin Resource Sharing)
- **MDN CORS**: https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS
- **Specification**: https://fetch.spec.whatwg.org/#cors-protocol
- **FastAPI CORS**: https://fastapi.tiangolo.com/tutorial/cors/

#### Input Validation
- **OWASP Input Validation**: https://owasp.org/www-community/attacks/xss/#context-2-html-attribute-values
- **Pydantic Validation**: https://docs.pydantic.dev/latest/concepts/validators/

---

### 11.9 Documentation & Standards

#### Markdown (Documentation)
- **Markdown Guide**: https://www.markdownguide.org/
- **CommonMark**: https://spec.commonmark.org/
- **GitHub Flavored Markdown**: https://github.github.com/gfm/

#### HTTP Methods & Status Codes
- **MDN HTTP Methods**: https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods
- **MDN HTTP Status**: https://developer.mozilla.org/en-US/docs/Web/HTTP/Status
- **RFC 7231 (HTTP Semantics)**: https://tools.ietf.org/html/rfc7231

#### OpenAPI / Swagger
- **OpenAPI Specification**: https://spec.openapis.org/
- **Swagger UI**: https://swagger.io/tools/swagger-ui/
- **FastAPI Auto-docs**: https://fastapi.tiangolo.com/features/#automatic-interactive-api-documentation

---

### 11.10 Performance & Optimization

#### Web Performance
- **MDN Performance**: https://developer.mozilla.org/en-US/docs/Web/Performance
- **Google PageSpeed Insights**: https://pagespeed.web.dev/
- **Web Vitals**: https://web.dev/vitals/

#### Python Performance
- **Python Profiling**: https://docs.python.org/3/library/profile.html
- **Python Performance Tips**: https://wiki.python.org/moin/PythonSpeed/PerformanceTips

#### Regex Performance
- **Regex Performance Tips**: https://www.regular-expressions.info/performance.html
- **Python re Performance**: https://docs.python.org/3/library/re.html#performance

---

### 11.11 UX/UI Design

#### Accessibility (A11y)
- **Web Accessibility**: https://www.w3.org/WAI/
- **WCAG Guidelines**: https://www.w3.org/WAI/WCAG21/quickref/
- **MDN Accessibility**: https://developer.mozilla.org/en-US/docs/Web/Accessibility

#### User Experience
- **Nielsen Norman Group**: https://www.nngroup.com/
- **Usability.gov**: https://www.usability.gov/
- **Design of Everyday Things**: https://mitpress.mit.edu/9780262525671/the-design-of-everyday-things/

---

### 11.12 AI/LLM Integration (Future)

#### OpenAI (ChatGPT)
- **Official Site**: https://openai.com/
- **API Documentation**: https://platform.openai.com/docs/api-reference
- **API Examples**: https://platform.openai.com/examples
- **Python SDK**: https://github.com/openai/openai-python

#### Anthropic (Claude)
- **Official Site**: https://www.anthropic.com/
- **Claude API**: https://console.anthropic.com/
- **API Documentation**: https://docs.anthropic.com/
- **Python SDK**: https://github.com/anthropics/anthropic-sdk-python

#### Google Gemini
- **Official Site**: https://deepmind.google/technologies/gemini/
- **API Documentation**: https://ai.google.dev/docs
- **Python SDK**: https://github.com/google-generativeai/google-generativeai-python

#### Hugging Face
- **Official Site**: https://huggingface.co/
- **Model Hub**: https://huggingface.co/models
- **Transformers Library**: https://huggingface.co/docs/transformers/
- **Inference API**: https://huggingface.co/docs/hub/models-inference

#### Ollama (Local LLM)
- **Official Site**: https://ollama.com/
- **GitHub**: https://github.com/ollama/ollama
- **Models**: https://ollama.com/library
- **Documentation**: https://github.com/ollama/ollama/blob/main/README.md

---

### 11.13 Compilation & Compiler Project

#### Lex & Yacc Tutoriels
- **Lex & Yacc Primer**: https://dinosaur.compilertools.net/
- **Yacc Tutorial**: https://www.gnu.org/software/bison/manual/bison.html#Concepts
- **Flex & Bison Manual**: https://www.gnu.org/software/bison/manual/

#### SQL Compiler Examples
- **SQLite Source Code**: https://www.sqlite.org/src/file
- **PostgreSQL Parser**: https://github.com/postgres/postgres/tree/master/src/backend/parser
- **MySQL Parser**: https://github.com/mysql/mysql-server/tree/8.0/sql/parser

---

### 11.14 Théorie & Concepts

#### Compilation & Théorie des Langages
- **Dragon Book** (référence)
- **Engineering a Compiler**: https://www.elsevier.com/books/engineering-a-compiler/cooper/978-0-12-818914-5
- **Types and Programming Languages**: https://mitpress.mit.edu/9780262162098/types-and-programming-languages/

#### Théorie des Automates
- **Introduction to Theory of Computation**: https://www.cengage.com/c/introduction-to-theory-of-computation-3e-sipser/9781133187790/
- **Finite Automata**: https://en.wikipedia.org/wiki/Finite_automaton

#### Langage SQL Théorie
- **SQL Standards (ISO)**: https://www.iso.org/standard/63555.html
- **Relational Database Concepts**: https://en.wikipedia.org/wiki/Relational_database
- **Database Design**: https://en.wikipedia.org/wiki/Database_design

---

### 11.15 Communautés & Support

#### Python Community
- **Python.org Community**: https://www.python.org/community/
- **Stack Overflow (Python)**: https://stackoverflow.com/questions/tagged/python
- **r/learnprogramming**: https://www.reddit.com/r/learnprogramming/

#### Web Development
- **MDN Web Docs**: https://developer.mozilla.org/
- **Stack Overflow (JavaScript)**: https://stackoverflow.com/questions/tagged/javascript
- **CSS-Tricks**: https://css-tricks.com/

#### FastAPI Community
- **FastAPI GitHub Discussions**: https://github.com/tiangolo/fastapi/discussions
- **Stack Overflow (FastAPI)**: https://stackoverflow.com/questions/tagged/fastapi

---

### 11.16 Ressources Éducatives

#### Coursera (Gratuit + Premium)
- **Compiler Design**: https://www.coursera.org/learn/compilers
- **Web Development**: https://www.coursera.org/learn/web-development

#### Udemy (Payant)
- **Complete Python Course**: https://www.udemy.com/course/complete-python-bootcamp/
- **Web Development Bootcamp**: https://www.udemy.com/course/the-complete-web-development-bootcamp/

#### MIT OpenCourseWare (Gratuit)
- **Compilation (6.035)**: https://ocw.mit.edu/courses/electrical-engineering-and-computer-science/6-035-computer-language-engineering-spring-2010/
- **Advanced Data Structures (6.897)**: https://ocw.mit.edu/courses/6-897-advanced-data-structures-spring-2003/

#### edX (Gratuit + Premium)
- **Compiler Design**: https://www.edx.org/course/compiler-design
- **Python for Data Science**: https://www.edx.org/course/python-for-data-science-2

---

## 12. STATUT DU PROJET

### Complété ✅
- ✅ Analyse lexical SQL (tokenization)
- ✅ Validation syntaxique (grammaire de base)
- ✅ Extraction sémantique (tables, colonnes, conditions)
- ✅ Détection d'erreurs SQL courants
- ✅ Suggestions de corrections
- ✅ UI double-panel (SQL analysis + NL translation)
- ✅ Microphone support (Web Speech API)
- ✅ Affichage formaté des résultats

### En Développement 🟡
- 🟡 Traduction NL→SQL (système regex actuel limité)
  - → **Solution**: Intégrer vrai LLM (Claude/GPT)
  - → **Blocker**: Besoin clé API

### Non-Inclus ❌
- ❌ Exécution réelle des queries (sandbox seulement)
- ❌ Authentification utilisateur
- ❌ Persistence (stockage requêtes)
- ❌ Support multi-utilisateur
- ❌ Rate limiting

---

## 13. CONCLUSION

**Architecture**: Simple, modulaire, maintenable
**Stack**: Python (backend) + JavaScript Vanilla (frontend)
**Inspiration**: Principes de compilation + UX moderne
**Prochaines étapes**: LLM integration for NL→SQL

---

*Document généré comme référence architecturale du projet SQL Compass.*
*Date: Avril 2026*
