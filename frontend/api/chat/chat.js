// frontend/api/chat/chat.js
document.addEventListener('DOMContentLoaded', function() {
    
    // --- 配置区域 ---
    const API_URL = 'http://127.0.0.1:8000/api/chat/ask'; 

    // --- DOM 元素获取 ---
    const roleSelect = document.getElementById('role-select');
    const customRoleInput = document.getElementById('custom-role');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const messagesContainer = document.getElementById('chat-messages');

    // --- 角色选择交互 ---
    if (roleSelect && customRoleInput) {
        roleSelect.addEventListener('change', function() {
            if (this.value === '自定义') {
                customRoleInput.style.display = 'block';
                customRoleInput.focus();
            } else {
                customRoleInput.style.display = 'none';
            }
        });
    }

    // --- 自动调整文本域高度 ---
    if (userInput) {
        userInput.addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = (this.scrollHeight > 150 ? 150 : this.scrollHeight) + 'px';
        });
    }

    // --- 核心：发送消息函数 ---
    async function sendMessage() {
        if (!userInput || !messagesContainer) return;
        
        const message = userInput.value.trim();
        if (!message) return;

        let currentRole = roleSelect.value;
        if (currentRole === '自定义') {
            currentRole = customRoleInput.value.trim() || "通用助手";
        }

        // 显示用户消息
        addMessage(message, 'user');
        
        userInput.value = '';
        userInput.style.height = 'auto';

        const loadingId = 'loading-' + Date.now();
        addMessage('AI 正在思考中...', 'ai', loadingId);

        try {
            const response = await fetch(API_URL, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: message, role: currentRole })
            });

            const data = await response.json();
            removeMessage(loadingId);

            if (data.status === 'success') {
                addMessage(data.reply, 'ai');
            } else {
                addMessage('错误: ' + (data.error || '未知错误'), 'ai');
            }

        } catch (error) {
            console.error('API请求失败:', error);
            removeMessage(loadingId);
            addMessage('连接服务器失败，请确保后端(app.py)正在运行。', 'ai');
        }
    }

    function removeMessage(id) {
        const element = document.getElementById(id);
        if (element) {
            element.remove();
        }
    }

    // --- 辅助功能：添加消息到界面 ---
    function addMessage(content, sender, optionalId = null) {
        if (!messagesContainer) return;
        
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        if (optionalId) messageDiv.id = optionalId;
        
        const avatar = document.createElement('div');
        avatar.className = 'avatar';
        
        if (sender === 'user') {
            avatar.innerHTML = '<i class="fas fa-user"></i>';
        } else {
            // === 🟢 修改点 1：这里改成了使用本地图片 ===
            // 注意：style 是为了防止图片变形，强制铺满圆形
            avatar.innerHTML = '<img src="robot.jpg" alt="AI" style="width:100%; height:100%; border-radius:50%; object-fit:cover;">';
        }
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        
        const bubbleDiv = document.createElement('div');
        bubbleDiv.className = 'message-bubble';
        bubbleDiv.innerHTML = content.replace(/\n/g, '<br>'); 
        
        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        const now = new Date();
        timeDiv.textContent = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;
        
        contentDiv.appendChild(bubbleDiv);
        contentDiv.appendChild(timeDiv);
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(contentDiv);
        
        const welcomeSection = document.querySelector('.welcome-section') || document.querySelector('.welcome-message');
        if (welcomeSection && sender === 'user') {
            welcomeSection.remove();
        }
        
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    // --- 事件绑定 ---
    if (sendBtn) {
        sendBtn.addEventListener('click', function(e) {
            e.preventDefault(); 
            sendMessage();
        });
    }
    
    if (userInput) {
        userInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault(); 
                sendMessage();
            }
        });
    }
    
    // --- 清空对话功能 ---
    window.resetChat = function() {
        if (confirm('确定要开始新的对话吗？当前对话将被清空。')) {
            if (messagesContainer) {
                messagesContainer.innerHTML = `
                    <div class="welcome-message">
                        <h3>欢迎来到角色扮演世界！</h3>
                        <p>选择一个角色开始一段独特的对话体验</p>
                    </div>
                    <div class="message ai-message">
                        <div class="avatar">
                            <img src="robot.jpg" alt="AI" style="width:100%; height:100%; border-radius:50%; object-fit:cover;">
                        </div>
                        <div class="message-content">
                            <div class="message-bubble">
                                <p>你好！我是你的 AI 伙伴。请选择一个角色，让我们开始一段精彩的角色扮演对话吧！</p>
                            </div>
                            <div class="message-time">现在</div>
                        </div>
                    </div>
                `;
            }
        }
    };
});