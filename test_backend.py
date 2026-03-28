#!/usr/bin/env python3
"""
Test rapide du backend via WebSocket
"""
import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://localhost:8000/ws"
    
    try:
        async with websockets.connect(uri) as websocket:
            # Send test message
            test_message = {
                "message": "Mon serveur est en panne depuis ce matin"
            }
            
            print(f"📤 Envoi: {test_message['message']}")
            await websocket.send(json.dumps(test_message))
            
            # Receive responses
            responses = []
            while True:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=30)
                    data = json.loads(response)
                    responses.append(data)
                    
                    if data.get("type") == "node_update":
                        status_icon = "🟢" if data["status"] == "active" else "✅"
                        print(f"{status_icon} Nœud: {data['node']} - {data['status']}")
                    
                    elif data.get("type") == "final_response":
                        print(f"\n📊 Classification: {data.get('classification')}")
                        print(f"💬 Réponse: {data.get('response')[:200]}...")
                        break
                    
                    elif data.get("type") == "error":
                        print(f"❌ Erreur: {data.get('message')}")
                        break
                        
                except asyncio.TimeoutError:
                    print("⏱️  Timeout - Pas de réponse")
                    break
            
            print(f"\n✅ Test terminé - {len(responses)} réponses reçues")
            return True
            
    except Exception as e:
        print(f"❌ Erreur de connexion: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Test du backend Customer Triage Service\n")
    asyncio.run(test_websocket())
