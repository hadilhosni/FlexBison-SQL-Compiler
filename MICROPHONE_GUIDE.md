# 🎤 Guide Complet du Microphone

## État du serveur ✅
Le serveur FastAPI est en cours d'exécution sur: **http://localhost:8000**

## Pages de test

### 1️⃣ **Page Principale** (Application complète)
- URL: http://localhost:8000
- Boutons microphone pour SQL et Français

### 2️⃣ **Test Simple** (Diagnostic rapide)
- URL: http://localhost:8000/static/test_mic.html
- Interface de test minimaliste

### 3️⃣ **Diagnostic Complet** (Pour déboguer)
- URL: http://localhost:8000/static/diagnostic.html
- Vérifie navigateur, API, microphone, etc.

---

## ✅ Avant de commencer

### Étape 1: Permissions du navigateur
**Chrome/Edge:**
1. Ouvrez http://localhost:8000
2. Cliquez sur l'icône 🔒 (cadenas) dans la barre d'adresse
3. Trouvez "Microphone"
4. Sélectionnez "Autoriser"
5. Actualisez la page

**Safari (Mac):**
1. Système → Confidentialité et sécurité → Microphone
2. Ajoutez Safari à la liste

### Étape 2: Vérifiez le navigateur
Les navigateurs supportés:
- ✅ Chrome (recommandé)
- ✅ Edge (Chromium)
- ✅ Safari (Mac/iOS)
- ✅ Firefox (version récente)
- ❌ Internet Explorer (non supporté)

### Étape 3: Testez le microphone système
Avant de tester dans le navigateur:
1. Ouvrez les Paramètres → Son
2. Testez que le microphone fonctionne
3. Vérifiez les niveaux d'entrée audio

---

## 🔍 Déboguer le problème

### Méthode 1: Page de diagnostic (RECOMMANDÉE)
1. Ouvrez http://localhost:8000/static/diagnostic.html
2. Lisez les résultats des vérifications (✓/✗)
3. Cliquez sur "Test Français" 
4. Regardez les logs en bas

### Méthode 2: Console du navigateur
1. Ouvrez http://localhost:8000
2. Appuyez sur **F12** pour ouvrir la console
3. Cliquez sur le bouton "Micro"
4. Regardez les messages (les lignes commencent par 🚀, ✅, ❌, 🎤, etc.)

### Erreurs courantes et solutions

| Erreur | Cause | Solution |
|--------|-------|----------|
| "Microphone non supporté par ce navigateur" | Navigateur ancien ou non supporté | Utilisez Chrome, Edge ou Safari |
| "Accès microphone refusé" | Permissions non accordées | Autorisez le microphone dans les paramètres |
| "Aucune parole détectée" | Microphone trop silencieux | Parlez plus fort ou plus près |
| "Microphone non trouvé" | Microphone non connecté ou désactivé | Vérifiez le matériel |
| "Erreur réseau" | Connexion Internet instable | Vérifiez la connexion |

---

## 📝 Informations techniques

### Variables Python modifiées (French fix)
- `app/nl2sql.py`: Support UTF-8, gestion accents français
- `app/compiler_c.py`: Meilleure détection des types SQL

### Fichiers JavaScript
- `static/app.js`: Reconnaissance vocale avec logs détaillés
- `static/test_mic.html`: Page de test simple
- `static/diagnostic.html`: Diagnostic complet du système

### API Endpoints
- `POST /api/analyze`: Analyse SQL
- `POST /api/nl2sql`: Traduction Français → SQL
- `POST /api/assistant`: Assistant IA

---

## 💡 Conseils

1. **Rechargez la page** après autoriser le microphone
2. **Utilisez une connexion Internet stable** (réseau local OK)
3. **Parlez clairement** en français ou anglais
4. **Attendez que la page se charge complètement** avant de cliquer sur Micro
5. **Testez d'abord** sur la page de diagnostic

---

## 📞 Support

Si le problème persiste:
1. Testez sur http://localhost:8000/static/diagnostic.html
2. Vérifiez les logs dans la Console (F12)
3. Vérifiez que le serveur est lancé (http://localhost:8000 doit charger)

Serveur actuellement actif sur le port **8000** ✅
