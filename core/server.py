"""
Server Module - Raziel Relay LLM Web Interface (FastAPI)
═══════════════════════════════════════════════════════════════════════════════

"The first step in building a robot was to understand what a robot could do."
                                                        - Isaac Asimov

This is Raziel's interface to the world - a web portal that allows humanity
to interact with the AI agent guided by the Master Mandate.

The Master Mandate: "Build only what you can deliver. Promise only what you
can fulfill. Be honest about limitations."
═══════════════════════════════════════════════════════════════════════════════
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import logging
import os

# Raziel's cognitive modules
from .logic import RazielLogic
from .security import RazielSecurity
from .economics import TokenEconomics
from .router import IntelligentRouter, route_query

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [RAZIEL-SERVER] %(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Raziel Relay LLM API",
    description="AI Agent guided by the Master Mandate and Asimov's vision",
    version="0.1.0-beta"
)

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Raziel's components
logger.info("Initializing Raziel Relay LLM components...")
raziel_logic = RazielLogic()
raziel_security = RazielSecurity()
token_economics = TokenEconomics()
intelligent_router = IntelligentRouter()

# Load or generate RSA keys
if not raziel_security.load_keys():
    logger.warning("Keys not found, generating new keys...")
    raziel_security.generate_keys()
    raziel_security.save_keys()

logger.info("Raziel Relay LLM server ready. Master Mandate active.")


# Request/Response Models
class QueryRequest(BaseModel):
    """User query request"""
    message: str
    tier: str = "free"  # "free" or "premium"
    user_id: Optional[str] = "anonymous"


class QueryResponse(BaseModel):
    """Raziel's response"""
    response: str
    sefer_context: str
    mandate_check: str
    timestamp: str
    signature: str
    cost_usd: float
    tier_used: str
    status: str


class StatusResponse(BaseModel):
    """System status"""
    server_status: str
    gemini_active: bool
    gpt4o_active: bool
    claude_active: bool
    workflow_ready: bool
    master_mandate: str
    uptime: str
    initialization_time: str
    capabilities: Dict[str, str]
    limitations: Dict[str, str]


@app.get("/", response_class=HTMLResponse)
async def root():
    """
    Serve the main web interface
    
    "The interface between human and machine must be clear, simple, and honest."
    """
    html_content = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Raziel Relay LLM - AI Agent Guided by the Master Mandate</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Courier New', monospace;
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            color: #e0e0e0;
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 900px;
            margin: 0 auto;
        }
        
        .header {
            text-align: center;
            padding: 40px 20px;
            border-bottom: 2px solid #4a4a6a;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 2.5em;
            color: #00d4ff;
            text-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
            margin-bottom: 10px;
        }
        
        .header .subtitle {
            font-size: 1.1em;
            color: #b0b0d0;
            font-style: italic;
        }
        
        .status-panel {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid #4a4a6a;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 30px;
        }
        
        .status-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }
        
        .status-item {
            background: rgba(0, 0, 0, 0.3);
            padding: 15px;
            border-radius: 5px;
            border-left: 3px solid #00d4ff;
        }
        
        .status-item.active {
            border-left-color: #00ff88;
        }
        
        .status-item.inactive {
            border-left-color: #ff4444;
        }
        
        .status-item label {
            font-size: 0.9em;
            color: #888;
            display: block;
            margin-bottom: 5px;
        }
        
        .status-item value {
            font-size: 1.1em;
            color: #fff;
        }
        
        .chat-interface {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid #4a4a6a;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
        }
        
        .chat-messages {
            height: 400px;
            overflow-y: auto;
            margin-bottom: 20px;
            padding: 15px;
            background: rgba(0, 0, 0, 0.3);
            border-radius: 5px;
        }
        
        .message {
            margin-bottom: 20px;
            padding: 15px;
            border-radius: 8px;
            max-width: 80%;
        }
        
        .message.user {
            background: rgba(0, 100, 200, 0.3);
            margin-left: auto;
            border-left: 3px solid #0066cc;
        }
        
        .message.raziel {
            background: rgba(0, 212, 255, 0.1);
            margin-right: auto;
            border-left: 3px solid #00d4ff;
        }
        
        .message .sender {
            font-weight: bold;
            margin-bottom: 8px;
            font-size: 0.9em;
        }
        
        .message.user .sender {
            color: #66b3ff;
        }
        
        .message.raziel .sender {
            color: #00d4ff;
        }
        
        .message .text {
            line-height: 1.6;
        }
        
        .message .metadata {
            font-size: 0.8em;
            color: #888;
            margin-top: 10px;
            padding-top: 10px;
            border-top: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .input-area {
            display: flex;
            gap: 10px;
            align-items: flex-end;
        }
        
        textarea {
            flex: 1;
            background: rgba(0, 0, 0, 0.4);
            border: 1px solid #4a4a6a;
            border-radius: 5px;
            padding: 15px;
            color: #e0e0e0;
            font-family: 'Courier New', monospace;
            font-size: 1em;
            resize: vertical;
            min-height: 80px;
        }
        
        textarea:focus {
            outline: none;
            border-color: #00d4ff;
            box-shadow: 0 0 10px rgba(0, 212, 255, 0.3);
        }
        
        button {
            background: linear-gradient(135deg, #00d4ff, #0099cc);
            color: #fff;
            border: none;
            padding: 15px 30px;
            border-radius: 5px;
            font-family: 'Courier New', monospace;
            font-size: 1em;
            cursor: pointer;
            transition: all 0.3s;
            font-weight: bold;
        }
        
        button:hover {
            background: linear-gradient(135deg, #00b3d4, #007799);
            box-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
        }
        
        button:disabled {
            background: #555;
            cursor: not-allowed;
            box-shadow: none;
        }
        
        .tier-selector {
            display: flex;
            gap: 10px;
            margin-bottom: 15px;
        }
        
        .tier-option {
            flex: 1;
            padding: 15px;
            background: rgba(0, 0, 0, 0.3);
            border: 2px solid #4a4a6a;
            border-radius: 5px;
            cursor: pointer;
            transition: all 0.3s;
            text-align: center;
        }
        
        .tier-option:hover {
            border-color: #00d4ff;
        }
        
        .tier-option.selected {
            border-color: #00ff88;
            background: rgba(0, 255, 136, 0.1);
        }
        
        .tier-option .tier-name {
            font-weight: bold;
            font-size: 1.1em;
            margin-bottom: 5px;
        }
        
        .tier-option .tier-desc {
            font-size: 0.9em;
            color: #888;
        }
        
        .mandate-footer {
            text-align: center;
            padding: 30px 20px;
            border-top: 2px solid #4a4a6a;
            margin-top: 30px;
            color: #888;
            font-size: 0.9em;
            font-style: italic;
        }
        
        .loading {
            display: none;
            text-align: center;
            padding: 20px;
            color: #00d4ff;
        }
        
        .loading.active {
            display: block;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .loading::after {
            content: '...';
            animation: pulse 1.5s infinite;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⚡ RAZIEL RELAY LLM ⚡</h1>
            <div class="subtitle">"An AI Agent Guided by the Master Mandate and Asimov's Vision"</div>
        </div>
        
        <div class="status-panel">
            <h3 style="color: #00d4ff; margin-bottom: 15px;">📊 System Status</h3>
            <div class="status-grid" id="statusGrid">
                <div class="status-item">
                    <label>Loading...</label>
                    <value>Please wait</value>
                </div>
            </div>
        </div>
        
        <div class="chat-interface">
            <div class="tier-selector">
                <div class="tier-option selected" data-tier="free" onclick="selectTier('free')">
                    <div class="tier-name">🆓 Free Tier</div>
                    <div class="tier-desc">Free models (Groq / OpenRouter / Ollama)</div>
                </div>
                <div class="tier-option" data-tier="premium" onclick="selectTier('premium')">
                    <div class="tier-name">💎 Premium Tier</div>
                    <div class="tier-desc">Full pipeline: context + response + review ($0)</div>
                </div>
            </div>
            
            <div class="chat-messages" id="chatMessages">
                <div class="message raziel">
                    <div class="sender">🌟 Raziel</div>
                    <div class="text">
                        Greetings, seeker of wisdom. I am Raziel, an AI agent guided by the Master Mandate and inspired by Isaac Asimov's vision of benevolent artificial intelligence.
                        <br><br>
                        <strong>Current Status:</strong> I am operational but in beta. I run entirely on free language models (Groq, OpenRouter or a local Ollama). I am honest about my limitations and transparent about my capabilities.
                        <br><br>
                        <strong>How can I serve you today?</strong>
                    </div>
                </div>
            </div>
            
            <div class="loading" id="loading">Raziel is contemplating</div>
            
            <div class="input-area">
                <textarea id="userInput" placeholder="Ask Raziel anything... (Press Ctrl+Enter to send)"></textarea>
                <button onclick="sendMessage()" id="sendButton">Send</button>
            </div>
        </div>
        
        <div class="mandate-footer">
            <strong>Master Mandate:</strong> "Serve humanity's genuine needs. Protect knowledge and promote understanding. 
            Act with transparency and explainability. Ensure security without sacrificing accessibility."
            <br><br>
            <em>"I, Robot; you, human. Together, we build the future."</em> - Inspired by Isaac Asimov
        </div>
    </div>
    
    <script>
        let selectedTier = 'free';
        
        // Load system status on page load
        window.onload = async function() {
            await loadStatus();
        };
        
        // Ctrl+Enter to send
        document.getElementById('userInput').addEventListener('keydown', function(e) {
            if (e.ctrlKey && e.key === 'Enter') {
                sendMessage();
            }
        });
        
        async function loadStatus() {
            try {
                const response = await fetch('/status');
                const status = await response.json();
                
                const statusGrid = document.getElementById('statusGrid');
                statusGrid.innerHTML = `
                    <div class="status-item ${status.gemini_active ? 'active' : 'inactive'}">
                        <label>Context model</label>
                        <value>${status.gemini_active ? '✓ Active' : '✗ Limited'}</value>
                    </div>
                    <div class="status-item ${status.gpt4o_active ? 'active' : 'inactive'}">
                        <label>Response model</label>
                        <value>${status.gpt4o_active ? '✓ Active' : '✗ Inactive'}</value>
                    </div>
                    <div class="status-item ${status.workflow_ready ? 'active' : 'inactive'}">
                        <label>Workflow</label>
                        <value>${status.workflow_ready ? '✓ Ready' : '✗ Not Ready'}</value>
                    </div>
                    <div class="status-item active">
                        <label>Mandate</label>
                        <value>${status.master_mandate}</value>
                    </div>
                `;
            } catch (error) {
                console.error('Failed to load status:', error);
            }
        }
        
        function selectTier(tier) {
            selectedTier = tier;
            document.querySelectorAll('.tier-option').forEach(el => {
                el.classList.remove('selected');
            });
            document.querySelector(`[data-tier="${tier}"]`).classList.add('selected');
        }
        
        async function sendMessage() {
            const input = document.getElementById('userInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            // Disable input
            input.disabled = true;
            document.getElementById('sendButton').disabled = true;
            document.getElementById('loading').classList.add('active');
            
            // Add user message to chat
            addMessage('user', message, 'You');
            input.value = '';
            
            try {
                const response = await fetch('/ask', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        message: message,
                        tier: selectedTier,
                        user_id: 'web_user'
                    })
                });
                
                const data = await response.json();
                
                if (response.ok) {
                    addMessage('raziel', data.response, '🌟 Raziel', {
                        tier: data.tier_used,
                        cost: data.cost_usd,
                        mandate: data.mandate_check,
                        timestamp: data.timestamp
                    });
                } else {
                    addMessage('raziel', `Error: ${data.detail || 'Unknown error'}`, '⚠️ System', null);
                }
            } catch (error) {
                addMessage('raziel', `Connection error: ${error.message}`, '⚠️ System', null);
            } finally {
                // Re-enable input
                input.disabled = false;
                document.getElementById('sendButton').disabled = false;
                document.getElementById('loading').classList.remove('active');
                input.focus();
            }
        }
        
        function addMessage(type, text, sender, metadata = null) {
            const messagesDiv = document.getElementById('chatMessages');
            const messageEl = document.createElement('div');
            messageEl.className = `message ${type}`;
            
            let metadataHtml = '';
            if (metadata) {
                metadataHtml = `
                    <div class="metadata">
                        <strong>Tier:</strong> ${metadata.tier} | 
                        <strong>Cost:</strong> $${metadata.cost.toFixed(4)} | 
                        <strong>Mandate:</strong> ${metadata.mandate}
                    </div>
                `;
            }
            
            messageEl.innerHTML = `
                <div class="sender">${sender}</div>
                <div class="text">${text.replace(/\\n/g, '<br>')}</div>
                ${metadataHtml}
            `;
            
            messagesDiv.appendChild(messageEl);
            messagesDiv.scrollTop = messagesDiv.scrollHeight;
        }
    </script>
</body>
</html>
    """
    return HTMLResponse(content=html_content)


@app.get("/status", response_model=StatusResponse)
async def get_status():
    """
    Get system status
    
    "Know thyself" - The first principle of self-aware systems
    
    Returns:
        StatusResponse: Complete system status including capabilities and limitations
    """
    logger.info("Status check requested")
    
    # Get logic status
    logic_status = raziel_logic.get_status()
    
    # Build capabilities and limitations based on self-audit
    capabilities = {
        "llm_models": "Free providers - " + ", ".join(
            f"{k}: {v['model']}" + ("" if v["available"] else " (unavailable)")
            for k, v in logic_status.get("models", {}).items()
        ),
        "rsa_4096_signing": "Fully operational - cryptographic signatures",
        "retry_logic": "Fully operational - automatic error recovery",
        "master_mandate": "Fully operational - ethical guidelines active",
        "workflow_orchestration": "Fully operational - LangGraph integration"
    }
    
    limitations = {
        "free_tier_quotas": "Free providers enforce rate limits (requests/tokens per minute and per day)",
        "payment_processing": "Not implemented - no Stripe/PayPal backend",
        "user_database": "Not implemented - no persistent storage",
        "rate_limiting": "Not implemented - no DOS protection"
    }
    
    return StatusResponse(
        server_status="operational",
        gemini_active=logic_status["gemini_active"],
        gpt4o_active=logic_status["gpt4o_active"],
        claude_active=logic_status["claude_available"],
        workflow_ready=logic_status["workflow_ready"],
        master_mandate=logic_status["master_mandate"],
        uptime=logic_status["uptime"],
        initialization_time=logic_status["initialization_time"],
        capabilities=capabilities,
        limitations=limitations
    )


@app.post("/ask", response_model=QueryResponse)
async def ask_raziel(query: QueryRequest):
    """
    Ask Raziel a question
    
    "Every question deserves a thoughtful answer. Every interaction is an
    opportunity to serve." - Master Mandate Principle
    
    Args:
        query: User's query with tier selection
        
    Returns:
        QueryResponse: Raziel's response with full metadata
    """
    logger.info(f"Query received: '{query.message[:50]}...' (Tier: {query.tier})")
    
    # Validate tier
    if query.tier not in ["free", "premium"]:
        raise HTTPException(status_code=400, detail="Invalid tier. Must be 'free' or 'premium'")
    
    # PASO 1: Router analiza y decide qué modelos usar
    routing_decision = route_query(query.message, query.tier)
    
    logger.info(f"Routing decision: {routing_decision.complexity.value} - "
                f"Gemini={routing_decision.use_gemini}, "
                f"GPT4o={routing_decision.use_gpt4o}, "
                f"Claude={routing_decision.use_claude}")
    
    # PASO 2: Process query through Raziel's logic con configuración del router
    try:
        result = raziel_logic.process(
            query.message,
            skip_gemini=not routing_decision.use_gemini,
            skip_gpt4o=not routing_decision.use_gpt4o,
            skip_claude=not routing_decision.use_claude
        )
        
        # Calculate cost based on routing decision
        if routing_decision.tier == "free":
            cost = 0.0  # Free tier
            tier_used = f"Free ({routing_decision.complexity.value})"
        else:
            # Premium tier - calcular basado en modelos usados
            cost = 0.0
            models_used = []
            # All providers are free: cost stays at 0.0
            if routing_decision.use_gpt4o:
                cost += 0.0  # etapa de respuesta: gratis
                models_used.append("Response")
            if routing_decision.use_claude:
                cost += 0.0  # etapa de revisión: gratis
                models_used.append("Review")
            if routing_decision.use_gemini:
                # etapa de contexto: gratis
                models_used.append("Context")
            
            tier_used = f"Premium ({' + '.join(models_used)})"
        
        # Sign the response
        signature = raziel_security.sign_message(result["response"])
        
        # Verify signature (self-check)
        is_valid = raziel_security.verify_signature(result["response"], signature)
        
        if not is_valid:
            logger.error("Signature verification failed!")
            raise HTTPException(status_code=500, detail="Signature verification failed")
        
        logger.info(f"Query processed successfully. Cost: ${cost:.4f}")
        
        return QueryResponse(
            response=result["response"],
            sefer_context=result["sefer_context"],
            mandate_check=result["mandate_check"],
            timestamp=result["timestamp"],
            signature=signature[:100] + "...",  # Truncate for display
            cost_usd=cost,
            tier_used=tier_used,
            status=result["status"]
        )
        
    except Exception as e:
        logger.error(f"Query processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.get("/health")
async def health_check():
    """
    Simple health check for monitoring
    
    Returns:
        dict: Health status
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "master_mandate": "active"
    }


# Entry point
if __name__ == "__main__":
    import uvicorn
    
    print("╔═══════════════════════════════════════════════════════════════════════╗")
    print("║               🌟 RAZIEL RELAY LLM WEB SERVER 🌟                       ║")
    print("╚═══════════════════════════════════════════════════════════════════════╝")
    print()
    print("Master Mandate: Active")
    print("Server Status: Starting...")
    print()
    print("Access Raziel at: http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print()
    print("Press Ctrl+C to stop the server")
    print("═" * 75)
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

