// ===== Configuration =====
const API_BASE_URL = 'http://127.0.0.1:8000';

// ===== Tab Management =====
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.getAttribute('data-tab');
        
        // Hide all tabs
        document.querySelectorAll('.tab-content').forEach(tab => {
            tab.classList.remove('active');
        });
        
        // Remove active class from all buttons
        document.querySelectorAll('.tab-btn').forEach(b => {
            b.classList.remove('active');
        });
        
        // Show selected tab
        document.getElementById(tabName).classList.add('active');
        btn.classList.add('active');
    });
});

// ===== Analyze Business Form =====
document.getElementById('analyzeForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const businessName = document.getElementById('businessName').value;
    const location = document.getElementById('location').value;
    const aspect = document.getElementById('aspect').value;
    
    const resultsDiv = document.getElementById('analyzeResults');
    const spinner = document.getElementById('loadingSpinner');
    const reportContent = document.getElementById('reportContent');
    
    resultsDiv.classList.remove('hidden');
    spinner.classList.remove('hidden');
    reportContent.innerHTML = '';
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                business_name: businessName,
                location: location,
                aspect: aspect || null
            })
        });
        
        const data = await response.json();
        spinner.classList.add('hidden');
        
        if (data.success) {
            displayReport(data.data, reportContent);
        } else {
            reportContent.innerHTML = `<div class="error-message">Error: ${data.data.error || 'Unknown error'}</div>`;
            if (data.data.message) {
                reportContent.innerHTML += `<p>${data.data.message}</p>`;
            }
        }
    } catch (error) {
        spinner.classList.add('hidden');
        reportContent.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
});

// ===== Display Report =====
function displayReport(report, container) {
    let html = '<div class="report-card">';
    
    // Title and sentiment
    html += `<h2>${report.business_name}`;
    if (report.location) html += ` - ${report.location}`;
    
    const sentimentClass = `sentiment-${report.overall_sentiment.toLowerCase()}`;
    html += `<span class="sentiment-badge ${sentimentClass}">${report.overall_sentiment}</span></h2>`;
    
    // Sentiment Analysis
    if (report.sentiment_analysis) {
        html += '<div class="report-section">';
        html += '<h3>📊 Sentiment Analysis</h3>';
        html += `<p>${report.sentiment_analysis.summary}</p>`;
        html += '</div>';
    }
    
    // Pros
    if (report.pros && report.pros.length > 0) {
        html += '<div class="report-section">';
        html += '<h3>✅ Pros</h3>';
        html += '<ul>';
        report.pros.forEach(pro => {
            html += `<li class="pros">${pro}</li>`;
        });
        html += '</ul>';
        html += '</div>';
    }
    
    // Cons
    if (report.cons && report.cons.length > 0) {
        html += '<div class="report-section">';
        html += '<h3>❌ Cons</h3>';
        html += '<ul>';
        report.cons.forEach(con => {
            html += `<li class="cons">${con}</li>`;
        });
        html += '</ul>';
        html += '</div>';
    }
    
    // Common Themes
    if (report.common_themes && report.common_themes.length > 0) {
        html += '<div class="report-section">';
        html += '<h3>🏷️ Common Themes</h3>';
        html += '<ul>';
        report.common_themes.forEach(theme => {
            html += `<li>${theme}</li>`;
        });
        html += '</ul>';
        html += '</div>';
    }
    
    // Safety Alerts
    if (report.safety_alerts && report.safety_alerts.length > 0) {
        html += '<div class="report-section">';
        html += '<h3>⚠️ Safety & Alerts</h3>';
        html += '<ul>';
        report.safety_alerts.forEach(alert => {
            html += `<li>${alert}</li>`;
        });
        html += '</ul>';
        html += '</div>';
    }
    
    // Recommendation
    if (report.recommendation) {
        html += `<div class="recommendation">${report.recommendation}</div>`;
    }
    
    html += '</div>';
    container.innerHTML = html;
}

// ===== Search Top Businesses Form =====
document.getElementById('searchForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const category = document.getElementById('category').value;
    const city = document.getElementById('city').value;
    
    const resultsDiv = document.getElementById('searchResults');
    const businessesList = document.getElementById('businessesList');
    
    resultsDiv.classList.remove('hidden');
    businessesList.innerHTML = '<div class="spinner"></div>';
    
    try {
        const response = await fetch(
            `${API_BASE_URL}/api/search-top-businesses?category=${encodeURIComponent(category)}&city=${encodeURIComponent(city)}`
        );
        
        const data = await response.json();
        
        if (data.success) {
            displayBusinesses(data.data, businessesList);
        } else {
            businessesList.innerHTML = `<div class="error-message">Error: ${data.data.error || 'No results'}</div>`;
        }
    } catch (error) {
        businessesList.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
});

// ===== Display Businesses =====
function displayBusinesses(data, container) {
    let html = '';
    
    const results = data.local_results || data.organic_results || [];
    
    if (results.length === 0) {
        container.innerHTML = '<p>No businesses found.</p>';
        return;
    }
    
    results.forEach(biz => {
        html += '<div class="business-card">';
        html += `<h3>${biz.title || biz.name || 'Unknown'}</h3>`;
        html += `<p><strong>Address:</strong> ${biz.address || 'N/A'}</p>`;
        
        if (biz.rating) {
            html += `<p class="rating">⭐ ${biz.rating}/5.0`;
            if (biz.review_count) html += ` (${biz.review_count} reviews)`;
            html += '</p>';
        }
        
        if (biz.snippet) {
            html += `<p>${biz.snippet.substring(0, 100)}...</p>`;
        }
        
        html += '</div>';
    });
    
    container.innerHTML = html;
}

// ===== Knowledge Base: Status =====
document.getElementById('kbStatusBtn').addEventListener('click', async () => {
    try {
        const response = await fetch(`${API_BASE_URL}/api/knowledge-base/status`);
        const data = await response.json();
        
        const resultDiv = document.getElementById('kbStatusResult');
        resultDiv.classList.remove('hidden');
        
        if (data.success) {
            const status = data.data;
            resultDiv.innerHTML = `
                <div class="success-message">
                    <p><strong>Status:</strong> ${status.status}</p>
                    <p><strong>Documents:</strong> ${status.document_count}</p>
                    <p><strong>Storage:</strong> ${status.storage_type}</p>
                </div>
            `;
        } else {
            resultDiv.innerHTML = `<div class="error-message">Error: ${data.data}</div>`;
        }
    } catch (error) {
        document.getElementById('kbStatusResult').innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
});

// ===== Knowledge Base: Build Index =====
document.getElementById('buildIndexBtn').addEventListener('click', async () => {
    try {
        const response = await fetch(`${API_BASE_URL}/api/knowledge-base`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                operation: 'build',
                corpus_path: 'data/'
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert(`✅ Built index!\nFiles: ${data.data.files_processed}\nChunks: ${data.data.chunks_added}`);
        } else {
            alert(`❌ Error: ${data.data.message || data.data}`);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
});

// ===== Knowledge Base: Upload Files =====
document.getElementById('uploadForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const files = document.getElementById('fileUpload').files;
    
    if (files.length === 0) {
        alert('Please select files to upload');
        return;
    }
    
    const formData = new FormData();
    for (let file of files) {
        formData.append('files', file);
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/upload-documents`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert(`✅ Uploaded!\nFiles: ${data.files_uploaded}\nChunks: ${data.chunks_added}`);
            document.getElementById('fileUpload').value = '';
        } else {
            alert(`❌ Error: ${data.error || 'Upload failed'}`);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
});

// ===== Knowledge Base: Search =====
document.getElementById('kbSearchForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const query = document.getElementById('kbQuery').value;
    
    if (!query) {
        alert('Please enter a search query');
        return;
    }
    
    const resultsDiv = document.getElementById('kbResults');
    const resultsList = document.getElementById('kbResultsList');
    
    resultsDiv.classList.remove('hidden');
    resultsList.innerHTML = '<div class="spinner"></div>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/knowledge-base`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                operation: 'search',
                query: query
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            let html = `<p><strong>Query:</strong> ${data.data.query}</p>`;
            html += `<p><strong>Results:</strong> ${data.data.count} found</p>`;
            
            if (data.data.results && data.data.results.length > 0) {
                html += '<div class="results-list">';
                data.data.results.forEach((result, i) => {
                    html += `
                        <div class="result-item" style="background: #f9f9f9; padding: 12px; margin: 8px 0; border-radius: 6px;">
                            <p><strong>${i + 1}.</strong> ${result.snippet || result}</p>
                            <small style="color: #999;">${result.source || 'knowledge_base'}</small>
                        </div>
                    `;
                });
                html += '</div>';
            }
            
            resultsList.innerHTML = html;
        } else {
            resultsList.innerHTML = `<div class="error-message">Error: ${data.data.error || 'No results'}</div>`;
        }
    } catch (error) {
        resultsList.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
});
