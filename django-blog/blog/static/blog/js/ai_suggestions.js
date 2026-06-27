(function() {
    'use strict';
    
    console.log('AI Suggestions: Script loaded');
    
    // 状态管理
    let suggestions = [];
    let isLoading = false;
    let originalContent = '';
    let currentArticleId = null;
    
    // 获取编辑器内容
    function getEditorContent() {
        const cm = document.querySelector('.CodeMirror')?.CodeMirror;
        if (cm) {
            return cm.getValue();
        }
        return document.getElementById('id_body')?.value || '';
    }
    
    // 设置编辑器内容
    function setEditorContent(content) {
        const cm = document.querySelector('.CodeMirror')?.CodeMirror;
        if (cm) {
            cm.setValue(content);
            // 触发 change 事件，让预览更新
            if (cm.triggerOnChange) {
                cm.triggerOnChange();
            }
        } else {
            const ta = document.getElementById('id_body');
            if (ta) ta.value = content;
        }
    }
    }
    
    // 获取文章ID
    function getArticleId() {
        const pathname = window.location.pathname;
        const match = pathname.match(/\/article\/(\d+)(?:\/|$)/);
        return match ? match[1] : null;
    }
    
    // 创建 Modal
    function createModal() {
        if (document.getElementById('ai-suggestions-modal')) return;
        
        const modal = document.createElement('div');
        modal.id = 'ai-suggestions-modal';
        modal.innerHTML = `
            <div class="ai-modal-overlay"></div>
            <div class="ai-modal-container">
                <div class="ai-modal-header">
                    <h3><span class="ai-icon">📝</span> AI 智能建议</h3>
                    <button class="ai-modal-close" aria-label="关闭">&times;</button>
                </div>
                <div class="ai-modal-body">
                    <div class="ai-loading-state">
                        <div class="ai-spinner"></div>
                        <p>AI 正在分析文章...</p>
                    </div>
                    <div class="ai-suggestions-list"></div>
                    <div class="ai-empty-state" style="display:none;">
                        <span class="ai-icon">✨</span>
                        <p>文章已经很棒了，没有发现需要改进的地方！</p>
                    </div>
                </div>
                <div class="ai-modal-footer">
                    <button class="ai-btn ai-btn-secondary" id="ai-one-click-polish">
                        <span>⚡</span> 一键润色
                    </button>
                    <button class="ai-btn ai-btn-primary" id="ai-apply-selected" disabled>
                        <span>✅</span> 应用选中建议
                    </button>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        console.log('AI Suggestions: Modal created');
        
        // 绑定事件
        bindModalEvents(modal);
    }
    
    // 绑定 Modal 事件
    function bindModalEvents(modal) {
        const overlay = modal.querySelector('.ai-modal-overlay');
        const closeBtn = modal.querySelector('.ai-modal-close');
        const applyBtn = modal.querySelector('#ai-apply-selected');
        const oneClickBtn = modal.querySelector('#ai-one-click-polish');
        
        // 关闭
        overlay.addEventListener('click', closeModal);
        closeBtn.addEventListener('click', closeModal);
        
        // ESC 关闭
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && modal.classList.contains('ai-modal-active')) {
                closeModal();
            }
        });
        
        // 一键润色
        oneClickBtn.addEventListener('click', function() {
            doOneClickPolish();
        });
        
        // 应用选中建议
        applyBtn.addEventListener('click', function() {
            applySelectedSuggestions();
        });
        
        // 监听复选框变化
        modal.addEventListener('change', function(e) {
            if (e.target.type === 'checkbox') {
                updateApplyButtonState();
            }
        });
    }
    
    // 打开 Modal
    async function openModal() {
        createModal();
        
        const modal = document.getElementById('ai-suggestions-modal');
        const loadingState = modal.querySelector('.ai-loading-state');
        const suggestionsList = modal.querySelector('.ai-suggestions-list');
        const emptyState = modal.querySelector('.ai-empty-state');
        const applyBtn = modal.querySelector('#ai-apply-selected');
        
        // 重置状态
        suggestions = [];
        originalContent = getEditorContent();
        currentArticleId = getArticleId();
        
        // 显示 Modal
        modal.classList.add('ai-modal-active');
        
        // 显示加载状态
        loadingState.style.display = 'flex';
        suggestionsList.style.display = 'none';
        emptyState.style.display = 'none';
        applyBtn.disabled = true;
        
        // 调用分析接口
        try {
            const response = await fetch('/api/ai-analyze/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content: originalContent })
            });
            
            const data = await response.json();
            
            loadingState.style.display = 'none';
            
            if (data.success && data.suggestions && data.suggestions.length > 0) {
                suggestions = data.suggestions;
                renderSuggestions(suggestions);
                suggestionsList.style.display = 'block';
            } else {
                emptyState.style.display = 'flex';
            }
        } catch (error) {
            console.error('AI 分析失败:', error);
            loadingState.style.display = 'none';
            emptyState.innerHTML = `
                <span class="ai-icon">❌</span>
                <p>分析失败: ${error.message}</p>
            `;
            emptyState.style.display = 'flex';
        }
    }
    
    // 关闭 Modal
    function closeModal() {
        const modal = document.getElementById('ai-suggestions-modal');
        if (modal) {
            modal.classList.remove('ai-modal-active');
        }
    }
    
    // 渲染建议卡片
    function renderSuggestions(suggestions) {
        const container = document.querySelector('.ai-suggestions-list');
        container.innerHTML = '';
        
        const typeEmojis = {
            '表达优化': '📝',
            '句式结构': '🔄',
            '段落组织': '📋',
            '语气风格': '🎭',
            '专业度': '📚',
            '可读性': '👁️',
            '结构完整性': '🏗️',
            '默认': '💡'
        };
        
        suggestions.forEach((suggestion, index) => {
            const emoji = typeEmojis[suggestion.type] || typeEmojis['默认'];
            
            const card = document.createElement('div');
            card.className = 'ai-suggestion-card';
            card.style.animationDelay = `${index * 0.08}s`;
            
            card.innerHTML = `
                <label class="ai-suggestion-checkbox">
                    <input type="checkbox" data-index="${index}" checked>
                    <span class="ai-suggestion-type">${emoji} ${suggestion.type}</span>
                </label>
                <p class="ai-suggestion-desc">${suggestion.description}</p>
                ${suggestion.original ? `<div class="ai-suggestion-original"><span class="label">原文:</span> ${suggestion.original}</div>` : ''}
                ${suggestion.example ? `<div class="ai-suggestion-example"><span class="label">示例:</span> ${suggestion.example}</div>` : ''}
            `;
            
            container.appendChild(card);
        });
        
        updateApplyButtonState();
    }
    
    // 更新应用按钮状态
    function updateApplyButtonState() {
        const modal = document.getElementById('ai-suggestions-modal');
        if (!modal) return;
        
        const checkboxes = modal.querySelectorAll('.ai-suggestion-checkbox input[type="checkbox"]');
        const applyBtn = modal.querySelector('#ai-apply-selected');
        
        const checkedCount = Array.from(checkboxes).filter(cb => cb.checked).length;
        applyBtn.disabled = checkedCount === 0;
        
        applyBtn.innerHTML = checkedCount > 0 
            ? `<span>✅</span> 应用选中建议 (${checkedCount})`
            : `<span>✅</span> 应用选中建议`;
    }
    
    // 应用选中的建议
    async function applySelectedSuggestions() {
        const modal = document.getElementById('ai-suggestions-modal');
        const checkboxes = modal.querySelectorAll('.ai-suggestion-checkbox input[type="checkbox"]:checked');
        
        if (checkboxes.length === 0) return;
        
        // 生成自定义 prompt
        const selectedSuggestions = Array.from(checkboxes).map(cb => {
            const index = parseInt(cb.dataset.index);
            return suggestions[index];
        });
        
        const customPrompt = selectedSuggestions.map((s, i) => {
            return `${i + 1}. 【${s.type}】${s.description}`;
        }).join('\n');
        
        const fullPrompt = `请根据以下要求修改文章：\n\n${customPrompt}`;
        
        // 显示加载状态
        const applyBtn = modal.querySelector('#ai-apply-selected');
        const originalText = applyBtn.innerHTML;
        applyBtn.disabled = true;
        applyBtn.innerHTML = '<span class="ai-spinner-small"></span> AI 处理中...';
        
        try {
            const response = await fetch('/api/ai-polish/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    text: originalContent,
                    article_id: currentArticleId,
                    custom_prompt: fullPrompt
                })
            });
            
            const data = await response.json();
            
            if (data.success && data.polished) {
                setEditorContent(data.polished);
                closeModal();
                // 显示成功提示
                showToast('✨ 建议已应用！请手动保存文章。', 'success');
            } else {
                alert('应用失败: ' + (data.error || '未知错误'));
            }
        } catch (error) {
            console.error('应用建议失败:', error);
            alert('应用失败: ' + error.message);
        }
        
        applyBtn.disabled = false;
        applyBtn.innerHTML = originalText;
    }
    
    // 一键润色
    async function doOneClickPolish() {
        closeModal();
        
        // 调用原有的一键润色功能
        const btn = document.getElementById('ai-polish-btn');
        if (btn) {
            btn.click();
        }
    }
    
    // 显示提示
    function showToast(message, type) {
        const toast = document.createElement('div');
        toast.className = `ai-toast ai-toast-${type}`;
        toast.textContent = message;
        document.body.appendChild(toast);
        
        // 触发动画
        requestAnimationFrame(() => {
            toast.classList.add('ai-toast-show');
        });
        
        // 3秒后移除
        setTimeout(() => {
            toast.classList.remove('ai-toast-show');
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }
    
    // 初始化
    function init() {
        // 监听现有的 AI 润色按钮点击
        const existingBtn = document.getElementById('ai-polish-btn');
        if (existingBtn) {
            const newBtn = existingBtn.cloneNode(true);
            existingBtn.parentNode.replaceChild(newBtn, existingBtn);
            
            newBtn.addEventListener('click', function(e) {
                e.preventDefault();
                openModal();
            });
        }
        
        // 如果按钮还没创建，1秒后重试
        setTimeout(function() {
            if (!document.getElementById('ai-polish-btn')) {
                init();
            }
        }, 1000);
    }
    
    // 立即暴露 openModal 函数到全局，让 ai_polish.js 可以调用
    // 注意：必须在 DOM 加载前暴露，否则按钮点击时可能还未定义
    window.openAIModal = openModal;
    
    // 启动
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
    
})();
