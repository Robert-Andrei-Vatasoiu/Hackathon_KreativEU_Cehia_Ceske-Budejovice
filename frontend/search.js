// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// Load stats on page load
document.addEventListener('DOMContentLoaded', () => {
    // loadStats(); // Removed - stats section no longer in UI
    
    // Setup search form
    document.getElementById('searchForm').addEventListener('submit', handleSearch);
});

// Load database statistics (disabled - UI elements removed)
async function loadStats() {
    // Function disabled since stats section was removed from UI
    return;
    /*
    try {
        const response = await fetch(`${API_BASE_URL}/stats`);
        const data = await response.json();
        
        if (data.error) {
            console.error('Stats error:', data.error);
            return;
        }
        
        document.getElementById('totalChunks').textContent = data.total_chunks || 0;
        document.getElementById('uniqueDocs').textContent = data.unique_documents || 0;
        
    } catch (error) {
        console.error('Failed to load stats:', error);
        document.getElementById('totalChunks').textContent = 'Error';
        document.getElementById('uniqueDocs').textContent = 'Error';
    }
    */
}

// Handle search form submission
async function handleSearch(e) {
    e.preventDefault();
    
    const query = document.getElementById('searchQuery').value.trim();
    const mode = 'fast'; // Default to fast mode
    const limit = 5; // Default to 5 results
    const threshold = 0.3; // Default threshold
    
    if (!query) return;
    
    // Show loading state
    showLoading(true);
    hideError();
    hideResults();
    
    try {
        let data;
        
        if (mode === 'fast') {
            data = await searchFast(query, limit, threshold);
        } else {
            data = await searchWithAI(query, limit, threshold);
        }
        
        displayResults(data, mode);
        
    } catch (error) {
        showError('Search failed: ' + error.message);
    } finally {
        showLoading(false);
    }
}

// Fast search (no AI)
async function searchFast(query, limit, threshold) {
    const url = `${API_BASE_URL}/querychroma?q=${encodeURIComponent(query)}&limit=${limit}&threshold=${threshold}`;
    const response = await fetch(url);
    
    if (!response.ok) {
        throw new Error('Search request failed');
    }
    
    return await response.json();
}

// AI-powered search
async function searchWithAI(query, limit, threshold) {
    const url = `${API_BASE_URL}/queryollama?q=${encodeURIComponent(query)}&limit=${limit}&threshold=${threshold}`;
    const response = await fetch(url);
    
    if (!response.ok) {
        throw new Error('Search request failed');
    }
    
    return await response.json();
}

// Display search results
function displayResults(data, mode) {
    const resultsSection = document.getElementById('resultsSection');
    const resultsList = document.getElementById('resultsList');
    const resultsCount = document.getElementById('resultsCount');
    const aiAnalysis = document.getElementById('aiAnalysis');
    
    // Show results section
    resultsSection.classList.remove('hidden');
    
    // Update count
    resultsCount.textContent = `${data.results_count || 0} results found`;
    
    // Clear previous results
    resultsList.innerHTML = '';
    
    // Check if no results
    if (!data.results || data.results.length === 0) {
        resultsList.innerHTML = '<div class="no-results">No results found. Try adjusting your search query or lowering the similarity threshold.</div>';
        aiAnalysis.classList.add('hidden');
        return;
    }
    
    // Display AI analysis if available
    if (mode === 'ai' && data.analysis) {
        displayAIAnalysis(data.analysis);
    } else {
        aiAnalysis.classList.add('hidden');
    }
    
    // Display each result
    data.results.forEach(result => {
        const resultCard = createResultCard(result);
        resultsList.appendChild(resultCard);
    });
}

// Create result card HTML
function createResultCard(result) {
    const card = document.createElement('div');
    card.className = 'result-card';
    
    const similarityPercent = (result.similarity_score * 100).toFixed(1);
    const similarityClass = result.similarity_score > 0.7 ? 'high' : result.similarity_score > 0.4 ? 'medium' : 'low';
    
    card.innerHTML = `
        <div class="result-header">
            <div class="result-title">
                <span class="result-rank">#${result.rank}</span>
                <h3>${escapeHtml(result.document_name)}</h3>
            </div>
            <div class="similarity-badge ${similarityClass}">
                ${similarityPercent}% match
            </div>
        </div>
        
        <div class="result-meta">
            <span class="meta-item">
                <strong>Type:</strong> ${escapeHtml(result.document_type)}
            </span>
            <span class="meta-item">
                <strong>Location:</strong> ${escapeHtml(result.location)}
            </span>
            <span class="meta-item">
                <strong>Language:</strong> ${escapeHtml(result.language)}
            </span>
        </div>
        
        ${result.summary !== 'N/A' ? `
            <div class="result-summary">
                <strong>Summary:</strong> ${escapeHtml(result.summary)}
            </div>
        ` : ''}
        
        ${result.topics !== 'N/A' ? `
            <div class="result-topics">
                <strong>Topics:</strong> ${escapeHtml(result.topics)}
            </div>
        ` : ''}
        
        <div class="result-preview">
            <strong>Text Preview:</strong>
            <p>${escapeHtml(result.text_preview)}</p>
        </div>
        
        <button class="btn-secondary show-full-text" onclick="toggleFullText('${result.id}')">
            Show Full Text
        </button>
        
        <div id="full-text-${result.id}" class="full-text hidden">
            <strong>Full Text:</strong>
            <p>${escapeHtml(result.full_text)}</p>
        </div>
    `;
    
    return card;
}

// Display AI analysis
function displayAIAnalysis(analysis) {
    const aiAnalysis = document.getElementById('aiAnalysis');
    const analysisContent = document.getElementById('analysisContent');
    
    aiAnalysis.classList.remove('hidden');
    
    try {
        // Try to parse the full_analysis as JSON
        const parsed = JSON.parse(analysis.full_analysis);
        
        let html = '';
        
        // Common Facts
        if (parsed.common_facts && parsed.common_facts.length > 0) {
            html += '<div class="analysis-section"><h4>Common Facts</h4><ul>';
            parsed.common_facts.forEach(item => {
                html += `<li><strong>${escapeHtml(item.fact)}</strong><br>`;
                html += `<small>Found in: ${item.documents.join(', ')}</small></li>`;
            });
            html += '</ul></div>';
        }
        
        // Contradictions
        if (parsed.contradictions && parsed.contradictions.length > 0) {
            html += '<div class="analysis-section"><h4>Contradictions</h4><ul>';
            parsed.contradictions.forEach(item => {
                html += `<li><strong>${escapeHtml(item.contradiction)}</strong><br>`;
                html += `<small>${item.documents.join(' vs ')}</small></li>`;
            });
            html += '</ul></div>';
        }
        
        if (!html) {
            html = '<p>No significant patterns or contradictions found.</p>';
        }
        
        analysisContent.innerHTML = html;
        
    } catch (e) {
        // If parsing fails, show raw text
        analysisContent.innerHTML = `<pre>${escapeHtml(analysis.full_analysis)}</pre>`;
    }
}

// Toggle full text visibility
function toggleFullText(id) {
    const fullTextDiv = document.getElementById(`full-text-${id}`);
    const button = event.target;
    
    if (fullTextDiv.classList.contains('hidden')) {
        fullTextDiv.classList.remove('hidden');
        button.textContent = 'Hide Full Text';
    } else {
        fullTextDiv.classList.add('hidden');
        button.textContent = 'Show Full Text';
    }
}

// Show/hide loading state
function showLoading(show) {
    const btnText = document.getElementById('searchBtnText');
    const loader = document.getElementById('searchLoader');
    const submitBtn = document.querySelector('#searchForm button[type="submit"]');
    
    if (show) {
        btnText.classList.add('hidden');
        loader.classList.remove('hidden');
        submitBtn.disabled = true;
    } else {
        btnText.classList.remove('hidden');
        loader.classList.add('hidden');
        submitBtn.disabled = false;
    }
}

// Show error message
function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.textContent = message;
    errorDiv.classList.remove('hidden');
}

// Hide error message
function hideError() {
    document.getElementById('errorMessage').classList.add('hidden');
}

// Hide results
function hideResults() {
    document.getElementById('resultsSection').classList.add('hidden');
}

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
