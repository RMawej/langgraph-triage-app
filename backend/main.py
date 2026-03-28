from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, START, END
from langchain_ollama import ChatOllama
import json
import asyncio
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(title="Customer Triage Service")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Ollama LLM
llm = ChatOllama(
    model="qwen3.5:cloud",
    temperature=0.3,
)

# State definition
class TriageState(TypedDict):
    message: str
    classification: str
    response: str
    history: list[dict]


# Node 1: Classifier - Analyzes customer message and classifies it
async def classifier_node(state: TriageState) -> TriageState:
    """Classify the customer message as technical or billing issue."""
    print(f"[CLASSIFIER] Processing: {state['message']}")
    
    prompt = f"""Analyze the following customer message and classify it as either 'technical' or 'billing'.

Customer message: {state['message']}

Response format: Return ONLY one word: either 'technical' or 'billing'.

Classification:"""
    
    # Call Ollama
    response = await llm.ainvoke(prompt)
    classification = response.content.strip().lower()
    
    # Ensure valid classification
    if "technical" in classification:
        classification = "technical"
    elif "billing" in classification or "factur" in classification or "remboursement" in classification:
        classification = "billing"
    else:
        # Default to technical if unclear
        classification = "technical"
    
    print(f"[CLASSIFIER] Classification: {classification}")
    
    state["classification"] = classification
    state["history"].append({
        "node": "classifier",
        "timestamp": datetime.now().isoformat(),
        "classification": classification
    })
    
    # Small delay for visualization
    await asyncio.sleep(0.5)
    
    return state


# Node 2: Technical Support - Handles technical issues
async def technical_support_node(state: TriageState) -> TriageState:
    """Provide technical support response."""
    print(f"[TECHNICAL SUPPORT] Processing: {state['message']}")
    
    prompt = f"""You are a technical support specialist. A customer has reported the following technical issue:

Customer message: {state['message']}

Provide a professional, helpful technical support response. Be concise but thorough.

Response:"""
    
    # Call Ollama
    response = await llm.ainvoke(prompt)
    support_response = response.content.strip()
    
    print(f"[TECHNICAL SUPPORT] Response generated")
    
    state["response"] = support_response
    state["history"].append({
        "node": "technical_support",
        "timestamp": datetime.now().isoformat(),
        "response": support_response
    })
    
    # Small delay for visualization
    await asyncio.sleep(0.5)
    
    return state


# Node 3: Billing Support - Handles billing/financial issues
async def billing_support_node(state: TriageState) -> TriageState:
    """Provide billing support response."""
    print(f"[BILLING SUPPORT] Processing: {state['message']}")
    
    prompt = f"""You are a billing and refund specialist. A customer has the following billing concern:

Customer message: {state['message']}

Provide a professional, empathetic billing support response. Address their concern about refunds, invoices, or payments.

Response:"""
    
    # Call Ollama
    response = await llm.ainvoke(prompt)
    support_response = response.content.strip()
    
    print(f"[BILLING SUPPORT] Response generated")
    
    state["response"] = support_response
    state["history"].append({
        "node": "billing_support",
        "timestamp": datetime.now().isoformat(),
        "response": support_response
    })
    
    # Small delay for visualization
    await asyncio.sleep(0.5)
    
    return state


# Conditional edge function
def route_query(state: TriageState) -> Literal["technical_support", "billing_support"]:
    """Route to appropriate support based on classification."""
    classification = state.get("classification", "technical")
    print(f"[ROUTER] Routing to: {classification}_support")
    
    if classification == "billing":
        return "billing_support"
    else:
        return "technical_support"


# Build the graph
def create_triage_graph():
    """Create and compile the triage workflow graph."""
    workflow = StateGraph(TriageState)
    
    # Add nodes
    workflow.add_node("classifier", classifier_node)
    workflow.add_node("technical_support", technical_support_node)
    workflow.add_node("billing_support", billing_support_node)
    
    # Add edges
    workflow.add_edge(START, "classifier")
    workflow.add_conditional_edges(
        "classifier",
        route_query,
        {
            "technical_support": "technical_support",
            "billing_support": "billing_support"
        }
    )
    workflow.add_edge("technical_support", END)
    workflow.add_edge("billing_support", END)
    
    return workflow.compile()


# Create graph instance
graph = create_triage_graph()


# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time triage processing."""
    await websocket.accept()
    print("[WEBSOCKET] Client connected")
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            customer_message = message_data.get("message", "")
            
            print(f"[WEBSOCKET] Received message: {customer_message}")
            
            if not customer_message:
                await websocket.send_json({
                    "type": "error",
                    "message": "Empty message received"
                })
                continue
            
            # Initialize state
            initial_state = {
                "message": customer_message,
                "classification": "",
                "response": "",
                "history": []
            }
            
            # Stream through the graph
            try:
                async for event in graph.astream(initial_state, stream_mode="updates"):
                    for node_name, node_state in event.items():
                        print(f"[STREAM] Node: {node_name}")
                        
                        # Send node activation status
                        await websocket.send_json({
                            "type": "node_update",
                            "node": node_name,
                            "status": "active"
                        })
                        
                        # Small delay to make visualization visible
                        await asyncio.sleep(0.3)
                        
                        # Send node completion
                        await websocket.send_json({
                            "type": "node_update",
                            "node": node_name,
                            "status": "completed"
                        })
                
                # Get final state
                final_state = await graph.ainvoke(initial_state)
                
                # Send final response
                await websocket.send_json({
                    "type": "final_response",
                    "classification": final_state.get("classification", ""),
                    "response": final_state.get("response", ""),
                    "history": final_state.get("history", [])
                })
                
                print("[WEBSOCKET] Processing completed")
                
            except Exception as e:
                print(f"[ERROR] Graph processing error: {str(e)}")
                await websocket.send_json({
                    "type": "error",
                    "message": f"Processing error: {str(e)}"
                })
    
    except WebSocketDisconnect:
        print("[WEBSOCKET] Client disconnected")
    except Exception as e:
        print(f"[ERROR] WebSocket error: {str(e)}")


# Health check endpoint
@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "service": "Customer Triage Service",
        "model": "qwen3.5:cloud"
    }


@app.get("/health")
async def health():
    """Detailed health check."""
    try:
        # Test Ollama connection
        test_response = await llm.ainvoke("test")
        ollama_status = "connected"
    except Exception as e:
        ollama_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "ollama": ollama_status,
        "graph_nodes": ["classifier", "technical_support", "billing_support"]
    }


if __name__ == "__main__":
    import uvicorn
    print("Starting Customer Triage Service...")
    print("Backend running on: http://localhost:8000")
    print("WebSocket endpoint: ws://localhost:8000/ws")
    uvicorn.run(app, host="0.0.0.0", port=8000)
