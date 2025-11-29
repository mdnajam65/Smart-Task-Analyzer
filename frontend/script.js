/**
 * Task Analyzer Frontend - Advanced Task Prioritization System
 */

// Configuration
const CONFIG = {
    // Use 127.0.0.1 to avoid IPv6/localhost resolution differences
    // (Chrome may resolve `localhost` to ::1 which can cause connection issues
    // when the Django dev server is only listening on IPv4).
    API_BASE_URL: 'http://127.0.0.1:8000/api',
    STRATEGIES: {
        'smart-balance': { weight: { importance: 0.4, urgency: 0.4, effort: 0.2 } },
        'fastest-wins': { weight: { importance: 0.2, urgency: 0.2, effort: 0.6 } },
        'high-impact': { weight: { importance: 0.7, urgency: 0.15, effort: 0.15 } },
        'deadline-driven': { weight: { importance: 0.2, urgency: 0.7, effort: 0.1 } }
    }
};

// State
let allTasks = [];
let filteredTasks = [];
let currentStrategy = 'smart-balance';
let currentInputMode = 'single';

/**
 * Save tasks array to localStorage
 */
function saveTasksToStorage() {
    try {
        localStorage.setItem('tasks', JSON.stringify(allTasks));
    } catch (e) {
        console.warn('Failed to save tasks to storage', e);
    }
}

/**
 * Load tasks array from localStorage
 */
function loadTasksFromStorage() {
    const raw = localStorage.getItem('tasks');
    if (!raw) {
        allTasks = [];
        filteredTasks = [];
        return;
    }

    try {
        const parsed = JSON.parse(raw);
        if (!Array.isArray(parsed)) {
            allTasks = [];
            filteredTasks = [];
            return;
        }

        // Normalize and coerce types
        allTasks = parsed.map(t => ({
            id: t.id,
            title: t.title || '',
            description: t.description || '',
            priority: t.priority || 'medium',
            importance: Number(t.importance) || 5,
            estimatedHours: Number(t.estimatedHours) || 0,
            dueDate: t.dueDate || null,
            createdAt: t.createdAt || new Date().toISOString(),
            scores: t.scores || {},
            status: t.status || 'pending',
            explanation: t.explanation || ''
        }));
    } catch (e) {
        console.warn('Failed to parse stored tasks', e);
        allTasks = [];
    }
    filteredTasks = [];
}

// Expose helpers on window to avoid scope issues and help debugging
try {
    window.saveTasksToStorage = saveTasksToStorage;
    window.loadTasksFromStorage = loadTasksFromStorage;
    console.debug('script.js loaded and storage helpers exposed');
} catch (e) {
    console.warn('Unable to expose storage helpers to window', e);
}

// DOM Elements
const taskForm = document.getElementById('taskForm');
const bulkForm = document.getElementById('bulkForm');
const bulkImportBtn = document.getElementById('bulkImportBtn');
const analyzBtn = document.getElementById('analyzBtn');
const clearAllBtn = document.getElementById('clearAllBtn');
const tasksList = document.getElementById('tasksList');
const searchInput = document.getElementById('searchInput');
const priorityFilter = document.getElementById('priorityFilter');

/**
 * Initialize the application
 */
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    loadTasksFromStorage();
    updateStatistics();
    showNotification('Welcome to Task Analyzer! 🎯', 'info');
});

/**
 * Setup event listeners
 */
function setupEventListeners() {
    // Form submissions
    taskForm.addEventListener('submit', handleTaskSubmit);
    bulkImportBtn.addEventListener('click', handleBulkImport);
    
    // Input mode toggle
    document.querySelectorAll('.toggle-btn').forEach(btn => {
        btn.addEventListener('click', (e) => handleModeToggle(e));
    });
    
    // Strategy selection
    document.querySelectorAll('.strategy-btn').forEach(btn => {
        btn.addEventListener('click', (e) => handleStrategyChange(e));
    });
    
    // Action buttons
    analyzBtn.addEventListener('click', handleAnalyze);
    clearAllBtn.addEventListener('click', handleClearAll);
    
    // Filters
    searchInput.addEventListener('input', applyFilters);
    priorityFilter.addEventListener('change', applyFilters);
}

/**
 * Handle input mode toggle
 */
function handleModeToggle(e) {
    currentInputMode = e.target.dataset.mode;
    
    // Update UI
    document.querySelectorAll('.toggle-btn').forEach(btn => btn.classList.remove('active'));
    e.target.classList.add('active');
    
    document.querySelectorAll('.input-mode').forEach(form => form.classList.remove('active'));
    document.getElementById(currentInputMode === 'single' ? 'taskForm' : 'bulkForm').classList.add('active');
}

/**
 * Handle single task submission
 */
async function handleTaskSubmit(e) {
    e.preventDefault();
    
    // Validate form
    if (!taskForm.checkValidity()) {
        showNotification('Please fill all required fields correctly', 'error');
        return;
    }
    
    const editId = taskForm.querySelector('button[type="submit"]').dataset.editId;
    
    const taskData = {
        id: editId ? parseInt(editId) : Date.now(),
        title: document.getElementById('title').value,
        description: document.getElementById('description').value,
        priority: document.getElementById('priority').value,
        importance: parseInt(document.getElementById('importance').value),
        estimatedHours: parseFloat(document.getElementById('estimatedHours').value),
        dueDate: document.getElementById('dueDate').value || null,
        createdAt: editId ? allTasks.find(t => t.id === parseInt(editId))?.createdAt : new Date().toISOString(),
        scores: editId ? allTasks.find(t => t.id === parseInt(editId))?.scores : {}
    };
    
    if (editId) {
        const index = allTasks.findIndex(t => t.id === parseInt(editId));
        if (index !== -1) {
            allTasks[index] = taskData;
        }
    } else {
        allTasks.push(taskData);
    }
    
    // Calculate scores immediately using current strategy
    calculateTaskScore(taskData);
    
    taskForm.reset();
    document.getElementById('priority').value = 'medium';
    taskForm.querySelector('button[type="submit"]').dataset.editId = '';
    taskForm.querySelector('button[type="submit"]').textContent = '➕ Add Task';
    
    saveTasksToStorage();
    updateStatistics();
    renderTasks();
    
    showNotification(`✅ Task "${taskData.title}" ${editId ? 'updated' : 'added'} successfully!`, 'success');
}

/**
 * Handle bulk import from JSON
 */
async function handleBulkImport() {
    const jsonInput = document.getElementById('jsonInput').value.trim();
    
    if (!jsonInput) {
        showNotification('Please paste a JSON array', 'error');
        return;
    }
    
    try {
        const tasks = JSON.parse(jsonInput);
        
        if (!Array.isArray(tasks)) {
            showNotification('Invalid format: Expected a JSON array', 'error');
            return;
        }
        
        // Validate tasks
        const invalidTasks = [];
        const validTasks = [];
        
        tasks.forEach((task, index) => {
            if (!task.title || !task.priority || task.importance === undefined || task.estimatedHours === undefined) {
                invalidTasks.push(`Task ${index + 1}: Missing required fields`);
            } else {
                validTasks.push({
                    id: Date.now() + index,
                    title: task.title,
                    description: task.description || '',
                    priority: task.priority,
                    importance: Math.min(10, Math.max(1, parseInt(task.importance))),
                    estimatedHours: parseFloat(task.estimatedHours),
                    dueDate: task.dueDate || null,
                    createdAt: new Date().toISOString(),
                    scores: {}
                });
            }
        });
        
        if (invalidTasks.length > 0) {
            showNotification(`⚠️ ${invalidTasks.length} task(s) had issues`, 'warning');
        }
        
        if (validTasks.length === 0) {
            showNotification('No valid tasks to import', 'error');
            return;
        }
        
        allTasks.push(...validTasks);
        
        // Calculate scores for all imported tasks using current strategy
        validTasks.forEach(task => calculateTaskScore(task));
        
        document.getElementById('jsonInput').value = '';
        
        saveTasksToStorage();
        updateStatistics();
        renderTasks();
        
        showNotification(`✅ ${validTasks.length} task(s) imported successfully!`, 'success');
    } catch (error) {
        showNotification('Invalid JSON format: ' + error.message, 'error');
    }
}

/**
 * Handle strategy change
 */
function handleStrategyChange(e) {
    document.querySelectorAll('.strategy-btn').forEach(btn => btn.classList.remove('active'));
    e.currentTarget.classList.add('active');
    
    currentStrategy = e.currentTarget.dataset.strategy;
    
    if (allTasks.length > 0) {
        handleAnalyze();
    }
}

/**
 * Handle analyze and sort
 */
function handleAnalyze() {
    if (allTasks.length === 0) {
        showNotification('❌ No tasks to analyze. Add some tasks first!', 'error');
        return;
    }
    
    // Prepare payload for backend
    const payload = {
        strategy: currentStrategy,
        tasks: allTasks.map(task => ({
            title: task.title,
            description: task.description,
            due_date: task.dueDate,
            estimated_hours: task.estimatedHours,
            importance: task.importance,
            priority: task.priority,
            status: task.status || 'pending'
        }))
    };
    
    // Try backend API first, fallback to local calculation
    analyzeViaBackend(payload)
        .then(analyzedTasks => {
            // Update tasks with backend scores
            allTasks.forEach((task, idx) => {
                const backendTask = analyzedTasks[idx];
                task.scores = backendTask.scores;
                task.explanation = backendTask.explanation;
                task.rank = backendTask.rank;
                task.has_circular_dependency = backendTask.has_circular_dependency;
            });
            
            // Sort and render
            allTasks.sort((a, b) => (b.scores?.overall || 0) - (a.scores?.overall || 0));
            saveTasksToStorage();
            applyFilters();
            
            const strategyName = document.querySelector(`.strategy-btn.active .strategy-name`).textContent;
            showNotification(`🔍 Tasks analyzed via Backend: ${strategyName}`, 'success');
        })
        .catch(error => {
            console.warn('Backend API failed, falling back to local calculation:', error);
            
            // Fallback to local calculation
            allTasks.forEach(task => {
                calculateTaskScore(task);
            });
            
            sortTasks();
            saveTasksToStorage();
            applyFilters();
            
            const strategyName = document.querySelector(`.strategy-btn.active .strategy-name`).textContent;
            showNotification(`⚠️ Using local analysis: ${strategyName}`, 'warning');
        });
}

/**
 * Send tasks to backend API for analysis
 */
async function analyzeViaBackend(payload) {
    const url = `${CONFIG.API_BASE_URL}/tasks/analyze/`;
    console.log('📤 Sending request to backend:', url);
    console.log('📦 Payload:', payload);
    
    try {
        // Include Authorization header if API token available in localStorage or injected via window
        const token = (typeof window !== 'undefined' && window.TEST_API_TOKEN) || localStorage.getItem('API_TOKEN');
        const headers = {
            'Content-Type': 'application/json'
        };
        if (token) {
            headers['Authorization'] = `Token ${token}`;
            console.debug('Using API token from localStorage/window for backend requests');
        }

        const response = await fetch(url, {
            method: 'POST',
            headers,
            body: JSON.stringify(payload)
        });
        
        console.log('📥 Response status:', response.status);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('❌ Backend error response:', errorText);
            throw new Error(`Backend API error: ${response.status} - ${errorText}`);
        }
        
        const data = await response.json();
        console.log('✅ Analysis successful:', data);
        return data.analyzed_tasks || [];
    } catch (error) {
        console.error('🔥 Backend request failed:', error);
        throw error;
    }
}



/**
 * Calculate task score based on various factors (fallback)
 */
function calculateTaskScore(task) {
    // Urgency score (0-100) based on due date
    const urgencyScore = calculateUrgencyScore(task.dueDate);
    
    // Effort score (0-100) - inverse of hours (less hours = more effort efficient)
    const effortScore = Math.max(0, 100 - (task.estimatedHours * 10));
    
    // Importance score (0-100)
    const importanceScore = task.importance * 10;
    
    // Store scores
    task.scores = {
        urgency: urgencyScore,
        effort: effortScore,
        importance: importanceScore
    };
    
    // Calculate overall score based on strategy
    const weights = CONFIG.STRATEGIES[currentStrategy].weight;
    task.scores.overall = 
        (importanceScore * weights.importance) +
        (urgencyScore * weights.urgency) +
        (effortScore * weights.effort);
    
    // Generate explanation
    task.explanation = generateExplanation(task);
}

/**
 * Calculate urgency score based on due date
 */
function calculateUrgencyScore(dueDate) {
    if (!dueDate) return 30;
    
    const now = new Date();
    const due = new Date(dueDate);
    const hoursUntilDue = (due - now) / (1000 * 60 * 60);
    
    if (hoursUntilDue < 0) return 100;
    if (hoursUntilDue < 24) return 90;
    if (hoursUntilDue < 72) return 75;
    if (hoursUntilDue < 168) return 50;
    if (hoursUntilDue < 336) return 30;
    return 10;
}

/**
 * Generate explanation for task score
 */
function generateExplanation(task) {
    const strategy = currentStrategy;
    const { importance, urgency, effort } = task.scores;
    
    let explanation = '';
    
    switch (strategy) {
        case 'smart-balance':
            explanation = `This task scored <strong>${Math.round(task.scores.overall)}/100</strong> by balancing importance (${Math.round(importance)}/100), urgency (${Math.round(urgency)}/100), and effort (${Math.round(effort)}/100). It's a well-rounded approach to task management.`;
            break;
        case 'fastest-wins':
            explanation = `This task scored <strong>${Math.round(task.scores.overall)}/100</strong> on quick wins. With ${task.estimatedHours} hours estimated, it's ${task.estimatedHours <= 2 ? 'highly' : 'relatively'} achievable quickly. Quick wins build momentum! 🚀`;
            break;
        case 'high-impact':
            explanation = `This task scored <strong>${Math.round(task.scores.overall)}/100</strong> on impact potential. With importance rated ${task.importance}/10, it has significant value. Focus on high-impact tasks first to maximize results. 💎`;
            break;
        case 'deadline-driven':
            const daysUntilDue = task.dueDate ? Math.ceil((new Date(task.dueDate) - new Date()) / (1000 * 60 * 60 * 24)) : null;
            explanation = `This task scored <strong>${Math.round(task.scores.overall)}/100</strong> on deadline urgency. ${daysUntilDue ? `Due in ${Math.max(0, daysUntilDue)} days` : 'No deadline set'}. Meeting deadlines is critical! ⏰`;
            break;
    }
    
    return explanation;
}

/**
 * Sort tasks based on current strategy
 */
function sortTasks() {
    allTasks.sort((a, b) => {
        return (b.scores.overall || 0) - (a.scores.overall || 0);
    });
}

/**
 * Apply filters and display tasks
 */
function applyFilters() {
    const searchValue = searchInput.value.toLowerCase();
    const priorityValue = priorityFilter.value;
    
    filteredTasks = allTasks.filter(task => {
        const matchSearch = !searchValue ||
            task.title.toLowerCase().includes(searchValue) ||
            task.description.toLowerCase().includes(searchValue);
        
        const matchPriority = !priorityValue || task.priority === priorityValue;
        
        return matchSearch && matchPriority;
    });
    
    renderTasks();
}

/**
 * Render tasks to DOM
 */
function renderTasks() {
    const tasks = filteredTasks.length > 0 ? filteredTasks : allTasks;
    
    if (tasks.length === 0) {
        tasksList.innerHTML = '<p class="empty-message">👋 No tasks match your criteria. Add some tasks to get started!</p>';
        return;
    }
    
    tasksList.innerHTML = tasks.map((task, index) => createTaskCard(task, index + 1)).join('');
    attachTaskListeners();
}

/**
 * Create a task card HTML
 */
function createTaskCard(task, rank) {
    const dueDateFormatted = task.dueDate ? formatDate(new Date(task.dueDate)) : 'No due date';
    const priorityEmoji = { 'low': '🟢', 'medium': '🟡', 'high': '🔴' };
    const hasScore = task.scores && task.scores.overall;
    
    return `
        <div class="task-card ${task.priority}">
            <div class="priority-indicator"></div>
            
            <div class="task-header">
                <div class="task-title-section">
                    ${hasScore ? `<div class="task-rank">#${rank}</div>` : ''}
                    <h3 class="task-title">${escapeHtml(task.title)}</h3>
                </div>
                <div class="task-badges">
                    <span class="badge badge-priority ${task.priority}">
                        ${priorityEmoji[task.priority]} ${task.priority.toUpperCase()}
                    </span>
                </div>
            </div>

            ${task.description ? `<p class="task-description">${escapeHtml(task.description)}</p>` : ''}

            <div class="task-meta">
                <div class="meta-item">
                    <span class="meta-label">Importance:</span>
                    <span class="meta-value">${task.importance}/10 ${'⭐'.repeat(task.importance)}</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">Est. Hours:</span>
                    <span class="meta-value">${task.estimatedHours}h</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">Due Date:</span>
                    <span class="meta-value">${dueDateFormatted}</span>
                </div>
                <div class="meta-item">
                    <span class="meta-label">Created:</span>
                    <span class="meta-value">${formatDate(new Date(task.createdAt))}</span>
                </div>
            </div>

            ${hasScore ? createScoreSection(task) : ''}
            
            ${task.explanation ? `<div class="explanation">${task.explanation}</div>` : ''}

            <div class="task-actions">
                <button class="btn btn-secondary btn-small btn-edit" data-task-id="${task.id}">✏️ Edit</button>
                <button class="btn btn-danger btn-small btn-delete" data-task-id="${task.id}">🗑️ Delete</button>
            </div>
        </div>
    `;
}

/**
 * Create score section HTML
 */
function createScoreSection(task) {
    const { importance, urgency, effort, overall } = task.scores;
    
    return `
        <div class="score-section">
            <div class="score-title">📊 Priority Scores</div>
            
            <div class="score-bar">
                <span class="score-label">Importance</span>
                <div class="score-progress">
                    <div class="score-fill" style="width: ${importance}%">${Math.round(importance)}</div>
                </div>
            </div>
            
            <div class="score-bar">
                <span class="score-label">Urgency</span>
                <div class="score-progress">
                    <div class="score-fill" style="width: ${urgency}%">${Math.round(urgency)}</div>
                </div>
            </div>
            
            <div class="score-bar">
                <span class="score-label">Effort</span>
                <div class="score-progress">
                    <div class="score-fill" style="width: ${effort}%">${Math.round(effort)}</div>
                </div>
            </div>
            
            <div class="score-bar overall-score-bar">
                <span class="score-label">Overall Priority</span>
                <div class="score-progress">
                    <div class="score-fill" style="width: ${overall}%"><strong>${Math.round(overall)}</strong></div>
                </div>
            </div>
        </div>
    `;
}

/**
 * Attach event listeners to task actions
 */
function attachTaskListeners() {
    document.querySelectorAll('.btn-delete').forEach(btn => {
        btn.addEventListener('click', (e) => handleDeleteTask(e));
    });
    
    document.querySelectorAll('.btn-edit').forEach(btn => {
        btn.addEventListener('click', (e) => handleEditTask(e));
    });
}

/**
 * Handle delete task
 */
function handleDeleteTask(e) {
    const taskId = parseInt(e.currentTarget.dataset.taskId);
    
    if (confirm('Are you sure you want to delete this task?')) {
        const task = allTasks.find(t => t.id === taskId);
        allTasks = allTasks.filter(t => t.id !== taskId);
        
        saveTasksToStorage();
        updateStatistics();
        applyFilters();
        
        showNotification(`🗑️ Task "${task.title}" deleted`, 'success');
    }
}

/**
 * Handle edit task
 */
function handleEditTask(e) {
    const taskId = parseInt(e.currentTarget.dataset.taskId);
    const task = allTasks.find(t => t.id === taskId);
    
    if (!task) return;
    
    // Switch to single task mode
    document.querySelectorAll('.toggle-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelector('[data-mode="single"]').classList.add('active');
    document.querySelectorAll('.input-mode').forEach(form => form.classList.remove('active'));
    document.getElementById('taskForm').classList.add('active');
    
    // Populate form
    document.getElementById('title').value = task.title;
    document.getElementById('description').value = task.description;
    document.getElementById('priority').value = task.priority;
    document.getElementById('importance').value = task.importance;
    document.getElementById('estimatedHours').value = task.estimatedHours;
    document.getElementById('dueDate').value = task.dueDate || '';
    
    // Change button text and mark as edit
    const submitBtn = taskForm.querySelector('button[type="submit"]');
    submitBtn.textContent = '💾 Update Task';
    submitBtn.dataset.editId = taskId;
    
    // Scroll to form
    taskForm.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/**
 * Handle clear all tasks
 */
function handleClearAll() {
    if (allTasks.length === 0) {
        showNotification('No tasks to clear', 'info');
        return;
    }
    
    if (confirm(`Delete all ${allTasks.length} tasks? This cannot be undone!`)) {
        allTasks = [];
        filteredTasks = [];
        
        localStorage.removeItem('tasks');
        updateStatistics();
        renderTasks();
        
        showNotification('🗑️ All tasks cleared', 'success');
    }
}

/**
 * Save tasks array to localStorage
 */
function saveTasksToStorage() {
    try {
        localStorage.setItem('tasks', JSON.stringify(allTasks));
    } catch (e) {
        console.warn('Failed to save tasks to storage', e);
    }
}

/**
 * Load tasks array from localStorage
 */
function loadTasksFromStorage() {
    const raw = localStorage.getItem('tasks');
    if (!raw) {
        allTasks = [];
        filteredTasks = [];
        return;
    }

    try {
        const parsed = JSON.parse(raw);
        if (!Array.isArray(parsed)) {
            allTasks = [];
            filteredTasks = [];
            return;
        }

        // Normalize and coerce types
        allTasks = parsed.map(t => ({
            id: t.id,
            title: t.title || '',
            description: t.description || '',
            priority: t.priority || 'medium',
            importance: Number(t.importance) || 5,
            estimatedHours: Number(t.estimatedHours) || 0,
            dueDate: t.dueDate || null,
            createdAt: t.createdAt || new Date().toISOString(),
            scores: t.scores || {},
            status: t.status || 'pending',
            explanation: t.explanation || ''
        }));
    } catch (e) {
        console.warn('Failed to parse stored tasks', e);
        allTasks = [];
    }
    filteredTasks = [];
    // Immediately render and update stats after loading so UI reflects stored tasks
    try {
        updateStatistics();
        renderTasks();
    } catch (e) {
        console.warn('Error updating UI after loading tasks', e);
    }
}

/**
 * Update statistics
 */
function updateStatistics() {
    const totalTasks = allTasks.length;
    const highPriorityCount = allTasks.filter(t => t.priority === 'high').length;
    const totalHours = allTasks.reduce((sum, t) => sum + (t.estimatedHours || 0), 0);
    const avgImportance = totalTasks > 0 
        ? Math.round(allTasks.reduce((sum, t) => sum + t.importance, 0) / totalTasks)
        : 0;
    
    document.getElementById('totalTasks').textContent = totalTasks;
    document.getElementById('highPriorityCount').textContent = highPriorityCount;
    document.getElementById('totalHours').textContent = totalHours.toFixed(1) + 'h';
    document.getElementById('avgImportance').textContent = avgImportance + '/10';
}

// Debug helper: log stats (can be removed later)
function _debugStats() {
    console.log('DEBUG stats ->', {
        totalTasks: allTasks.length,
        highPriorityCount: allTasks.filter(t => t.priority === 'high').length,
        totalHours: allTasks.reduce((s, t) => s + (Number(t.estimatedHours) || 0), 0),
        avgImportance: allTasks.length ? (allTasks.reduce((s, t) => s + Number(t.importance), 0) / allTasks.length) : 0
    });
}

/**
 * Format date
 */
function formatDate(date) {
    if (!(date instanceof Date)) return '';

    const today = new Date();
    const tomorrow = new Date(today);
    tomorrow.setDate(tomorrow.getDate() + 1);

    if (date.toDateString() === today.toDateString()) {
        return 'Today at ' + date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    } else if (date.toDateString() === tomorrow.toDateString()) {
        return 'Tomorrow at ' + date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    }

    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
        + ' at ' + date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
}

/**
 * Escape HTML
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Show notification
 */
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 20px;
        background: ${type === 'success' ? '#51cf66' : type === 'error' ? '#ff6b6b' : '#667eea'};
        color: white;
        border-radius: 5px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    notification.textContent = message;
    document.body.appendChild(notification);

    // Remove after 3 seconds
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }

    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
