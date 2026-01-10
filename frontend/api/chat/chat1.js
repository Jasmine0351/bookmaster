// 配置
const API_BASE = 'http://localhost:8000'; // 根据你的后端修改
const API_NORMAL = `${API_BASE}/api/chat/message`;
const API_STREAM = `${API_BASE}/api/chat/stream`;

// 调试模式
const DEBUG_MODE = true;

// 状态管理
let state = {
    userId: 'test_user_001',
    currentConversationId: null,
    conversations: [],
    isStreaming: false,
    isWaiting: false
};

// DOM 元素
const elements = {
    messageInput: document.getElementById('messageInput'),
    sendBtn: document.getElementById('sendBtn'),
    messagesContainer: document.getElementById('messagesContainer'),
    streamToggle: document.getElementById('streamToggle'),
    userIdInput: document.getElementById('userIdInput'),
    conversationList: document.getElementById('conversationList'),
    currentConversationId: document.getElementById('currentConversationId'),
    currentConversationTitle: document.getElementById('currentConversationTitle'),
    apiStatus: document.getElementById('apiStatus'),
    connectionType: document.getElementById('connectionType'),
    newChatBtn: document.getElementById('newChatBtn'),
    clearChatBtn: document.getElementById('clearChatBtn'),
    userName: document.getElementById('userName'),
    userId: document.getElementById('userId')
};

// 初始化
function init() {
    loadConversations();
    bindEvents();
    updateUI();
}

// 加载会话历史
function loadConversations() {
    const saved = localStorage.getItem('chat_conversations');
    if (saved) {
        state.conversations = JSON.parse(saved);
        renderConversationList();
    }
}

// 保存会话历史
function saveConversations() {
    localStorage.setItem('chat_conversations', JSON.stringify(state.conversations));
}

// 绑定事件
function bindEvents() {
    elements.sendBtn.addEventListener('click', sendMessage);
    elements.messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    elements.streamToggle.addEventListener('change', () => {
        state.isStreaming = elements.streamToggle.checked;
        updateConnectionType();
    });

    elements.userIdInput.addEventListener('change', (e) => {
        state.userId = e.target.value.trim() || 'anonymous';
        updateUserInfo();
    });

    elements.newChatBtn.addEventListener('click', createNewConversation);
    elements.clearChatBtn.addEventListener('click', clearCurrentChat);
    elements.messageInput.addEventListener('input', autoResizeTextarea);
}

// 更新UI
function updateUI() {
    updateUserInfo();
    updateConnectionType();
}

function updateUserInfo() {
    elements.userName.textContent = `用户 ${state.userId.substring(0, 8)}`;
    elements.userId.textContent = `ID: ${state.userId}`;
}

function updateConnectionType() {
    const type = state.isStreaming ? '流式' : '非流式';
    elements.connectionType.textContent = type;
    elements.apiStatus.textContent = '就绪';
}

// 自动调整输入框高度
function autoResizeTextarea() {
    const textarea = elements.messageInput;
    textarea.style.height = 'auto';
    textarea.style.height = Math.min(textarea.scrollHeight, 150) + 'px';
}

// 创建新会话
function createNewConversation() {
    const conversationId = 'conv_' + Date.now();
    const newConversation = {
        id: conversationId,
        title: '新会话 ' + new Date().toLocaleTimeString(),
        messages: [],
        createdAt: new Date().toISOString()
    };

    state.conversations.unshift(newConversation);
    state.currentConversationId = conversationId;
    
    saveConversations();
    renderConversationList();
    clearMessageDisplay();
    updateConversationTitle();
    
    showNotification('已创建新会话');
}

// 切换会话
function switchConversation(conversationId) {
    state.currentConversationId = conversationId;
    renderMessages();
    updateConversationTitle();
}

// 更新会话标题
function updateConversationTitle() {
    const conv = state.conversations.find(c => c.id === state.currentConversationId);
    if (conv) {
        elements.currentConversationTitle.textContent = conv.title;
        elements.currentConversationId.textContent = `ID: ${conv.id.substring(0, 10)}...`;
    }
}

// 渲染会话列表
function renderConversationList() {
    elements.conversationList.innerHTML = '';
    
    state.conversations.forEach(conv => {
        const item = document.createElement('div');
        item.className = `conversation-item ${conv.id === state.currentConversationId ? 'active' : ''}`;
        item.innerHTML = `
            <div class="conversation-title">${conv.title}</div>
            <div class="conversation-preview">${conv.messages.length} 条消息</div>
        `;
        item.addEventListener('click', () => switchConversation(conv.id));
        elements.conversationList.appendChild(item);
    });
}

// 渲染消息
function renderMessages() {
    clearMessageDisplay();
    
    const conv = state.conversations.find(c => c.id === state.currentConversationId);
    if (!conv || conv.messages.length === 0) {
        addWelcomeMessage();
        return;
    }
    
    conv.messages.forEach(msg => {
        addMessageToDisplay(msg.text, msg.sender, msg.time, msg.isStreaming);
    });
    
    scrollToBottom();
}

// 添加欢迎消息
function addWelcomeMessage() {
    const welcomeMsg = document.createElement('div');
    welcomeMsg.className = 'message bot';
    welcomeMsg.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            <div class="message-text">
                你好！我是智能助手，请问有什么可以帮助您的？
            </div>
            <div class="message-time">刚刚</div>
        </div>
    `;
    elements.messagesContainer.appendChild(welcomeMsg);
}

// 清空消息显示
function clearMessageDisplay() {
    elements.messagesContainer.innerHTML = '';
}

// 清空当前聊天
function clearCurrentChat() {
    if (!state.currentConversationId) return;
    
    const conv = state.conversations.find(c => c.id === state.currentConversationId);
    if (conv) {
        conv.messages = [];
        saveConversations();
        renderMessages();
        showNotification('已清空当前会话');
    }
}

// 发送消息
async function sendMessage() {
    const message = elements.messageInput.value.trim();
    if (!message || state.isWaiting) return;

    if (!state.currentConversationId) {
        createNewConversation();
    }

    addMessageToDisplay(message, 'user', new Date().toLocaleTimeString());
    elements.messageInput.value = '';
    autoResizeTextarea();
    
    const conv = state.conversations.find(c => c.id === state.currentConversationId);
    if (conv) {
        conv.messages.push({
            text: message,
            sender: 'user',
            time: new Date().toLocaleTimeString()
        });
    }

    const requestData = {
        user_id: state.userId,
        message: message,
        conversation_id: state.currentConversationId || undefined
    };

    state.isWaiting = true;
    elements.sendBtn.disabled = true;
    elements.apiStatus.textContent = '发送中...';

    try {
        if (state.isStreaming) {
            await sendStreamMessage(requestData);
        } else {
            await sendNormalMessage(requestData);
        }
    } catch (error) {
        console.error('发送失败:', error);
        addMessageToDisplay(`抱歉，消息发送失败：${error.message}`, 'bot', new Date().toLocaleTimeString());
        elements.apiStatus.textContent = '发送失败';
        showNotification('发送失败: ' + error.message, true);
    } finally {
        state.isWaiting = false;
        elements.sendBtn.disabled = false;
        saveConversations();
        scrollToBottom();
    }
}

// 发送非流式消息
async function sendNormalMessage(data) {
    elements.apiStatus.textContent = '等待响应...';
    
    const response = await fetch(API_NORMAL, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(data)
    });

    if (!response.ok) {
        if (response.status === 422) {
            const errorData = await response.json();
            showDebugInfo('验证错误', errorData);
            throw new Error(`验证错误: ${JSON.stringify(errorData.detail)}`);
        }
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    const result = await response.json();
    showDebugInfo('API响应', result);
    
    if (result.success || result.data || result.message) {
        let replyText = extractResponseText(result);
        
        if (!replyText) {
            replyText = '收到响应但无法解析内容格式';
            showDebugInfo('无法解析的响应', result);
        }
        
        addMessageToDisplay(replyText, 'bot', new Date().toLocaleTimeString());
        elements.apiStatus.textContent = '接收完成';
        
        const conv = state.conversations.find(c => c.id === state.currentConversationId);
        if (conv) {
            conv.messages.push({
                text: replyText,
                sender: 'bot',
                time: new Date().toLocaleTimeString()
            });
            
            if (conv.messages.length === 2) {
                const firstUserMessage = conv.messages.find(m => m.sender === 'user')?.text || data.message || '';
                conv.title = (firstUserMessage || '').substring(0, 20) + '...';
                renderConversationList();
            }
        }
    } else {
        throw new Error(result.message || 'API返回失败');
    }
}

// 发送流式消息
async function sendStreamMessage(data) {
    elements.apiStatus.textContent = '流式接收中...';
    
    const response = await fetch(API_STREAM, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Accept': 'text/event-stream'
        },
        body: JSON.stringify(data)
    });

    if (!response.ok) {
        if (response.status === 422) {
            const errorData = await response.json();
            showDebugInfo('验证错误', errorData);
            throw new Error(`验证错误: ${JSON.stringify(errorData.detail)}`);
        }
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
    }

    const messageId = 'msg_' + Date.now();
    addMessageToDisplay('', 'bot', new Date().toLocaleTimeString(), true, messageId);
    
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let fullText = '';

    try {
        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            const chunk = decoder.decode(value);
            const lines = chunk.split('\n').filter(line => line.trim());

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = line.substring(6);
                    if (data === '[DONE]') continue;
                    
                    try {
                        const parsed = JSON.parse(data);
                        showDebugInfo('流式chunk', parsed);

                        // 忽略仅包含空 error/status 的控制性 chunk（后端可能发送 {"error":""} 作为状态）
                        if (parsed && typeof parsed === 'object') {
                            const keys = Object.keys(parsed);
                            if (keys.length === 0) continue;
                            if (keys.length === 1) {
                                const k = keys[0];
                                if ((k === 'error' || k === 'status') && (parsed[k] === '' || parsed[k] == null)) {
                                    // 跳过该 chunk，不当作用户可见文本
                                    continue;
                                }
                            }
                        }

                        const text = extractResponseText(parsed);
                        if (text) {
                            fullText += text;
                            updateStreamingMessage(messageId, fullText);
                        }
                    } catch (e) {
                        if (data.trim() && data !== '[DONE]') {
                            fullText += data;
                            updateStreamingMessage(messageId, fullText);
                        }
                    }
                }
            }
        }

        finishStreamingMessage(messageId, fullText);
        elements.apiStatus.textContent = '流式完成';
        
        const conv = state.conversations.find(c => c.id === state.currentConversationId);
        if (conv) {
            conv.messages.push({
                text: fullText,
                sender: 'bot',
                time: new Date().toLocaleTimeString(),
                isStreaming: true
            });
            
            if (conv.messages.length === 2) {
                const firstUserMessage = conv.messages[0].text;
                conv.title = firstUserMessage.substring(0, 20) + '...';
                renderConversationList();
            }
        }
    } catch (error) {
        console.error('流式读取错误:', error);
        finishStreamingMessage(messageId, fullText + '\n\n[流式响应中断: ' + error.message + ']');
        throw error;
    }
}

// 提取响应文本的通用函数
function extractResponseText(data) {
    if (!data) return '';
    
    // 如果是字符串直接返回
    if (typeof data === 'string') {
        return data;
    }
    
    // 如果是对象，尝试各种可能的字段
    if (typeof data === 'object') {
        // 优先处理常见的嵌套结构：例如 { success: true, message: '发送成功', data: { message: '回复内容' } }
        if (data.data) {
            // 如果 data.data 是字符串，直接返回
            if (typeof data.data === 'string') return data.data;

            // 如果是对象，尝试从内部字段提取文本
            if (typeof data.data === 'object') {
                const innerFields = ['message', 'content', 'text', 'result', 'answer', 'response'];
                for (const f of innerFields) {
                    if (data.data[f] && typeof data.data[f] === 'string') return data.data[f];
                }

                // 兼容 OpenAI 风格的 choices
                if (data.data.choices && data.data.choices[0]) {
                    const choice = data.data.choices[0];
                    if (choice.text) return choice.text;
                    if (choice.message && choice.message.content) return choice.message.content;
                    if (choice.delta && choice.delta.content) return choice.delta.content;
                }
            }
        }

        // 常见顶层字段（作为回退），注意放在嵌套检查之后以避免返回仅表示 "发送成功" 的状态字段
        const possibleFields = ['message', 'content', 'text', 'data', 'result', 'answer', 'response'];
        for (const field of possibleFields) {
            if (data[field] && typeof data[field] === 'string') {
                return data[field];
            }
        }
        
        // 如果是OpenAI兼容格式
        if (data.choices && data.choices[0]) {
            const choice = data.choices[0];
            if (choice.text) return choice.text;
            if (choice.message && choice.message.content) return choice.message.content;
            if (choice.delta && choice.delta.content) return choice.delta.content;
        }
        
        // 如果没有找到文本字段，返回JSON格式
        try {
            return JSON.stringify(data, null, 2);
        } catch (e) {
            return String(data);
        }
    }
    
    // 其他情况转换为字符串
    return String(data);
}

// 添加消息到显示
function addMessageToDisplay(text, sender, time, isStreaming = false, messageId = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender} ${isStreaming ? 'streaming' : ''}`;
    if (messageId) messageDiv.id = messageId;
    
    const avatarIcon = sender === 'user' ? 'fa-user' : 'fa-robot';
    
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas ${avatarIcon}"></i>
        </div>
        <div class="message-content">
            <div class="message-text">${escapeHtml(sanitizeText(text))}</div>
            <div class="message-time">${time}</div>
        </div>
    `;
    
    elements.messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

// 更新流式消息
function updateStreamingMessage(messageId, text) {
    const messageDiv = document.getElementById(messageId);
    if (messageDiv) {
        const textEl = messageDiv.querySelector('.message-text');
        if (textEl) {
            textEl.innerHTML = escapeHtml(sanitizeText(text));
            scrollToBottom();
        }
    }
}

// 完成流式消息
function finishStreamingMessage(messageId, text) {
    const messageDiv = document.getElementById(messageId);
    if (messageDiv) {
        messageDiv.classList.remove('streaming');
        const textEl = messageDiv.querySelector('.message-text');
        if (textEl) {
            textEl.innerHTML = escapeHtml(sanitizeText(text));
        }
    }
}

// 显示调试信息
function showDebugInfo(title, data) {
    if (!DEBUG_MODE) return;
    
    console.group(`🔍 ${title}`);
    console.log('类型:', typeof data);
    console.log('数据:', data);
    if (typeof data === 'object') {
        console.log('JSON:', JSON.stringify(data, null, 2));
    }
    console.groupEnd();
}

// HTML转义
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 清理回复文本：去除 Markdown 标记、多余重复标点与多余空行
function sanitizeText(text) {
    if (!text) return '';
    let t = String(text);

    // 移除 Markdown 表头/标题符号和多余的 #
    t = t.replace(/#{2,}/g, '');

    // 去除粗体/斜体标记 **text** 或 *text* 或 _text_
    t = t.replace(/\*\*(.*?)\*\*/g, '$1');
    t = t.replace(/\*(.*?)\*/g, '$1');
    t = t.replace(/_(.*?)_/g, '$1');

    // 移除反引号和代码块标记
    t = t.replace(/`+/g, '');

    // 把连续换行压缩为最多两个换行，保留段落
    t = t.replace(/\r\n/g, '\n');
    t = t.replace(/\n{3,}/g, '\n\n');

    // 把连续空白字符收敛为单个空格
    t = t.replace(/[ \t]{2,}/g, ' ');

    // 将连续的中文/英文标点合并为单个，例如 "。。。" -> "。"
    t = t.replace(/([。！？?!,.，；;:：]){2,}/g, '$1');

    // 修剪前后空白
    return t.trim();
}

// 滚动到底部
function scrollToBottom() {
    setTimeout(() => {
        elements.messagesContainer.scrollTop = elements.messagesContainer.scrollHeight;
    }, 100);
}

// 显示通知
function showNotification(message, isError = false) {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = 'notification' + (isError ? ' error' : '');
    notification.classList.add('show');
    
    setTimeout(() => {
        notification.classList.remove('show');
    }, 3000);
}

// 启动应用
document.addEventListener('DOMContentLoaded', init);