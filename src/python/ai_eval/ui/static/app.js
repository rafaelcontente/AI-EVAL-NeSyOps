// AI EVAL Dashboard - Main Application Logic

class EvaluatorApp {
    constructor() {
        this.form = document.getElementById('evalForm');
        this.resultsSection = document.getElementById('results');
        this.resultContent = document.getElementById('resultContent');
        this.historyList = document.getElementById('historyList');
        
        this.init();
    }
    
    init() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        this.loadHistory();
    }
    
    async handleSubmit(e) {
        e.preventDefault();
        
        const formData = new FormData(this.form);
        const data = {
            question: formData.get('question'),
            response: formData.get('response'),
            expected_answer: formData.get('expected') || null,
            domain: formData.get('domain')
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
            this.loadHistory();
            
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
        const verdict = result.verdict || 'UNKNOWN';
        const confidence = result.confidence || 0;
        const isApproved = verdict === 'APPROVED';
        
        const verdictClass = isApproved ? 'approved' : 'rejected';
        const verdictText = isApproved ? '✅ APROVADO' : '❌ REJEITADO';
        
        this.resultContent.innerHTML = `
            <div class="result-card ${verdictClass}">
                <div class="result-header">
                    <span class="verdict ${verdictClass}">${verdictText}</span>
                    <span class="confidence">Confiança: ${(confidence * 100).toFixed(1)}%</span>
                </div>
                
                <div class="result-metrics">
                    <div class="metric">
                        <div class="metric-value">${result.semantic_score || 0}/10</div>
                        <div class="metric-label">Semântica</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">${result.factual_score || 0}/10</div>
                        <div class="metric-label">Factos</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">${result.coherence_score || 0}/10</div>
                        <div class="metric-label">Coerência</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">${result.grounding_score || 0}/10</div>
                        <div class="metric-label">Grounding</div>
                    </div>
                </div>
            </div>
        `;
        
        // Scroll to results
        this.resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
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
