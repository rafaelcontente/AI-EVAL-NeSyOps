// AI EVAL Dashboard - Main Application Logic

class EvaluatorApp {
    constructor() {
        this.form = document.getElementById('evalForm');
        this.resultsSection = document.getElementById('results');
        this.resultContent = document.getElementById('resultContent');
        this.historyList = document.getElementById('historyList');
        this.providerSelect = document.getElementById('provider');
        
        this.init();
    }
    
    async init() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        await this.loadProviders();
        await this.loadMcpStats();
        await this.loadHistory();
        
        // Auto-refresh history every 5 seconds
        setInterval(() => this.loadHistory(), 5000);
        setInterval(() => this.loadMcpStats(), 5000);
    }
    
    async loadProviders() {
        try {
            const response = await fetch('/api/providers');
            if (!response.ok) {
                throw new Error('Failed to load providers');
            }
            
            const data = await response.json();
            this.providerSelect.innerHTML = '';
            
            // Add default option
            const defaultOption = document.createElement('option');
            defaultOption.value = '';
            defaultOption.textContent = 'Escolhe um provider...';
            this.providerSelect.appendChild(defaultOption);
            
            // Add available providers
            if (data.available && data.available.length > 0) {
                data.available.forEach(providerName => {
                    const provider = data.configured[providerName];
                    if (provider && provider.enabled) {
                        const option = document.createElement('option');
                        option.value = providerName;
                        option.textContent = `${providerName} (${provider.model})`;
                        if (providerName === data.default) {
                            option.selected = true;
                        }
                        this.providerSelect.appendChild(option);
                    }
                });
            }
            
        } catch (error) {
            this.providerSelect.innerHTML = '<option value="">Erro ao carregar providers</option>';
            console.error('Error loading providers:', error);
        }
    }
    
    async handleSubmit(e) {
        e.preventDefault();
        
        const formData = new FormData(this.form);
        const data = {
            question: formData.get('question'),
            response: formData.get('response') || null,
            expected_answer: formData.get('expected') || null,
            domain: formData.get('domain'),
            provider: formData.get('provider') || null
        };
        
        // Show loading state
        this.resultsSection.style.display = 'block';
        this.resultContent.innerHTML = '<div class="loading">A avaliar</div>';
        
        try {
            const response = await fetch('/api/evaluate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const result = await response.json();
            this.displayResult(result);
            await this.loadHistory();
            
        } catch (error) {
            this.resultContent.innerHTML = `
                <div class="result-card rejected">
                    <div class="result-header">
                        <span class="verdict rejected">ERRO</span>
                    </div>
                    <p>Falha ao avaliar: ${error.message}</p>
                </div>
            `;
        }
    }
    
    displayResult(result) {
        const metrics = result.metrics || {};
        const verdict = metrics.verdict || 'UNKNOWN';
        const confidence = metrics.confidence || 0;
        const isApproved = verdict === 'APPROVED';
        
        const verdictClass = isApproved ? 'approved' : 'rejected';
        const verdictText = isApproved ? '✅ APROVADO' : '❌ REJEITADO';
        
        this.resultContent.innerHTML = `
            <div class="result-card ${verdictClass}">
                <div class="result-header">
                    <span class="verdict ${verdictClass}">${verdictText}</span>
                    <span class="confidence">Confiança: ${(confidence * 100).toFixed(1)}%</span>
                </div>
                
                <div class="result-info">
                    <p><strong>Provider:</strong> ${result.provider || 'N/A'}</p>
                    <p><strong>Pergunta:</strong> ${result.question || 'N/A'}</p>
                    <p><strong>Resposta:</strong> ${result.answer || 'N/A'}</p>
                    ${result.expected_answer ? `<p><strong>Esperado:</strong> ${result.expected_answer}</p>` : ''}
                </div>
                
                <div class="result-metrics">
                    <div class="metric">
                        <div class="metric-value">${metrics.semantic_score || 0}/10</div>
                        <div class="metric-label">Semântica</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">${metrics.factual_score || 0}/10</div>
                        <div class="metric-label">Factos</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">${metrics.coherence_score || 0}/10</div>
                        <div class="metric-label">Coerência</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">${metrics.grounding_score || 0}/10</div>
                        <div class="metric-label">Grounding</div>
                    </div>
                </div>
            </div>
        `;
        
        // Scroll to results
        this.resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
    
    async loadMcpStats() {
        try {
            const response = await fetch('/api/mcp-stats');
            if (!response.ok) {
                document.getElementById('mcpStats').innerHTML = '<p>Estatísticas não disponíveis</p>';
                return;
            }
            
            const stats = await response.json();
            const callsByTool = stats.calls_by_tool || {};
            
            let toolsHtml = '';
            for (const [tool, count] of Object.entries(callsByTool)) {
                toolsHtml += `<div class="metric"><div class="metric-value">${count}</div><div class="metric-label">${tool}</div></div>`;
            }
            
            if (!toolsHtml) {
                toolsHtml = '<p>Sem chamadas registadas</p>';
            }
            
            document.getElementById('mcpStats').innerHTML = `
                <div class="result-metrics">
                    <div class="metric">
                        <div class="metric-value">${stats.total_calls || 0}</div>
                        <div class="metric-label">Total Chamadas</div>
                    </div>
                    ${toolsHtml}
                </div>
                <p style="margin-top: 1rem; color: #a1a1aa; font-size: 0.875rem;">
                    <strong>Servidor iniciado:</strong> ${stats.started_at ? new Date(stats.started_at).toLocaleString('pt-PT') : 'N/A'}
                    ${stats.last_call ? ` | <strong>Última chamada:</strong> ${stats.last_call.tool} às ${new Date(stats.last_call.timestamp).toLocaleTimeString('pt-PT')}` : ''}
                </p>
            `;
            
        } catch (error) {
            document.getElementById('mcpStats').innerHTML = '<p>Erro ao carregar estatísticas</p>';
        }
    }
    
    async loadHistory() {
        try {
            const response = await fetch('/api/audit');
            if (!response.ok) {
                this.historyList.innerHTML = '<p>Sem histórico disponível</p>';
                return;
            }
            
            const audit = await response.json();
            
            if (!audit.entries || audit.entries.length === 0) {
                this.historyList.innerHTML = '<p>Ainda não há avaliações registadas</p>';
                return;
            }
            
            const recentEntries = audit.entries.slice(-10).reverse();
            
            this.historyList.innerHTML = recentEntries.map(entry => `
                <div class="result-card">
                    <div class="result-header">
                        <strong>${entry.question || 'Sem pergunta'}</strong>
                        <span class="confidence">${new Date(entry.timestamp).toLocaleString('pt-PT')}</span>
                    </div>
                    <p><strong>Veredito:</strong> ${entry.verdict || 'N/A'}</p>
                    <p><strong>Resposta:</strong> ${entry.response ? entry.response.substring(0, 100) + '...' : 'N/A'}</p>
                </div>
            `).join('');
            
        } catch (error) {
            this.historyList.innerHTML = '<p>Erro ao carregar histórico</p>';
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new EvaluatorApp();
});
