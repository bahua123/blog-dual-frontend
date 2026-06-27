(function() {
    console.log("AI Polish: Script loaded");

    // 等待DOM加载完成
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }

    function init() {
        // 避免重复创建
        if (document.getElementById('ai-polish-btn')) return;
        createButton();
    }

    // 获取编辑器内容的函数
    function getEditorContent() {
        const cm = document.querySelector('.CodeMirror')?.CodeMirror;
        if (cm) {
            return cm.getValue();
        }
        // 回退到 textarea
        return document.getElementById('id_body')?.value || '';
    }

    // 设置编辑器内容的函数
    function setEditorContent(content) {
        const cm = document.querySelector('.CodeMirror')?.CodeMirror;
        if (cm) {
            cm.setValue(content);
            // 触发 change 事件，让预览更新
            if (cm.triggerOnChange) {
                cm.triggerOnChange();
            }
        } else {
            // 回退到 textarea
            const ta = document.getElementById('id_body');
            if (ta) ta.value = content;
        }
    }

    function createButton() {
        const btn = document.createElement('div');
        btn.id = 'ai-polish-btn';
        btn.innerHTML = '<span id="ai-btn-text">✨ AI润色</span>';
        
        btn.style.cssText = `
            position: fixed !important;
            right: 30px !important;
            bottom: 100px !important;
            z-index: 999999 !important;
            background: #10a37f !important;
            color: white !important;
            padding: 12px 24px !important;
            border-radius: 6px !important;
            cursor: pointer !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15) !important;
            font-weight: 500 !important;
            font-size: 14px !important;
            border: none !important;
            transition: all 0.3s ease !important;
        `;

        btn.onmouseover = function() {
            this.style.background = '#0e8c6c !important';
            this.style.transform = 'translateY(-2px) !important';
            this.style.boxShadow = '0 6px 16px rgba(0,0,0,0.2) !important';
        };

        btn.onmouseout = function() {
            this.style.background = '#10a37f !important';
            this.style.transform = 'translateY(0) !important';
            this.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15) !important';
        };

        document.body.appendChild(btn);
        console.log("AI Polish: Button added to DOM");

        btn.onclick = function() {
            // 打开智能建议 Modal
            if (typeof window.openAIModal === 'function') {
                window.openAIModal();
            } else {
                // 如果 Modal 函数未加载，回退到直接调用 API
                console.warn('AI Modal not loaded, falling back to direct API call');
                doDirectPolish(btn);
            }
        };
    }

    // 直接润色函数
    async function doDirectPolish(btn) {
        const btnText = document.getElementById('ai-btn-text');
        const originalBtnText = btnText.innerText;
        
        // 锁定按钮
        btn.style.opacity = '0.7';
        btn.style.pointerEvents = 'none';
        
        // 启动动态反馈
        let dots = 0;
        const loadingInterval = setInterval(() => {
            dots = (dots + 1) % 4;
            btnText.innerText = 'AI 思考中' + '.'.repeat(dots);
        }, 400);

        // 1. 获取文章内容
        let originalText = getEditorContent();

        if (!originalText || originalText.trim().length < 10) {
            clearInterval(loadingInterval);
            btnText.innerText = originalBtnText;
            btn.style.opacity = '1';
            btn.style.pointerEvents = 'auto';
            alert('内容太短，至少需要10个字符');
            return;
        }

        // 2. 从URL获取文章ID
        let articleId = null;
        const pathname = window.location.pathname;
        const articleIdMatch = pathname.match(/\/article\/(\d+)(?:\/|$)/);
        if (articleIdMatch) {
            articleId = articleIdMatch[1];
        }

        if (!articleId) {
            console.log('新增文章，无文章ID，继续润色');
        }

        console.log(`AI Polish: ${articleId ? 'Article ID = ' + articleId : '新增文章'}, Content length = ${originalText.length}`);

        try {
            // 3. 发送润色请求
            const response = await fetch('/api/ai-polish/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ 
                    text: originalText,
                    article_id: articleId
                })
            });
            
            const data = await response.json();
            
            clearInterval(loadingInterval);
            
            if (data.success) {
                if (data.polished) {
                    btnText.innerText = '✅ 润色成功！';
                    setEditorContent(data.polished);
                    setTimeout(() => {
                        btnText.innerText = '✨ AI润色';
                        btn.style.opacity = '1';
                        btn.style.pointerEvents = 'auto';
                    }, 2000);
                } else {
                    btnText.innerText = '❌ 无返回内容';
                    setTimeout(() => {
                        btnText.innerText = '✨ AI润色';
                        btn.style.opacity = '1';
                        btn.style.pointerEvents = 'auto';
                    }, 1500);
                }
            } else {
                btnText.innerText = '❌ 失败';
                setTimeout(() => {
                    btnText.innerText = '✨ AI润色';
                    btn.style.opacity = '1';
                    btn.style.pointerEvents = 'auto';
                }, 1500);
                alert('润色失败: ' + (data.error || '未知错误'));
            }
        } catch (e) {
            clearInterval(loadingInterval);
            btnText.innerText = '❌ 错误';
            setTimeout(() => {
                btnText.innerText = '✨ AI润色';
                btn.style.opacity = '1';
                btn.style.pointerEvents = 'auto';
            }, 1500);
            alert('润色失败: ' + e.message);
        }
    }

    // 备选：如果第一次没成功，1秒后再试一次
    setTimeout(function() {
        if (!document.getElementById('ai-polish-btn')) {
            createButton();
        }
    }, 1000);

})();
