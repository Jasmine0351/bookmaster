/**
 * 角色扮演聊天模塊 - 終極優化版
 * 1. 修復 [object Object] 顯示
 * 2. 物理截斷 JSON 亂碼噪音
 * 3. 支持 Markdown 氣泡樣式渲染
 * 4. 兼容全局 USER_ID 與 API_BASE_URL
 */
document.addEventListener('DOMContentLoaded', () => {
    const messageContainer = document.getElementById('chat-messages');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const convIdDisplay = document.getElementById('conv-id');

    let currentConversationId = null;

    // 自動調整輸入框高度與按鈕狀態
    userInput.addEventListener('input', () => {
        sendBtn.disabled = userInput.value.trim() === '';
        userInput.style.height = 'auto';
        userInput.style.height = userInput.scrollHeight + 'px';
    });

    // 點擊發送
    sendBtn.addEventListener('click', sendMessage);

    // 快捷鍵發送 (Enter 發送, Shift+Enter 換行)
    userInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    /**
     * 核心發送函數
     */
    async function sendMessage() {
        const text = userInput.value.trim();
        if (!text) return;

        // 1. 添加用戶消息氣泡
        appendMessage('user', text);
        userInput.value = '';
        userInput.style.height = 'auto';
        sendBtn.disabled = true;

        // 2. 準備 AI 消息氣泡佔位符
        const aiMsgDiv = appendMessage('ai', '<div class="typing-indicator"><span></span><span></span><span></span></div>');
        const contentDiv = aiMsgDiv.querySelector('.message-content');
        let fullText = '';

        try {
            // 3. 發起流式請求
            const response = await fetch(`${window.API_BASE_URL}/api/chat/stream`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: window.USER_ID,
                    message: text,
                    conversation_id: currentConversationId
                })
            });

            if (!response.ok) throw new Error(`HTTP 錯誤: ${response.status}`);

            // 4. 讀取 SSE 數據流
            const reader = response.body.getReader();
            const decoder = new TextDecoder();

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;

                const chunk = decoder.decode(value);
                const lines = chunk.split('\n');

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const dataStr = line.replace('data: ', '').trim();
                        if (dataStr === '[DONE]') continue;

                        try {
                            const data = JSON.parse(dataStr);
                            
                            // 更新側邊欄會話 ID
                            if (data.conversation_id && !currentConversationId) {
                                currentConversationId = data.conversation_id;
                                convIdDisplay.innerText = currentConversationId.substring(0, 8) + '...';
                            }

                            // --- 核心過濾：防止顯示元數據對象 ---
                            if (data.msg_type === 'generate_answer_finish') continue;

                            let content = "";
                            if (data.content && typeof data.content === 'string') {
                                content = data.content;
                            } else if (data.message && typeof data.message.content === 'string') {
                                content = data.message.content;
                            }

                            if (content) {
                                // --- 物理截斷結尾的 JSON 噪聲 ---
                                const noiseIndex = content.indexOf('{"msg_type"');
                                if (noiseIndex !== -1) {
                                    content = content.substring(0, noiseIndex);
                                }
                                
                                // 移除流式傳輸中的特殊前綴
                                content = content.replace(/^~|~$/g, '');

                                fullText += content;
                                // 渲染 Markdown 格式
                                contentDiv.innerHTML = formatMarkdown(fullText);
                                messageContainer.scrollTop = messageContainer.scrollHeight;
                            }
                        } catch (e) {
                            console.error("解析流數據行失敗", e);
                        }
                    }
                }
            }

        } catch (error) {
            contentDiv.innerHTML = `<span style="color: #ef4444;">系統錯誤: ${error.message}</span>`;
            window.showNotification('發送失敗', error.message, 'error');
        } finally {
            sendBtn.disabled = false;
        }
    }

    /**
     * Markdown 渲染器：處理標題、列表、加粗與換行
     */
    function formatMarkdown(text) {
        if (!text) return '';
        return text
            // 處理標題 ###
            .replace(/### (.*)/g, '<h3 class="chat-h3">$1</h3>')
            // 處理列表 - **關鍵字** 內容
            .replace(/^- \*\*(.*?)\*\*(.*)/gm, '<div class="list-item"><strong>$1</strong>$2</div>')
            // 處理普通加粗 **文字**
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            // 處理換行
            .replace(/\n/g, '<br>')
            // 清理連續多個換行
            .replace(/(<br>){3,}/g, '<br><br>');
    }

    /**
     * 創建消息氣泡
     */
    function appendMessage(role, content) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${role}-message`;
        msgDiv.innerHTML = `<div class="message-content">${content}</div>`;
        messageContainer.appendChild(msgDiv);
        messageContainer.scrollTop = messageContainer.scrollHeight;
        return msgDiv;
    }
});

/**
 * 全局重置會話
 */
window.resetChat = function() {
    if (confirm('確定要開啟新對話嗎？當前內容將被清空。')) {
        window.location.reload();
    }
};