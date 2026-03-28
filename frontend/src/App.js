import React, { useState, useCallback, useEffect, useRef } from 'react';
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
} from 'reactflow';
import 'reactflow/dist/style.css';

// Initial nodes for the graph
const initialNodes = [
  {
    id: 'classifier',
    type: 'default',
    position: { x: 250, y: 50 },
    data: { label: '🔍 Classifier' },
    style: { width: 150 },
  },
  {
    id: 'technical_support',
    type: 'default',
    position: { x: 100, y: 250 },
    data: { label: '🔧 Technical Support' },
    style: { width: 180 },
  },
  {
    id: 'billing_support',
    type: 'default',
    position: { x: 350, y: 250 },
    data: { label: '💰 Billing Support' },
    style: { width: 180 },
  },
];

// Initial edges for the graph
const initialEdges = [
  {
    id: 'e-start-classifier',
    source: 'classifier',
    target: 'technical_support',
    label: 'technical',
    animated: false,
    style: { stroke: '#667eea' },
  },
  {
    id: 'e-classifier-billing',
    source: 'classifier',
    target: 'billing_support',
    label: 'billing',
    animated: false,
    style: { stroke: '#667eea' },
  },
];

// Example messages
const EXAMPLES = [
  "Mon serveur est en panne depuis ce matin",
  "Je veux un remboursement pour ma facture",
  "L'application crash quand je clique sur le bouton",
  "Ma carte bancaire a été débitée deux fois",
  "Je n'arrive pas à me connecter à mon compte",
  "Pourquoi ma facture est plus élevée ce mois-ci?",
];

function App() {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const [message, setMessage] = useState('');
  const [response, setResponse] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [activeNode, setActiveNode] = useState(null);
  
  const wsRef = useRef(null);

  // Handle node updates from backend
  const handleNodeUpdate = useCallback((nodeName, status) => {
    console.log(`Node update: ${nodeName} - ${status}`);
    
    if (status === 'active') {
      setActiveNode(nodeName);
      
      // Update node styling
      setNodes((nds) =>
        nds.map((node) => {
          if (node.id === nodeName) {
            return {
              ...node,
              className: 'active',
            };
          } else {
            return {
              ...node,
              className: node.className === 'active' ? 'completed' : node.className,
            };
          }
        })
      );
      
      // Animate the edge leading to this node
      setEdges((eds) =>
        eds.map((edge) => {
          if (edge.target === nodeName) {
            return { ...edge, animated: true };
          }
          return edge;
        })
      );
    } else if (status === 'completed') {
      setNodes((nds) =>
        nds.map((node) => {
          if (node.id === nodeName) {
            return {
              ...node,
              className: 'completed',
            };
          }
          return node;
        })
      );
    }
  }, [setNodes, setEdges]);

  // Handle final response
  const handleFinalResponse = useCallback((data) => {
    console.log('Final response:', data);
    setResponse(data);
    setIsProcessing(false);
    setActiveNode(null);
    
    // Reset all nodes to default state
    setNodes((nds) =>
      nds.map((node) => ({
        ...node,
        className: '',
      }))
    );
    
    // Reset edge animations
    setEdges((eds) =>
      eds.map((edge) => ({
        ...edge,
        animated: false,
      }))
    );
  }, [setNodes, setEdges]);

  // WebSocket connection
  useEffect(() => {
    const connectWebSocket = () => {
      const ws = new WebSocket('ws://localhost:8000/ws');
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        setIsConnected(true);
      };
      
      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setIsConnected(false);
        // Attempt to reconnect after 3 seconds
        setTimeout(connectWebSocket, 3000);
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };
      
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log('Received:', data);
        
        if (data.type === 'node_update') {
          handleNodeUpdate(data.node, data.status);
        } else if (data.type === 'final_response') {
          handleFinalResponse(data);
        } else if (data.type === 'error') {
          console.error('Error from server:', data.message);
          setIsProcessing(false);
          alert(`Error: ${data.message}`);
        }
      };
      
      wsRef.current = ws;
    };
    
    connectWebSocket();
    
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [handleNodeUpdate, handleFinalResponse]);

  // Send message to backend
  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (!message.trim()) {
      alert('Please enter a message');
      return;
    }
    
    if (!isConnected) {
      alert('Not connected to server. Please wait...');
      return;
    }
    
    console.log('Sending message:', message);
    setIsProcessing(true);
    setResponse(null);
    
    // Reset graph state
    setNodes((nds) =>
      nds.map((node) => ({
        ...node,
        className: '',
      }))
    );
    
    setEdges((eds) =>
      eds.map((edge) => ({
        ...edge,
        animated: false,
      }))
    );
    
    // Send via WebSocket
    wsRef.current.send(JSON.stringify({ message }));
  };

  // Use example message
  const selectExample = (exampleText) => {
    setMessage(exampleText);
  };

  return (
    <div className="app-container">
      {/* Header flottant en haut */}
      <div className="app-header">
        <h1>🤖 Customer Triage Service</h1>
        <p>LangGraph + Ollama Real-Time Demo</p>
      </div>
      
      {/* Status panel flottant à gauche */}
      <div className="status-panel">
        <div className={`connection-status ${isConnected ? '' : 'disconnected'}`}>
          <div className={`status-dot ${isConnected ? '' : 'disconnected'}`}></div>
          <span>{isConnected ? 'Connected' : 'Reconnecting...'}</span>
        </div>
      </div>

      {/* ReactFlow en plein écran */}
      <div className="main-content">
        <div className="graph-container">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            fitView
            attributionPosition="bottom-left"
          >
            <Background color="#667eea" gap={16} size={1} />
            <Controls />
            <MiniMap 
              nodeStrokeColor={(n) => {
                if (n.className === 'active') return '#4CAF50';
                if (n.className === 'completed') return '#9e9e9e';
                return '#667eea';
              }}
              nodeColor={(n) => {
                if (n.className === 'active') return '#4CAF50';
                if (n.className === 'completed') return '#9e9e9e';
                return '#667eea';
              }}
              nodeBorderRadius={4}
            />
          </ReactFlow>
        </div>
        
        {/* Control Panel flottant à droite */}
        <div className="control-panel">
          {/* Input Form */}
          <div className="panel-section">
            <h2>📝 Submit Message</h2>
            <form onSubmit={handleSubmit} className="input-form">
              <textarea
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Enter customer complaint or question..."
                disabled={isProcessing}
              />
              <button type="submit" disabled={isProcessing || !isConnected}>
                {isProcessing ? '⏳ Processing...' : '🚀 Submit'}
              </button>
            </form>
          </div>
          
          {/* Example Messages */}
          <div className="panel-section">
            <h2>💡 Quick Examples</h2>
            <div className="example-buttons">
              {EXAMPLES.map((example, index) => (
                <button
                  key={index}
                  className="example-btn"
                  onClick={() => selectExample(example)}
                  disabled={isProcessing}
                >
                  {example}
                </button>
              ))}
            </div>
          </div>
          
          {/* Loading State */}
          {isProcessing && (
            <div className="panel-section">
              <div className="loading">
                <div className="spinner"></div>
                <span>
                  {activeNode ? `Processing: ${activeNode.replace('_', ' ')}` : 'Processing...'}
                </span>
              </div>
            </div>
          )}
          
          {/* Response Display */}
          {response && !isProcessing && (
            <div className="panel-section">
              <h2>✅ Response</h2>
              <div className="response-display">
                <div className="response-content">
                  <div className="response-label">
                    Classification:
                    <span className={`classification-badge ${response.classification}`}>
                      {response.classification}
                    </span>
                  </div>
                  <div className="response-text">
                    {response.response}
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
