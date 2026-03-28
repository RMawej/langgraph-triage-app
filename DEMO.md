# 🎬 Guide de Démonstration

## 🚀 Démarrage Rapide

### 1. Backend est déjà en cours d'exécution ✅
Le backend tourne sur **http://localhost:8000**

Vérification:
```bash
curl http://localhost:8000/
# Réponse: {"status":"running","service":"Customer Triage Service","model":"qwen3.5:cloud"}
```

### 2. Préparez le Frontend

Dans un nouveau terminal:
```bash
cd ~/langgraph-triage-app/frontend

# Si problème de permissions npm (probable):
sudo chown -R $(whoami):staff ~/.npm
npm cache clean --force

# Installation
npm install

# Lancement
npm start
```

Le navigateur devrait s'ouvrir automatiquement sur **http://localhost:3000**

## 🎯 Scénarios de Test

### Scénario 1: Problème Technique
1. Cliquez sur "Mon serveur est en panne depuis ce matin"
2. Cliquez sur "Submit"
3. **Observez:**
   - Le nœud "Classifier" s'illumine en vert
   - Puis le nœud "Technical Support" s'active
   - La réponse technique apparaît

### Scénario 2: Problème de Facturation
1. Cliquez sur "Je veux un remboursement pour ma facture"
2. Cliquez sur "Submit"
3. **Observez:**
   - Le nœud "Classifier" s'illumine
   - Puis le nœud "Billing Support" s'active (pas Technical!)
   - La réponse facturation apparaît

### Scénario 3: Message Personnalisé
1. Tapez votre propre message dans le champ de texte
2. Exemples à essayer:
   - "Mon mot de passe ne fonctionne plus"
   - "Je n'ai pas reçu ma facture du mois dernier"
   - "L'API retourne une erreur 500"
   - "Comment annuler mon abonnement?"
3. Observez le routage automatique

## 👀 Ce Que Vous Devriez Voir

### Interface
- **En haut**: Titre "Customer Triage Service" avec fond violet
- **À gauche**: Graphe ReactFlow avec 3 nœuds connectés
- **À droite**: 
  - Indicateur de connexion (point vert)
  - Formulaire de saisie
  - 6 boutons d'exemples
  - Zone de réponse (après traitement)

### Animations
- Nœuds actifs: **Effet glow vert brillant**
- Flèches: Animation de pointillés pendant le traitement
- Réponse: Badge coloré pour la classification

### Timeline d'un Message
1. ⏱️ 0s: Envoi du message
2. 🟢 0.5s: Classifier s'active (glow vert)
3. ✅ 1s: Classifier terminé
4. 🟢 1.5s: Support approprié s'active
5. ✅ 2s: Support terminé
6. 📝 2s: Réponse affichée avec classification

## 🐛 Dépannage

### "Disconnected - Reconnecting..."
- Le backend n'est pas lancé ou a crashé
- Relancez: `cd backend && source venv/bin/activate && python main.py`

### Pas de réponse après Submit
- Ouvrez la console du navigateur (F12)
- Vérifiez les erreurs WebSocket
- Vérifiez que Ollama est en cours d'exécution: `ollama list`

### npm install échoue
- Corrigez les permissions: `sudo chown -R $(whoami):staff ~/.npm`
- Nettoyez le cache: `npm cache clean --force`
- Réessayez: `npm install`

## 📊 Résultat Attendu

### Classification Technique
Messages contenant: "serveur", "panne", "erreur", "bug", "crash", "API", etc.
→ Routé vers **Technical Support** (nœud de gauche)

### Classification Billing
Messages contenant: "remboursement", "facture", "paiement", "abonnement", etc.
→ Routé vers **Billing Support** (nœud de droite)

## 🎥 Enregistrement

Pour enregistrer une démo:
1. Utilisez QuickTime (Cmd+Shift+5 sur Mac)
2. Sélectionnez la fenêtre du navigateur
3. Testez les différents scénarios
4. Montrez les animations en temps réel

## ✅ Checklist de Démonstration

- [ ] Backend répond sur http://localhost:8000
- [ ] Frontend charge sur http://localhost:3000
- [ ] Point vert "Connected" visible
- [ ] Graph avec 3 nœuds affichés
- [ ] Boutons d'exemples cliquables
- [ ] Message technique → Technical Support
- [ ] Message billing → Billing Support
- [ ] Glow effect vert sur nœuds actifs
- [ ] Réponse générée par Ollama affichée
- [ ] Classification correcte (badge)

---

**Prêt à impressionner! 🚀**
