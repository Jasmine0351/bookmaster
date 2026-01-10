// chat.js
document.addEventListener('DOMContentLoaded', () => {
    const messageContainer = document.getElementById('chat-messages');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const convIdDisplay = document.getElementById('conv-id');

    let currentConversationId = null;

    // 監聽輸入框變化
    userInput.addEventListener('input', () => {
        sendBtn.disabled = userInput.value.trim() === '';
        userInput.style.height = 'auto';
        userInput.style.height = userInput.scrollHeight + 'px';
    });

    // 點擊發送
    sendBtn.addEventListener('click', sendMessage);

    // 快捷鍵發送
    userInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    async function sendMessage() {
        const text = userInput.value.trim();
        if (!text) return;

        // 1. 添加用戶消息到界面
        appendMessage('user', text);
        userInput.value = '';
        userInput.style.height = 'auto';
        sendBtn.disabled = true;

        // 2. 準備 AI 消息佔位符（打字機效果）
        const aiMsgDiv = appendMessage('ai', '...');
        const contentDiv = aiMsgDiv.querySelector('.message-content');
        contentDiv.innerText = ''; // 清空加載點

        try {
            // 3. 調用流式 API
            const response = await fetch(`${window.API_BASE_URL}/api/chat/stream`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: window.USER_ID,
                    message: text,
                    conversation_id: currentConversationId
                })
            });

            if (!response.ok) throw new Error('網絡連線異常');

            // 4. 讀取數據流
            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let fullText = '';

            while (true) {
                const { value, done } = await reader.read();
                if (done) break;

                const chunk = decoder.decode(value);
                const lines = chunk.split('\n');

                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const dataStr = line.replace('data: ', '').trim();
                        
                        // 處理結束標記
                        if (dataStr === '[DONE]') continue;

                        try {
                            const data = JSON.parse(dataStr);
                            
                            // 更新會話 ID
                            if (data.conversation_id) {
                                currentConversationId = data.conversation_id;
                                convIdDisplay.innerText = currentConversationId.substring(0, 8) + '...';
                            }

                            // 處理消息內容 (Coze 返回結構可能是 data.content 或 data.message)
                            const content = data.content || data.message || '';
                            fullText += content;
                            contentDiv.innerText = fullText; // 即時渲染

                            // 自動滾動到底部
                            messageContainer.scrollTop = messageContainer.scrollHeight;
                        } catch (e) {
                            console.error("解析流數據出錯", e);
                        }
                    }
                }
            }

        } catch (error) {
            contentDiv.innerHTML = `<span style="color: #ef4444;">錯誤: ${error.message}</span>`;
            window.showNotification('發送失敗', error.message, 'error');
        } finally {
            sendBtn.disabled = false;
        }
    }

    function appendMessage(role, text) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${role}-message`;
        msgDiv.innerHTML = `<div class="message-content">${text}</div>`;
        messageContainer.appendChild(msgDiv);
        messageContainer.scrollTop = messageContainer.scrollHeight;
        return msgDiv;
    }
});

// 重置會話
function resetChat() {
    if (confirm('確定要開啟新對話嗎？當前進度將丟失。')) {
        window.location.reload();
    }
}