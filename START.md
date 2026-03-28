# 🚀 Instructions de Démarrage

## ⚠️ Prérequis
- Ollama doit être en cours d'exécution
- Python 3.10+ installé
- Node.js 18+ installé

## 📝 Étapes de Lancement

### 1. Configuration Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 pip install -r requirements.txt
```

### 2. Configuration Frontend

```bash
cd frontend

# Si problème de permissions npm cache:
sudo chown -R $(whoami):staff ~/.npm
npm cache clean --force

# Installation
npm install
```

### 3. Lancement

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

### 4. Accès à l'Application

Ouvrez votre navigateur sur: **http://localhost:3000**

Backend API: **http://localhost:8000**

## ✅ État Actuel

- ✅ Backend démarré et testé (fonctionne sur port 8000)
- ⚠️ Frontend prêt (nécessite npm install avec permissions corrigées)

## 🧪 Test Rapide du Backend

```bash
curl http://localhost:8000/
# Devrait retourner: {"status":"running","service":"Customer Triage Service","model":"qwen3.5:cloud"}
```
