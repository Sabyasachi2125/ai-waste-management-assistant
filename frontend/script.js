/**
 * Frontend JavaScript for AI Waste Management & Recycling Assistant
 * Handles user interactions, API calls, and UI updates
 */

// Global variables
const API_BASE_URL = 'http://localhost:8000';
let userStats = {
    points: 0,
    streak: 0,
    itemsAnalyzed: 0,
    userId: 'user_' + Date.now() // Simple user ID generation
};

// DOM Elements
const wasteInput = document.getElementById('waste-input');
const analyzeBtn = document.getElementById('analyze-btn');
const locationSelect = document.getElementById('location-select');
const chatHistory = document.getElementById('chat-history');
const clearChatBtn = document.getElementById('clear-chat');
const modal = document.getElementById('result-modal');
const modalBody = document.getElementById('modal-body');
const closeBtn = document.querySelector('.close');
const loadingOverlay = document.getElementById('loading-overlay');
const toastContainer = document.getElementById('toast-container');

// Stat elements
const userPointsEl = document.getElementById('user-points');
const userStreakEl = document.getElementById('user-streak');
const sidebarPointsEl = document.getElementById('sidebar-points');
const sidebarStreakEl = document.getElementById('sidebar-streak');
const itemsAnalyzedEl = document.getElementById('items-analyzed');

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    console.log('Waste Management Assistant loaded');
    
    // Set up event listeners
    setupEventListeners();
    
    // Load initial data
    loadLeaderboard();
    
    // Focus input field
    wasteInput.focus();
});

// Set up event listeners
function setupEventListeners() {
    // Analysis button click
    analyzeBtn.addEventListener('click', handleAnalysis);
    
    // Enter key in input field
    wasteInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            handleAnalysis();
        }
    });
    
    // Clear chat history
    clearChatBtn.addEventListener('click', clearChatHistory);
    
    // Modal close button
    closeBtn.addEventListener('click', closeModal);
    
    // Close modal when clicking outside
    window.addEventListener('click', function(event) {
        if (event.target === modal) {
            closeModal();
        }
    });
    
    // Quick reference bin clicks
    document.querySelectorAll('.bin-type').forEach(bin => {
        bin.addEventListener('click', function() {
            const binType = this.dataset.bin;
            showBinInfo(binType);
        });
    });
}

// Handle waste analysis
async function handleAnalysis() {
    const wasteDescription = wasteInput.value.trim();
    
    // Validate input
    if (!wasteDescription) {
        showToast('Please enter a waste item description', 'error');
        wasteInput.focus();
        return;
    }
    
    if (wasteDescription.length > 500) {
        showToast('Description too long (max 500 characters)', 'error');
        return;
    }
    
    // Disable button and show loading
    analyzeBtn.disabled = true;
    showLoading(true);
    
    try {
        // Add user message to chat
        addUserMessage(wasteDescription);
        
        // Call API
        const result = await analyzeWaste(wasteDescription);
        
        // Add AI response to chat
        addAiMessage(result);
        
        // Update user stats
        updateUserStats(result.points);
        
        // Show detailed result in modal
        showDetailedResult(result);
        
        // Clear input
        wasteInput.value = '';
        
        // Show success notification
        showToast(`Earned ${result.points.points_earned} points! ${result.points.feedback}`, 'success');
        
    } catch (error) {
        console.error('Analysis error:', error);
        showToast('Error analyzing waste item. Please try again.', 'error');
        addErrorMessage('Sorry, I encountered an error analyzing your waste item. Please try again.');
    } finally {
        // Re-enable button and hide loading
        analyzeBtn.disabled = false;
        showLoading(false);
    }
}

// Call the analysis API
async function analyzeWaste(wasteDescription) {
    const requestBody = {
        waste_description: wasteDescription,
        location: locationSelect.value,
        user_id: userStats.userId
    };
    
    const response = await fetch(`${API_BASE_URL}/analyze-waste`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
    });
    
    if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'API request failed');
    }
    
    return await response.json();
}

// Add user message to chat
function addUserMessage(message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'user-message';
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-user"></i>
        </div>
        <div class="message-content">
            <p>${escapeHtml(message)}</p>
        </div>
    `;
    
    chatHistory.appendChild(messageDiv);
    scrollToBottom();
}

// Add AI message to chat
function addAiMessage(result) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'ai-message';
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            <p><strong>${escapeHtml(result.waste_item)}</strong> goes in the <span class="bin-indicator bin-${getBinClass(result.bin_type)}">${escapeHtml(result.bin_type)}</span> bin.</p>
            <p>${escapeHtml(result.explanation)}</p>
            ${result.recyclable ? 
                '<p>✅ This item is recyclable!</p>' : 
                '<p>❌ This item is not recyclable.</p>'
            }
            <p><em>Confidence: ${(result.confidence * 100).toFixed(1)}%</em></p>
        </div>
    `;
    
    chatHistory.appendChild(messageDiv);
    scrollToBottom();
}

// Add error message to chat
function addErrorMessage(message) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'ai-message';
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-exclamation-circle"></i>
        </div>
        <div class="message-content">
            <p>${escapeHtml(message)}</p>
        </div>
    `;
    
    chatHistory.appendChild(messageDiv);
    scrollToBottom();
}

// Show detailed result in modal
function showDetailedResult(result) {
    const tipsHtml = result.tips.map(tip => `<li>${escapeHtml(tip)}</li>`).join('');
    
    const centersHtml = result.nearby_centers.map(center => `
        <div class="result-card">
            <h4>${escapeHtml(center.name)}</h4>
            <p><strong>Distance:</strong> ${escapeHtml(center.distance)}</p>
            <p><strong>Hours:</strong> ${escapeHtml(center.hours)}</p>
            <p><strong>Accepted:</strong> ${escapeHtml(center.accepted_materials)}</p>
        </div>
    `).join('');
    
    modalBody.innerHTML = `
        <div class="analysis-result">
            <div class="result-header">
                <div class="result-title">
                    <i class="fas fa-recycle"></i>
                    Waste Analysis: ${escapeHtml(result.waste_item)}
                </div>
                <div class="points-badge">
                    <i class="fas fa-star"></i>
                    +${result.points.points_earned} pts
                </div>
            </div>
            
            <div class="result-grid">
                <div class="result-card">
                    <h4><i class="fas fa-tags"></i> Classification</h4>
                    <p><strong>Category:</strong> ${escapeHtml(result.category)}</p>
                    <p><strong>Bin Type:</strong> <span class="bin-indicator bin-${getBinClass(result.bin_type)}">${escapeHtml(result.bin_type)}</span></p>
                    <p><strong>Recyclable:</strong> ${result.recyclable ? '✅ Yes' : '❌ No'}</p>
                </div>
                
                <div class="result-card">
                    <h4><i class="fas fa-lightbulb"></i> Tips</h4>
                    <ul>${tipsHtml}</ul>
                </div>
                
                <div class="result-card">
                    <h4><i class="fas fa-globe"></i> Environmental Impact</h4>
                    <p>${escapeHtml(result.environmental_impact)}</p>
                </div>
                
                <div class="result-card">
                    <h4><i class="fas fa-trophy"></i> Your Score</h4>
                    <p><strong>Points Earned:</strong> ${result.points.points_earned}</p>
                    <p><strong>Total Points:</strong> ${result.points.total_score}</p>
                    <p><strong>Current Streak:</strong> ${result.points.current_streak} 🔥</p>
                    <p><em>${escapeHtml(result.points.feedback)}</em></p>
                </div>
            </div>
            
            ${centersHtml ? `
                <div class="result-card">
                    <h4><i class="fas fa-map-marker-alt"></i> Nearby Centers</h4>
                    <div class="result-grid">
                        ${centersHtml}
                    </div>
                </div>
            ` : ''}
        </div>
    `;
    
    modal.style.display = 'block';
}

// Update user statistics
function updateUserStats(pointsInfo) {
    userStats.points = pointsInfo.total_score;
    userStats.streak = pointsInfo.current_streak;
    userStats.itemsAnalyzed++;
    
    // Update UI
    userPointsEl.textContent = `Points: ${userStats.points}`;
    userStreakEl.textContent = `🔥 Streak: ${userStats.streak}`;
    sidebarPointsEl.textContent = userStats.points;
    sidebarStreakEl.textContent = `${userStats.streak} 🔥`;
    itemsAnalyzedEl.textContent = userStats.itemsAnalyzed;
}

// Show bin information
function showBinInfo(binType) {
    const binInfo = {
        wet: {
            title: 'Wet/Organic Bin',
            description: 'For biodegradable organic waste like food scraps, fruit peels, and yard waste.',
            color: '#8BC34A',
            examples: ['Fruit peels', 'Vegetable scraps', 'Coffee grounds', 'Egg shells', 'Grass clippings']
        },
        dry: {
            title: 'Dry/Recyclable Bin',
            description: 'For clean, dry recyclable materials like plastics, paper, metals, and glass.',
            color: '#2196F3',
            examples: ['Plastic bottles', 'Newspapers', 'Aluminum cans', 'Glass jars', 'Cardboard boxes']
        },
        hazardous: {
            title: 'Hazardous Waste Bin',
            description: 'For dangerous materials requiring special handling like batteries, chemicals, and electronics.',
            color: '#F44336',
            examples: ['Batteries', 'Paint cans', 'Pesticides', 'Motor oil', 'Electronics']
        },
        landfill: {
            title: 'Landfill Bin',
            description: 'For non-recyclable, non-hazardous waste that cannot be processed otherwise.',
            color: '#9E9E9E',
            examples: ['Diapers', 'Ceramics', 'Styrofoam', 'Cigarette butts', 'Contaminated items']
        }
    };
    
    const info = binInfo[binType];
    if (info) {
        showToast(`${info.title}: ${info.description}`, 'info');
    }
}

// Load leaderboard data
async function loadLeaderboard() {
    try {
        const response = await fetch(`${API_BASE_URL}/leaderboard?top_n=5`);
        if (response.ok) {
            const data = await response.json();
            updateLeaderboard(data.leaderboard);
        }
    } catch (error) {
        console.error('Error loading leaderboard:', error);
        document.getElementById('leaderboard-list').innerHTML = '<p>Leaderboard unavailable</p>';
    }
}

// Update leaderboard display
function updateLeaderboard(leaderboard) {
    const leaderboardList = document.getElementById('leaderboard-list');
    
    if (leaderboard.length === 0) {
        leaderboardList.innerHTML = '<p>No entries yet. Start analyzing waste to appear on the leaderboard!</p>';
        return;
    }
    
    const leaderboardHtml = leaderboard.map(entry => `
        <div class="leaderboard-item">
            <span class="leaderboard-rank">#${entry.rank}</span>
            <span class="leaderboard-name">${escapeHtml(entry.user_id)}</span>
            <span class="leaderboard-points">${entry.points} pts</span>
        </div>
    `).join('');
    
    leaderboardList.innerHTML = leaderboardHtml;
}

// Utility functions
function getBinClass(binType) {
    const binMap = {
        'Wet/Organic': 'wet',
        'Dry/Recyclable': 'dry',
        'Recyclable': 'dry',
        'Hazardous': 'hazardous',
        'Landfill': 'landfill'
    };
    return binMap[binType] || 'landfill';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function scrollToBottom() {
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

function showLoading(show) {
    loadingOverlay.style.display = show ? 'flex' : 'none';
}

function closeModal() {
    modal.style.display = 'none';
}

function clearChatHistory() {
    if (confirm('Are you sure you want to clear the chat history?')) {
        chatHistory.innerHTML = `
            <div class="welcome-message">
                <div class="ai-message">
                    <div class="message-avatar">
                        <i class="fas fa-robot"></i>
                    </div>
                    <div class="message-content">
                        <p>Hello! I'm your AI Waste Management Assistant. Describe any waste item and I'll tell you how to dispose of it properly, explain its environmental impact, and award you sustainability points!</p>
                        <p>Try examples like: "plastic bottle", "banana peel", "old laptop", or "paint cans"</p>
                    </div>
                </div>
            </div>
        `;
        showToast('Chat history cleared', 'info');
    }
}

function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <div>
            ${type === 'success' ? '<i class="fas fa-check-circle"></i>' : ''}
            ${type === 'error' ? '<i class="fas fa-exclamation-circle"></i>' : ''}
            ${type === 'info' ? '<i class="fas fa-info-circle"></i>' : ''}
            ${escapeHtml(message)}
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    // Remove toast after delay
    setTimeout(() => {
        toast.remove();
    }, 5000);
}

// Check API health periodically
setInterval(async function() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (!response.ok) {
            throw new Error('API not responding');
        }
    } catch (error) {
        showToast('Connection to backend lost. Please check if the server is running.', 'error');
    }
}, 30000); // Check every 30 seconds