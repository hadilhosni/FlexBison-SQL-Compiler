// ========== SQL ANALYSIS SECTION ==========
console.log("🚀 Script app.js chargé");
const sqlInput = document.getElementById("sqlInput");
const analysisOutput = document.getElementById("analysisOutput");
const tokenOutput = document.getElementById("tokenOutput");
const statTokens = document.getElementById("statTokens");
const statErrors = document.getElementById("statErrors");
const statState = document.getElementById("statState");
const nlInput = document.getElementById("nlInput");
const translateBtn = document.getElementById("translateBtn");
const translationOutput = document.getElementById("translationOutput");

console.log("✅ Éléments HTML trouvés:", {
  sqlInput: !!sqlInput,
  analysisOutput: !!analysisOutput,
  tokenOutput: !!tokenOutput,
  statTokens: !!statTokens,
  statErrors: !!statErrors,
  statState: !!statState
});

const setStatus = (label, type = "default") => {
  statState.textContent = label;
  statState.style.color = type === "error" ? "#ff6d7a" : type === "success" ? "#48d2c2" : "#e9f1ff";
};

// Formatage de sortie d'analyse
const formatAnalysisOutput = (data) => {
  let html = '<div class="analysis-formatted">';
  
  // Bannière de statut
  const statusIcon = data.validated ? '✓' : '✗';
  const statusClass = data.validated ? 'status-ok' : 'status-error';
  html += `<div class="status-banner ${statusClass}">
    <strong>${statusIcon} ${data.typeLabel}</strong>
    <p>${data.description}</p>
  </div>`;
  
  // Tables
  if (data.tables && data.tables.length > 0) {
    html += `<div class="section">
      <h4>📁 Table(s) impliquée(s)</h4>
      <div class="table-list">`;
    data.tables.forEach(t => {
      html += `<span class="tag">${t}</span>`;
    });
    html += `</div></div>`;
  }
  
  // Afficher les informations selon le type de requête
  const opDetails = data.operation_details || {};
  
  if (data.statementType === "SELECT" && data.field_names && data.field_names.length > 0) {
    // Cas spécial pour *: afficher comme "Toutes les colonnes"
    if (data.field_names.length === 1 && data.field_names[0] === "*") {
      html += `<div class="section">
        <h4>📌 Colonnes sélectionnées</h4>
        <div class="table-list">
          <span class="tag" style="background-color: #4a90e2; color: white; font-weight: 600;">✓ Toutes les colonnes</span>
        </div>
      </div>`;
    } else {
      html += `<div class="section">
        <h4>📌 Colonnes sélectionnées (${data.field_names.length})</h4>
        <div class="table-list">`;
      data.field_names.forEach(field => {
        html += `<span class="tag">${field}</span>`;
      });
      html += `</div></div>`;
    }
  } else if (data.statementType === "INSERT" && opDetails.columns) {
    html += `<div class="section">
      <h4>📝 Insertion dans <code>${opDetails.table}</code></h4>
      <div style="margin: 10px 0;">
        <p style="margin: 5px 0;"><strong>Colonnes (${opDetails.columns.length}):</strong> ${opDetails.columns.join(", ")}</p>
        <p style="margin: 5px 0;"><strong>Valeurs:</strong> ${opDetails.values.join(", ")}</p>
      </div></div>`;
  } else if (data.statementType === "UPDATE" && opDetails.updated_columns) {
    html += `<div class="section">
      <h4>✏️ Modification dans <code>${opDetails.table}</code></h4>
      <div style="margin: 10px 0;">
        <p style="margin: 5px 0;"><strong>Colonnes modifiées (${opDetails.updated_columns.length}):</strong> ${opDetails.updated_columns.join(", ")}</p>
        <p style="margin: 5px 0;"><strong>Condition:</strong> ${opDetails.where_clause || "Aucune"}</p>
      </div></div>`;
  } else if (data.statementType === "DELETE") {
    html += `<div class="section">
      <h4>🗑️ Suppression dans <code>${opDetails.table}</code></h4>
      <div style="margin: 10px 0;">
        <p style="margin: 5px 0;"><strong>Condition:</strong> ${opDetails.where_clause}</p>
        ${opDetails.warning ? `<p style="margin: 5px 0; color: #ff6b6b; font-weight: bold;">⚠️ ${opDetails.warning}</p>` : ""}
      </div></div>`;
  } else if (data.statementType === "CREATE" && opDetails.columns) {
    html += `<div class="section">
      <h4>✨ Création de table <code>${opDetails.table}</code></h4>
      <div style="margin: 10px 0;">
        <p style="margin: 5px 0;"><strong>Colonnes (${opDetails.columns_count}):</strong> ${opDetails.columns.join(", ")}</p>
      </div></div>`;
  } else if (data.statementType === "ALTER") {
    html += `<div class="section">
      <h4>🔧 Modification de table <code>${opDetails.table}</code></h4>
      <div style="margin: 10px 0;">
        <p style="margin: 5px 0;"><strong>Action:</strong> ${opDetails.action}</p>
      </div></div>`;
  } else if (data.statementType === "DROP") {
    html += `<div class="section">
      <h4>💥 Suppression de table <code>${opDetails.table}</code></h4>
      <div style="margin: 10px 0;">
        ${opDetails.warning ? `<p style="margin: 5px 0; color: #f44336; font-weight: bold;">${opDetails.warning}</p>` : ""}
      </div></div>`;
  }
  
  // Erreurs détectées
  if (data.errors && data.errors.length > 0) {
    html += `<div class="section error-section">
      <h4>❌ Erreurs détectées (${data.errorCount})</h4>`;
    data.errors.forEach(err => {
      html += `<div class="error-item">
        <strong>${err.type.toUpperCase()}</strong> 
        <span class="error-pos">ligne ${err.position?.ligne || 1}, col ${err.position?.colonne || 0}</span>
      </div>`;
    });
    html += `</div>`;
  }
  
  // Suggestion AI
  if (data.suggestion) {
    // Convertir les marqueurs [CODE]...[/CODE] en balises HTML et gérer les sauts de ligne
    const suggestionHTML = data.suggestion
      .replace(/\[CODE\](.*?)\[\/CODE\]/gs, '<code style="background: #f0f0f0; padding: 8px; border-radius: 4px; display: block; margin: 10px 0; font-family: monospace; color: #d63384;">$1</code>')
      .replace(/\n\n/g, '<br><br>')
      .replace(/\n/g, '<br>');
    
    html += '<div class="section suggestion-section">';
    html += '<h4>💡 Suggestion</h4>';
    html += '<div class="suggestion" style="white-space: pre-wrap; word-break: break-word;">' + suggestionHTML + '</div>';
    html += '</div>';
  }
  
  html += '</div>';
  return html;
};

// Formatage des tokens
const formatTokens = (tokens) => {
  if (!tokens || tokens.length === 0) {
    return '<p style="opacity: 0.6; margin: 0;">Aucun token</p>';
  }
  
  let html = '<div class="tokens-list">';
  tokens.forEach((tok, idx) => {
    const colorClass = {
      'MOT-CLÉ': 'token-keyword',
      'IDENTIFIANT': 'token-identifier',
      'CHAÎNE': 'token-string',
      'NOMBRE': 'token-number',
      'OPÉRATEUR': 'token-operator',
      'SYMBOLE': 'token-symbol'
    }[tok.type] || 'token-default';
    
    html += `<div class="token-item ${colorClass}">
      <span class="token-type">${tok.type}</span>
      <span class="token-value">"${tok.valeur}"</span>
      <span class="token-pos">@${tok.position?.colonne || 0}</span>
    </div>`;
  });
  html += '</div>';
  return html;
};

// Événements des boutons de requêtes
document.querySelectorAll(".chip").forEach((button) => {
  button.addEventListener("click", () => {
    sqlInput.value = button.dataset.sample.replace(/&gt;/g, ">").replace(/&apos;/g, "'");
    sqlInput.focus();
  });
});

// Bouton Effacer
document.getElementById("clearBtn").addEventListener("click", () => {
  sqlInput.value = "";
  analysisOutput.innerHTML = '<p style="opacity: 0.6; margin: 0;">Aucune analyse pour le moment.</p>';
  tokenOutput.innerHTML = '<p style="opacity: 0.6; margin: 0;">Aucun token</p>';
  setStatus("Prêt", "default");
});

// Bouton Analyser
document.getElementById("analyzeBtn").addEventListener("click", async () => {
  const query = sqlInput.value.trim();
  if (!query) {
    analysisOutput.innerHTML = '<p style="color: #ff6b6b;">Écrivez une requête avant de lancer l\'analyse.</p>';
    return;
  }
  setStatus("Analyse en cours...");
  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
    const data = await response.json();
    
    statTokens.textContent = String(data.tokens?.length || 0);
    statErrors.textContent = String(data.errorCount || 0);
    setStatus(data.validated ? "✓ Valide" : "✗ Erreur", data.validated ? "success" : "error");
    
    analysisOutput.innerHTML = formatAnalysisOutput(data);
    tokenOutput.innerHTML = formatTokens(data.tokens);
  } catch (error) {
    analysisOutput.innerHTML = `<p style="color: #ff6b6b;">Erreur: ${error.message}</p>`;
    setStatus("Erreur", "error");
  }
});

let activeRecognition = null;

const requestMicPermission = async () => {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    return false;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    stream.getTracks().forEach((track) => track.stop());
    return true;
  } catch (error) {
    console.error("❌ Permission micro refusée:", error);
    return false;
  }
};

const translateNaturalLanguage = async () => {
  const nlText = nlInput?.value.trim() || "";

  if (!translationOutput) {
    return;
  }

  if (!nlText) {
    translationOutput.innerHTML = '<p style="color: #ff6b6b;">Écrivez une description en français avant de traduire.</p>';
    return;
  }

  translationOutput.innerHTML = '<p style="opacity: 0.9; margin: 0;">Traduction en cours...</p>';

  try {
    const response = await fetch("/api/nl2sql", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: nlText }),
    });
    const data = await response.json();

    const statusClass = data.ok ? "status-ok" : "status-error";
    const icon = data.ok ? "✓" : "✗";

    let html = `<div class="status-banner ${statusClass}">
      <strong>${icon} Traduction</strong>
      <p>${data.message}</p>
    </div>`;

    if (data.sql) {
      html += `<div class="section">
        <h4>📝 Requête générée</h4>
        <pre style="background: rgba(0,0,0,0.3); padding: 10px; border-radius: 6px; margin: 0; color: #48d2c2;">${data.sql}</pre>
      </div>`;
    }

    translationOutput.innerHTML = html;
  } catch (error) {
    translationOutput.innerHTML = `<p style="color: #ff6b6b;">Erreur: ${error.message}</p>`;
  }
};

const normalizeSqlSpeech = (rawText) => {
  let text = (rawText || "").toLowerCase().trim();

  const replacements = [
    [/\bselect\b/g, "SELECT"],
    [/\bsélect\b|\bsélection\b|\bsélectionne\b/g, "SELECT"],
    [/\bfrom\b|\bforme\b|\bde\b|\bdu\b|\bdes\b|\bprogramme\b/g, "FROM"],
    [/\bwhere\b|\boù\b|\bquand\b|\bsynonyme\b|\bsi\b/g, "WHERE"],
    [/\band\b|\bet\b/g, "AND"],
    [/\bor\b|\bou\b/g, "OR"],
    [/\buser\b/g, "users"],
    [/\bnom\b/g, "name"],
    [/\bâge\b|\bage\b/g, "age"],
    [/\begal\b|\bégal\b/g, "="],
    [/\bplus grand ou égal\b|\bsupérieur ou égal\b/g, ">="],
    [/\bplus grand\b|\bsupérieur\b/g, ">"],
    [/\bplus petit ou égal\b|\binférieur ou égal\b/g, "<="],
    [/\bplus petit\b|\binférieur\b/g, "<"],
  ];

  replacements.forEach(([pattern, value]) => {
    text = text.replace(pattern, value);
  });

  text = text
    .replace(/\s*,\s*/g, ", ")
    .replace(/\s*>=\s*/g, " >= ")
    .replace(/\s*<=\s*/g, " <= ")
    .replace(/\s*=\s*/g, " = ")
    .replace(/\s*>\s*/g, " > ")
    .replace(/\s*<\s*/g, " < ")
    .replace(/\s+/g, " ")
    .trim();

  if (!text.endsWith(";")) {
    text += ";";
  }

  return text;
};

const activateVoiceRecognition = async (inputElement, onTranscript, lang = "fr-FR", mode = "generic") => {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  if (!SpeechRecognition) {
    setStatus("Micro non supporté: utilisez Chrome/Edge", "error");
    return;
  }

  if (!window.isSecureContext) {
    setStatus("Micro bloqué: utilisez localhost ou HTTPS", "error");
    return;
  }

  if (activeRecognition) {
    activeRecognition.abort();
    activeRecognition = null;
  }

  const hasPermission = await requestMicPermission();
  if (!hasPermission) {
    setStatus("Permission micro refusée", "error");
    return;
  }

  let finalTranscript = "";
  let hadResult = false;

  try {
    const recognition = new SpeechRecognition();
    activeRecognition = recognition;

    recognition.lang = lang;
    recognition.interimResults = true;
    recognition.maxAlternatives = 3;
    recognition.continuous = false;

    setStatus("🎤 Dites votre phrase maintenant...");
    inputElement.disabled = true;

    recognition.onstart = () => {
      setStatus("🎤 Écoute active...");
    };

    recognition.onresult = (event) => {
      let interim = "";
      for (let i = event.resultIndex; i < event.results.length; i += 1) {
        const chunk = event.results[i][0]?.transcript || "";
        if (event.results[i].isFinal) {
          finalTranscript += `${chunk} `;
          hadResult = true;
        } else {
          interim += chunk;
        }
      }

      const text = `${finalTranscript}${interim}`.trim();
      if (text) {
        inputElement.value = text;
      }
    };

    recognition.onerror = (event) => {
      let message = "Erreur micro";
      if (event.error === "not-allowed") message = "Autorisez le micro dans le navigateur";
      if (event.error === "audio-capture") message = "Aucun micro détecté sur votre machine";
      if (event.error === "no-speech") message = "Aucune voix détectée, recommencez";
      if (event.error === "network") message = "Réseau indisponible pour la reconnaissance";
      if (event.error === "aborted") message = "Écoute interrompue";
      setStatus(message, "error");
    };

    recognition.onend = () => {
      inputElement.disabled = false;

      const transcript = finalTranscript.trim() || inputElement.value.trim();
      if (transcript && hadResult) {
        const processed = mode === "sql" ? normalizeSqlSpeech(transcript) : transcript;
        inputElement.value = processed;
        setStatus("✓ Voix détectée", "success");
        onTranscript(processed);
      } else if (!transcript) {
        setStatus("Aucune voix comprise, recommencez", "error");
      }

      activeRecognition = null;
    };

    recognition.start();
  } catch (error) {
    inputElement.disabled = false;
    activeRecognition = null;
    setStatus(`Impossible de démarrer le micro: ${error.message}`, "error");
  }
};

// Bouton Voice SQL
const voiceBtnElement = document.getElementById("voiceBtn");
if (voiceBtnElement && sqlInput) {
  voiceBtnElement.addEventListener("click", () => {
    activateVoiceRecognition(
      sqlInput,
      () => {
        const analyzeBtn = document.getElementById("analyzeBtn");
        if (analyzeBtn) analyzeBtn.click();
      },
      "en-US",
      "sql"
    );
  });
}

// Bouton Voice Français + traduction automatique
const voiceFrBtnElement = document.getElementById("voiceFrBtn");
if (voiceFrBtnElement && nlInput) {
  voiceFrBtnElement.addEventListener("click", () => {
    activateVoiceRecognition(
      nlInput,
      () => {
        translateNaturalLanguage();
      },
      "fr-FR"
    );
  });
}

// ========== NL TO SQL TRANSLATION ==========
if (translateBtn) {
  translateBtn.addEventListener("click", translateNaturalLanguage);
}

// ========== FLOATING CHATBOT SECTION ==========
const floatingChatBtn = document.getElementById("floatingChatBtn");
const floatingChatPanel = document.getElementById("floatingChatPanel");
const floatingChatMessages = document.getElementById("floatingChatMessages");
const floatingChatInput = document.getElementById("floatingChatInput");
const floatingChatSendBtn = document.getElementById("floatingChatSendBtn");
const closeFloatingChat = document.getElementById("closeFloatingChat");

floatingChatBtn.addEventListener("click", () => {
  floatingChatPanel.style.display = floatingChatPanel.style.display === "none" ? "flex" : "none";
});

closeFloatingChat.addEventListener("click", () => {
  floatingChatPanel.style.display = "none";
});

const addFloatingMessage = (content, role = "bot") => {
  const msg = document.createElement("div");
  msg.className = `chat-message ${role}`;
  msg.innerHTML = `<div class="chat-message-content">${content.replace(/\n/g, '<br>')}</div>`;
  floatingChatMessages.appendChild(msg);
  floatingChatMessages.scrollTop = floatingChatMessages.scrollHeight;
};

// Base de connaissances du chatbot
const chatbotKnowledge = {
  "select": "La clause SELECT récupère les données.\n📋 Syntaxe: SELECT col1, col2 FROM table [WHERE condition]",
  "insert": "INSERT ajoute de nouvelles données.\n📝 Syntaxe: INSERT INTO table (col1, col2) VALUES (val1, val2)",
  "update": "UPDATE modifie les données existantes.\n✏️ Syntaxe: UPDATE table SET col=valeur [WHERE condition]",
  "delete": "DELETE supprime les données.\n🗑️ Syntaxe: DELETE FROM table [WHERE condition]",
  "create": "CREATE crée une table/base.\n📚 Syntaxe: CREATE TABLE nom (id INT, name VARCHAR(100))",
  "where": "WHERE filtre les résultats selon des conditions.\n🔍 Ex: WHERE age > 18 AND status = 'active'",
  "group by": "GROUP BY regroupe par valeurs identiques.\n📊 Ex: SELECT dept, COUNT(*) FROM emp GROUP BY dept",
  "order by": "ORDER BY trie les résultats.\n📈 Ex: ORDER BY name ASC, age DESC",
  "join": "JOIN combine deux tables selon une condition.\n🔗 Syntaxe: FROM t1 JOIN t2 ON t1.id = t2.id",
  "count": "COUNT compte les lignes.\n🔢 Ex: SELECT COUNT(*) FROM users",
  "error": "❌ Les erreurs lexicales = mots mal orthographiés\n⚠️ Syntaxe = structure incorrecte\nVérifiez votre requête et réessayez.",
  "help": "👋 Bienvenue! Je peux vous aider avec:\n• SELECT, INSERT, UPDATE, DELETE\n• WHERE, GROUP BY, ORDER BY, JOIN\n• Expliquer les erreurs SQL\nQuel sujet voulez-vous explorer?"
};

const generateChatbotResponse = (userMessage) => {
  const msg = userMessage.toLowerCase().trim();
  
  // Chercher les mots-clés
  for (const [keyword, response] of Object.entries(chatbotKnowledge)) {
    if (msg.includes(keyword)) {
      return response;
    }
  }
  
  // Si la dernière analyse avait une erreur
  if (analysisOutput.innerHTML.includes("❌")) {
    return "💡 Je vois que votre dernière requête a une erreur.\n\n🔍 Vérifiez:\n• La présence des mots-clés (FROM, WHERE, SET, etc.)\n• L'orthographe des noms de table et colonnes\n• Les guillemets autour des textes\n\nQuel type de requête?";
  }
  
  // Réponse générique
  return "Je n'ai pas compris. Essayez:\n• SELECT, INSERT, UPDATE, DELETE pour explications\n• WHERE, JOIN, GROUP BY, ORDER BY\n• 'error' pour comprendre les erreurs";
};

floatingChatSendBtn.addEventListener("click", async () => {
  const message = floatingChatInput.value.trim();
  if (!message) return;
  
  addFloatingMessage(message, "user");
  floatingChatInput.value = "";
  floatingChatSendBtn.disabled = true;
  
  // Appel API optionnel pour meilleure réponse
  try {
    const response = await fetch("/api/assistant", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    });
    const data = await response.json();
    
    setTimeout(() => {
      addFloatingMessage(data.reply || generateChatbotResponse(message), "bot");
      floatingChatSendBtn.disabled = false;
    }, 300);
  } catch (error) {
    // Fallback à la génération locale
    setTimeout(() => {
      addFloatingMessage(generateChatbotResponse(message), "bot");
      floatingChatSendBtn.disabled = false;
    }, 300);
  }
});

floatingChatInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    floatingChatSendBtn.click();
  }
});
