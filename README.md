# Customer Triage Service - LangGraph POC

Une application full-stack de démonstration utilisant **LangGraph** et **Ollama** pour le triage automatique de demandes client avec visualisation en temps réel.

## 🎯 Fonctionnalités

- **Triage intelligent** : Classification automatique des messages clients (technique vs facturation)
- **LLM local avec Ollama** : Utilise le modèle `qwen3.5:cloud` pour des réponses intelligentes
- **Visualisation temps réel** : Graph interactif montrant le parcours de chaque message
- **Effets visuels** : Animation et highlighting des nœuds actifs avec glow effect
- **WebSocket bidirectionnel** : Communication temps réel entre frontend et backend

## 🏗️ Architecture

### Backend (Python + FastAPI + LangGraph)
- **FastAPI** : API REST et WebSocket
- **LangGraph** : Orchestration du workflow avec 3 nœuds
  - `classifier` : Analyse et classifie le message
  - `technical_support` : Répond aux problèmes techniques
  - `billing_support` : Répond aux questions de facturation
- **Ollama** : LLM local pour génération de réponses

### Frontend (React + ReactFlow)
- **React** : Interface utilisateur
- **ReactFlow** : Visualisation interactive du graphe
- **WebSocket** : Connexion temps réel avec le backend

## 📋 Prérequis

- Python 3.10+
- Node.js 18+
- Ollama installé et en cours d'exécution
- Modèle Ollama `qwen3.5:cloud` disponible

### Vérifier Ollama

```bash
# Vérifier qu'Ollama est installé
ollama --version

# Lister les modèles disponibles
ollama list

# Si qwen3.5:cloud n'est pas disponible, utiliser un autre modèle cloud
# et modifier le fichier backend/main.py ligne 22
```

## 🚀 Installation

### 1. Cloner ou accéder au projet

```bash
cd langgraph-triage-app
```

### 2. Installer les dépendances Backend

```bash
cd backend
pip install -r requirements.txt
```

### 3. Installer les dépendances Frontend

```bash
cd ../frontend
npm install
```

## ▶️ Lancement

### Option 1 : Lancement manuel (2 terminaux)

**Terminal 1 - Backend :**
```bash
cd backend
python main.py
```
Le backend démarre sur `http://localhost:8000`

**Terminal 2 - Frontend :**
```bash
cd frontend
npm start
```
Le frontend s'ouvre automatiquement sur `http://localhost:3000`

### Option 2 : Lancement automatique (1 terminal)

**Sur macOS/Linux :**
```bash
# Depuis la racine du projet
cd backend && python main.py &
cd ../frontend && npm start
```

## 🎮 Utilisation

1. **Ouvrez le navigateur** sur `http://localhost:3000`
2. **Entrez un message client** dans le champ de texte, ou utilisez un exemple prédéfini :
   - "Mon serveur est en panne depuis ce matin" → Technical Support
   - "Je veux un remboursement pour ma facture" → Billing Support
3. **Cliquez sur Submit** et observez :
   - Le graphe s'anime en temps réel
   - Les nœuds actifs s'illuminent en vert (glow effect)
   - La réponse finale apparaît avec la classification

## 🔍 Endpoints API

### Health Check
```bash
curl http://localhost:8000/
curl http://localhost:8000/health
```

### WebSocket
- Endpoint : `ws://localhost:8000/ws`
- Format d'envoi : `{"message": "Votre message ici"}`
- Réponses :
  - `{"type": "node_update", "node": "classifier", "status": "active"}`
  - `{"type": "final_response", "classification": "technical", "response": "..."}`

## 🛠️ Configuration

### Changer le modèle Ollama

Éditez `backend/main.py` ligne 22 :
```python
llm = ChatOllama(
    model="votre-modele-ici",  # Ex: "qwen3.5:cloud", "llama2", etc.
    temperature=0.3,
)
```

### Changer les ports

**Backend :** Éditez `backend/main.py` dernière ligne :
```python
uvicorn.run(app, host="0.0.0.0", port=VOTRE_PORT)
```

**Frontend :** Éditez `frontend/package.json` :
```json
"proxy": "http://localhost:VOTRE_PORT_BACKEND"
```

## 📁 Structure du Projet

```
langgraph-triage-app/
├── backend/
│   ├── main.py              # Application FastAPI + LangGraph
│   ├── requirements.txt     # Dépendances Python
│   └── .env.example         # Template variables d'environnement
├── frontend/
│   ├── public/
│   │   └── index.html       # HTML de base
│   ├── src/
│   │   ├── App.js          # Composant React principal
│   │   ├── index.js        # Point d'entrée React
│   │   └── index.css       # Styles avec glow effects
│   ├── package.json        # Dépendances Node.js
│   └── .env.example        # Template variables d'environnement
└── README.md               # Cette documentation
```

## 🐛 Dépannage

### "WebSocket disconnected"
- Vérifiez que le backend est en cours d'exécution
- Vérifiez que le port 8000 n'est pas utilisé par une autre application

### "Ollama connection error"
- Assurez-vous qu'Ollama est en cours d'exécution : `ollama serve`
- Vérifiez que le modèle existe : `ollama list`
- Testez manuellement : `ollama run qwen3.5:cloud "test"`

### Le graphe ne s'affiche pas
- Vérifiez la console du navigateur (F12)
- Videz le cache et rechargez la page (Cmd+Shift+R / Ctrl+Shift+R)

### Installation des dépendances échoue
- Python : Utilisez un environnement virtuel
  ```bash
  python -m venv venv
  source venv/bin/activate  # macOS/Linux
  # ou
  venv\Scripts\activate  # Windows
  pip install -r requirements.txt
  ```
- Node : Essayez `npm install --legacy-peer-deps`

## 📊 Flux de Traitement

```
1. Client envoie message via WebSocket
2. Backend reçoit et initialise le State
3. Graph LangGraph démarre :
   a. Classifier analyse le message → "technical" ou "billing"
   b. Routeur conditionnel dirige vers le bon support
   c. Support génère une réponse via Ollama
4. Chaque étape envoie un update au frontend
5. Frontend anime les nœuds en temps réel
6. Réponse finale affichée à l'utilisateur
```

## 🎨 Personnalisation

### Ajouter un nouveau type de support

1. **Backend** (`main.py`) :
   - Ajouter un nœud dans `create_triage_graph()`
   - Créer la fonction de traitement
   - Modifier `route_query()` pour inclure la nouvelle route

2. **Frontend** (`App.js`) :
   - Ajouter le nœud dans `initialNodes`
   - Ajouter les edges correspondants dans `initialEdges`

### Modifier les prompts LLM

Éditez les prompts dans les fonctions `classifier_node`, `technical_support_node`, et `billing_support_node` dans `backend/main.py`.

## 📝 Licence

Ce projet est un POC (Proof of Concept) à des fins de démonstration.

## 🤝 Contribution

N'hésitez pas à suggérer des améliorations ou signaler des bugs !

---

**Développé avec ❤️ utilisant LangGraph, Ollama, FastAPI et React**
