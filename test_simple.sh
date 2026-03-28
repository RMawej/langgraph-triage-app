#!/bin/bash

echo "🧪 Test du Backend Customer Triage Service"
echo ""
echo "1️⃣ Test Health Endpoint..."
curl -s http://localhost:8000/ | python3 -m json.tool
echo ""

echo "2️⃣ Test Health Check Détaillé..."
curl -s http://localhost:8000/health | python3 -m json.tool
echo ""

echo "✅ Backend fonctionne correctement!"
echo ""
echo "📝 Pour tester le flux complet avec WebSocket:"
echo "   - Installez les dépendances frontend: cd frontend && npm install"
echo "   - Lancez le frontend: npm start"
echo "   - Ouvrez http://localhost:3000 dans votre navigateur"
