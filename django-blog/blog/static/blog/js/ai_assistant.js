(function() {
    'use strict';
    
    console.log('AI Assistant: Script loaded');
    
    // 状态管理
    let suggestions = [];
    let originalContent = '';
    let currentArticleId = null;
    
    // === 1. 样式注入 ===
    function injectStyles() {
        if (document.getElementById('ai-assistant-styles')) return;
        
        const styles = `
            #ai-assistant-modal { position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 999999; display: none; }
            #ai-assistant-modal.ai-modal-active { display: block; }
            .ai-modal-overlay { position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.5); backdrop-filter: blur(4px); animation: aiOverlayFadeIn 0.3s ease-out; }
            @keyframes aiOverlayFadeIn { from { opacity: 0; } to { opacity: 1; } }
            .ai-modal-container { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 90%; max-width: 600px; max-height: 85vh; background: #fff; border-radius: 16px; box-shadow: 0 25px 50px -12px rgba(0,0,0,0.25); display: flex; flex-direction: column; overflow: hidden; animation: aiModalSlideIn 0.35s cubic-bezier(0.34,1.56,0.64,1); }
            @keyframes aiModalSlideIn { from { opacity: 0; transform: translate(-50%,-48%) scale(0.96); } to { opacity: 1; transform: translate(-50%,-50%) scale(1); } }
            @media (prefers-color-scheme:dark){ .ai-modal-container { background: #1f2937; color: #f3f4f6; } }
            .ai-modal-header { display: flex; align-items: center; justify-content: space-between; padding: 20px 24px; border-bottom: 1px solid rgba(0,0,0,0.1); background: linear-gradient(135deg,#667eea 0%,#764ba2 100%); color: white; }
            .ai-modal-header h3 { margin: 0; font-size: 18px; font-weight: 600; display: flex; align-items: center; gap: 8px; }
            .ai-modal-close { background: rgba(255,255,255,0.2); border: none; color: white; width: 32px; height: 32px; border-radius: 8px; cursor: pointer; font-size: 20px; display: flex; align-items: center; justify-content: center; transition: all 0.2s; }
            .ai-modal-close:hover { background: rgba(255,255,255,0.3); transform: rotate(90deg); }
            .ai-modal-body { flex: 1; overflow-y: auto; padding: 24px; min-height: 200px; max-height: 50vh; }
            .ai-loading-state { display: none; flex-direction: column; align-items: center; justify-content: center; padding: 40px 0; color: #6b7280; }
            .ai-loading-state p { margin-top: 16px; font-size: 14px; }
            .ai-spinner { width: 40px; height: 40px; border: 3px solid #e5e7eb; border-top-color: #667eea; border-radius: 50%; animation: aiSpin 0.8s linear infinite; }
            @keyframes aiSpin { to { transform: rotate(360deg); } }
            .ai-empty-state { display: none; flex-direction: column; align-items: center; justify-content: center; padding: 40px 0; color: #6b7280; text-align: center; }
            .ai-empty-state .ai-icon { font-size: 48px; margin-bottom: 16px; }
            .ai-suggestions-list { display: flex; flex-direction: column; gap: 12px; }
            .ai-suggestion-card { background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 12px; padding: 16px; transition: all 0.25s; animation: aiCardSlideIn 0.4s ease-out backwards; }
            @keyframes aiCardSlideIn { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
            .ai-suggestion-card:hover { border-color: #667eea; box-shadow: 0 4px 12px rgba(102,126,234,0.15); transform: translateY(-2px); }
            @media (prefers-color-scheme:dark){ .ai-suggestion-card { background: #374151; border-color: #4b5563; } .ai-suggestion-card:hover { border-color: #667eea; } }
            .ai-suggestion-checkbox { display: flex; align-items: center; gap: 10px; cursor: pointer; margin-bottom: 8px; }
            .ai-suggestion-checkbox input { width: 18px; height: 18px; accent-color: #667eea; cursor: pointer; }
            .ai-suggestion-type { font-weight: 600; font-size: 14px; color: #1f2937; }
            @media (prefers-color-scheme:dark){ .ai-suggestion-type { color: #f3f4f6; } }
            .ai-suggestion-desc { font-size: 13px; color: #4b5563; margin: 0 0 12px 28px; line-height: 1.5; }
            @media (prefers-color-scheme:dark){ .ai-suggestion-desc { color: #d1d5db; } }
            .ai-suggestion-original,.ai-suggestion-example { font-size: 12px; margin-left: 28px; padding: 8px 12px; border-radius: 6px; margin-bottom: 8px; line-height: 1.5; }
            .ai-suggestion-original { background: #fee2e2; color: #991b1b; border-left: 3px solid #ef4444; }
            .ai-suggestion-example { background: #d1fae5; color: #065f46; border-left: 3px solid #10b981; }
            .ai-suggestion-original .label,.ai-suggestion-example .label { font-weight: 600; margin-right: 6px; opacity: 0.8; }
            @media (prefers-color-scheme:dark){ .ai-suggestion-original { background: rgba(239,68,68,0.15); color: #fca5a5; } .ai-suggestion-example { background: rgba(16,185,129,0.15); color: #6ee7b7; } }
            .ai-modal-footer { display: flex; gap: 12px; padding: 20px 24px; border-top: 1px solid rgba(0,0,0,0.1); background: #f9fafb; }
            @media (prefers-color-scheme:dark){ .ai-modal-footer { background: #374151; border-top-color: rgba(255,255,255,0.1); } }
            .ai-btn { flex: 1; padding: 12px 20px; border-radius: 10px; font-size: 14px; font-weight: 600; cursor: pointer; border: none; transition: all 0.25s; display: flex; align-items: center; justify-content: center; gap: 8px; }
            .ai-btn:disabled { opacity: 0.5; cursor: not-allowed; }
            .ai-btn-secondary { background: #e5e7eb; color: #374151; }
            .ai-btn-secondary:hover:not(:disabled) { background: #d1d5db; transform: translateY(-1px); }
            @media (prefers-color-scheme:dark){ .ai-btn-secondary { background: #4b5563; color: #f3f4f6; } .ai-btn-secondary:hover:not(:disabled){ background: #6b7280; } }
            .ai-btn-primary { background: linear-gradient(135deg,#667eea 0%,#764ba2 100%); color: white; }
            .ai-btn-primary:hover:not(:disabled) { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(102,126,234,0.4); }
            .ai-toast { position: fixed; top: 24px; right: 24px; padding: 14px 20px; border-radius: 10px; font-size: 14px; font-weight: 500; box-shadow: 0 10px 25px rgba(0,0,0,0.15); z-index: 1000000; opacity: 0; transform: translateY(-20px); transition: all 0.3s; }
            .ai-toast-show { opacity: 1; transform: translateY(0); }
            .ai-toast-success { background: linear-gradient(135deg,#10b981 0%,#059669 100%); color: white; }
            @media (max-width:640px){ .ai-modal-container { width: 95%; max-height: 90vh; } .ai-modal-header { padding: 16px 20px; } .ai-modal-body { padding: 16px; } .ai-modal-footer { flex-direction: column; padding: 16px; } .ai-btn { width: 100%; } }
        `;
        
        const styleEl = document.createElement('style');
        styleEl.id = 'ai-assistant-styles';
        styleEl.textContent = styles;
        document.head.appendChild(styleEl);
    }
    
    // === 2. 编辑器操作 ===
    function getEditorContent() {
        const cm = document.querySelector('.CodeMirror')?.CodeMirror;
        if (cm) return cm.getValue();
        return document.getElementById('id_body')?.value || '';
    }
    
    function setEditorContent(content) {
        const cm = document.querySelector('.CodeMirror')?.CodeMirror;
        if (cm) {
            cm.setValue(content);
            if (cm.triggerOnChange) cm.triggerOnChange();
        } else {
            const ta = document.getElementById('id_body');
            if (ta) ta.value = content;
        }
    }
    
    function getArticleId() {
        const pathname = window.location.pathname;
        const match = pathname.match(/\/article\/(\d+)(?:\/|$)/);
        return match ? match[1] : null;
    }
    
    // === 3. Modal 创建 ===
    function createModal() {
        if (document.getElementById('ai-assistant-modal')) return;
        
        const modal = document.createElement('div');
        modal.id = 'ai-assistant-modal';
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
                    <div class="ai-empty-state">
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
        
        // 绑定事件
        modal.querySelector('.ai-modal-overlay').addEventListener('click', closeModal);
        modal.querySelector('.ai-modal-close').addEventListener('click', closeModal);
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && modal.classList.contains('ai-modal-active')) {
                closeModal();
            }
        });
        
        modal.querySelector('#ai-one-click-polish').addEventListener('click', doOneClickPolish);
        modal.querySelector('#ai-apply-selected').addEventListener('click', applySelectedSuggestions);
        
        modal.addEventListener('change', function(e) {
            if (e.target.type === 'checkbox') {
                updateApplyButtonState();
            }
        });
    }
    
    // === 4. Modal 控制 ===
    function openModal() {
        createModal();
        
        const modal = document.getElementById('ai-assistant-modal');
        const loadingState = modal.querySelector('.ai-loading-state');
        const suggestionsList = modal.querySelector('.ai-suggestions-list');
        const emptyState = modal.querySelector('.ai-empty-state');
        const applyBtn = modal.querySelector('#ai-apply-selected');
        
        suggestions = [];
        originalContent = getEditorContent();
        currentArticleId = getArticleId();
        
        modal.classList.add('ai-modal-active');
        
        loadingState.style.display = 'flex';
        suggestionsList.style.display = 'none';
        emptyState.style.display = 'none';
        applyBtn.disabled = true;
        
        // 调用分析接口
        analyzeContent(loadingState, suggestionsList, emptyState);
    }
    
    function closeModal() {
        const modal = document.getElementById('ai-assistant-modal');
        if (modal) {
            modal.classList.remove('ai-modal-active');
        }
    }
    
    // === 5. AI 分析 ===
    async function analyzeContent(loadingState, suggestionsList, emptyState) {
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
            emptyState.innerHTML = '<span class="ai-icon">❌</span><p>分析失败: ' + error.message + '</p>';
            emptyState.style.display = 'flex';
        }
    }
    
    // === 6. 渲染建议卡片 ===
    function renderSuggestions(suggestions) {
        const container = document.querySelector('.ai-suggestions-list');
        container.innerHTML = '';
        
        const typeEmojis = {
            '表达优化': '📝', '句式结构': '🔄', '段落组织': '📋',
            '语气风格': '🎭', '专业度': '📚', '可读性': '👁️',
            '结构完整性': '🏗️', '默认': '💡'
        };
        
        suggestions.forEach(function(suggestion, index) {
            const emoji = typeEmojis[suggestion.type] || typeEmojis['默认'];
            
            const card = document.createElement('div');
            card.className = 'ai-suggestion-card';
            card.style.animationDelay = (index * 0.08) + 's';
            
            card.innerHTML = `
                <label class="ai-suggestion-checkbox">
                    <input type="checkbox" data-index="${index}" checked>
                    <span class="ai-suggestion-type">${emoji} ${suggestion.type}</span>
                </label>
                <p class="ai-suggestion-desc">${suggestion.description}</p>
                ${suggestion.original ? '<div class="ai-suggestion-original"><span class="label">原文:</span> ' + suggestion.original + '</div>' : ''}
                ${suggestion.example ? '<div class="ai-suggestion-example"><span class="label">示例:</span> ' + suggestion.example + '</div>' : ''}
            `;
            
            container.appendChild(card);
        });
        
        updateApplyButtonState();
    }
    
    function updateApplyButtonState() {
        const modal = document.getElementById('ai-assistant-modal');
        if (!modal) return;
        
        const checkboxes = modal.querySelectorAll('.ai-suggestion-checkbox input[type="checkbox"]');
        const applyBtn = modal.querySelector('#ai-apply-selected');
        
        const checkedCount = Array.from(checkboxes).filter(function(cb) { return cb.checked; }).length;
        applyBtn.disabled = checkedCount === 0;
        
        applyBtn.innerHTML = checkedCount > 0 
            ? '<span>✅</span> 应用选中建议 (' + checkedCount + ')'
            : '<span>✅</span> 应用选中建议';
    }
    
    // === 7. 应用选中建议 ===
    async function applySelectedSuggestions() {
        const modal = document.getElementById('ai-assistant-modal');
        const checkboxes = modal.querySelectorAll('.ai-suggestion-checkbox input[type="checkbox"]:checked');
        
        if (checkboxes.length === 0) return;
        
        // 生成自定义 prompt
        var selectedSuggestions = Array.from(checkboxes).map(function(cb) {
            return suggestions[parseInt(cb.dataset.index)];
        });
        
        var customPrompt = selectedSuggestions.map(function(s, i) {
            return (i + 1) + '. 【' + s.type + '】' + s.description;
        }).join('\n');
        
        var fullPrompt = '请根据以下要求修改文章：\n\n' + customPrompt;
        
        // 显示加载状态
        var applyBtn = modal.querySelector('#ai-apply-selected');
        var originalText = applyBtn.innerHTML;
        applyBtn.disabled = true;
        applyBtn.innerHTML = '<span class="ai-spinner" style="width:16px;height:16px;"></span> AI 处理中...';
        
        try {
            var response = await fetch('/api/ai-polish/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    text: originalContent,
                    article_id: currentArticleId,
                    custom_prompt: fullPrompt
                })
            });
            
            var data = await response.json();
            
            if (data.success && data.polished) {
                setEditorContent(data.polished);
                closeModal();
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
    
    // === 8. 一键润色 ===
    async function doOneClickPolish() {
        closeModal();
        
        var btn = document.getElementById('ai-polish-btn');
        if (!btn) return;
        
        var btnText = document.getElementById('ai-btn-text');
        if (!btnText) return;
        
        var originalText = btnText.innerText;
        
        btn.style.opacity = '0.7';
        btn.style.pointerEvents = 'none';
        
        var dots = 0;
        var loadingInterval = setInterval(function() {
            dots = (dots + 1) % 4;
            btnText.innerText = 'AI 思考中' + '.'.repeat(dots);
        }, 400);
        
        var content = getEditorContent();
        
        if (!content || content.trim().length < 10) {
            clearInterval(loadingInterval);
            btnText.innerText = originalText;
            btn.style.opacity = '1';
            btn.style.pointerEvents = 'auto';
            alert('内容太短，至少需要10个字符');
            return;
        }
        
        try {
            var response = await fetch('/api/ai-polish/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: content, article_id: getArticleId() })
            });
            
            var data = await response.json();
            
            clearInterval(loadingInterval);
            
            if (data.success && data.polished) {
                btnText.innerText = '✅ 润色成功！';
                setEditorContent(data.polished);
                setTimeout(function() {
                    btnText.innerText = '✨ AI润色';
                    btn.style.opacity = '1';
                    btn.style.pointerEvents = 'auto';
                }, 2000);
            } else {
                btnText.innerText = '❌ 失败';
                setTimeout(function() {
                    btnText.innerText = '✨ AI润色';
                    btn.style.opacity = '1';
                    btn.style.pointerEvents = 'auto';
                }, 1500);
                alert('润色失败: ' + (data.error || '未知错误'));
            }
        } catch (error) {
            clearInterval(loadingInterval);
            btnText.innerText = '❌ 错误';
            setTimeout(function() {
                btnText.innerText = '✨ AI润色';
                btn.style.opacity = '1';
                btn.style.pointerEvents = 'auto';
            }, 1500);
            alert('润色失败: ' + error.message);
        }
    }
    
    // === 9. Toast 提示 ===
    function showToast(message, type) {
        var toast = document.createElement('div');
        toast.className = 'ai-toast ai-toast-' + type;
        toast.textContent = message;
        document.body.appendChild(toast);
        
        requestAnimationFrame(function() {
            toast.classList.add('ai-toast-show');
        });
        
        setTimeout(function() {
            toast.classList.remove('ai-toast-show');
            setTimeout(function() { toast.remove(); }, 300);
        }, 3000);
    }
    
    // === 10. 按钮创建 ===
    function createButton() {
        if (document.getElementById('ai-polish-btn')) return;
        
        var btn = document.createElement('div');
        btn.id = 'ai-polish-btn';
        btn.innerHTML = '<span id="ai-btn-text">✨ AI润色</span>';
        
        btn.style.cssText = 'position:fixed!important;right:30px!important;bottom:100px!important;z-index:999999!important;background:#10a37f!important;color:white!important;padding:12px 24px!important;border-radius:6px!important;cursor:pointer!important;box-shadow:0 4px 12px rgba(0,0,0,0.15)!important;font-weight:500!important;font-size:14px!important;border:none!important;transition:all 0.3s ease!important;';
        
        btn.onmouseover = function() {
            this.style.background = '#0e8c6c!important';
            this.style.transform = 'translateY(-2px)!important';
            this.style.boxShadow = '0 6px 16px rgba(0,0,0,0.2)!important';
        };
        
        btn.onmouseout = function() {
            this.style.background = '#10a37f!important';
            this.style.transform = 'translateY(0)!important';
            this.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)!important';
        };
        
        btn.onclick = function() {
            openModal();
        };
        
        document.body.appendChild(btn);
        console.log('AI Assistant: Button added to DOM');
    }
    
    // === 11. 初始化 ===
    function init() {
        injectStyles();
        createButton();
    }
    
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
    
})();
