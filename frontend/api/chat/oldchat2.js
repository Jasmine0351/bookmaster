// api/chat/chat.js - 前端DeepSeek问答机器人实现
class ChatBot {
    constructor() {
        this.messages = [];
        this.currentRole = "通用助手";
        this.roleDescription = "一个知识渊博、友好乐于助人的助手";
        this.apiKey = "sk-04ac96646b0243a2925d8b3550f9717b";
        this.baseURL = "https://api.deepseek.com/v1";
        
        this.roles = {
            "通用助手": "一个知识渊博、友好乐于助人的助手",
            "孔子": "中国古代伟大的思想家、教育家，儒家学派的创始人。提倡仁、义、礼、智、信的道德观念",
            "苏格拉底": "古希腊著名哲学家，被誉为西方哲学的奠基者。以问答法和'我知道我一无所知'的谦逊态度著称",
            "爱因斯坦": "著名物理学家，相对论的创立者，对量子力学、统计力学等领域有重要贡献",
            "鲁迅": "中国现代文学家、思想家、革命家，以批判现实主义著称",
            "诸葛亮": "三国时期蜀汉丞相，杰出的政治家、军事家，以智慧和忠诚闻名",
            "达芬奇": "文艺复兴时期的博学家，画家、发明家、科学家，代表作有《蒙娜丽莎》等",
            "牛顿": "英国物理学家、数学家，经典力学的奠基人，发现万有引力定律",
            "居里夫人": "波兰裔法国籍物理学家、化学家，放射性研究的先驱，两次获得诺贝尔奖"
        };
        
        this.initializeChat();
    }
    
    initializeChat() {
        this.createChatInterface();
        this.loadSettings();
    }
    
    createChatInterface() {
        // 创建聊天界面
        const chatContainer = document.createElement('div');
        chatContainer.id = 'chat-container';
        chatContainer.className = 'chat-container';
        chatContainer.innerHTML = `
            <div class="chat-header">
                <h3>🎭 角色扮演问答机器人</h3>
                <div class="role-selector">
                    <select id="role-select">
                        <option value="通用助手">通用助手</option>
                        <option value="孔子">孔子</option>
                        <option value="苏格拉底">苏格拉底</option>
                        <option value="爱因斯坦">爱因斯坦</option>
                        <option value="鲁迅">鲁迅</option>
                        <option value="诸葛亮">诸葛亮</option>
                        <option value="达芬奇">达芬奇</option>
                        <option value="牛顿">牛顿</option>
                        <option value="居里夫人">居里夫人</option>
                        <option value="自定义">自定义</option>
                    </select>
                    <input type="text" id="custom-role" placeholder="自定义角色描述" style="display:none;">
                    <button id="clear-history">🗑️ 清空对话</button>
                </div>
            </div>
            <div class="chat-messages" id="chat-messages">
                <div class="message assistant">
                    <div class="message-content">
                        <strong>助手:</strong> 您好！我是${this.roleDescription}，请选择一个角色开始对话。
                    </div>
                </div>
            </div>
            <div class="chat-input-area">
                <input type="text" id="user-input" placeholder="请输入您的问题..." />
                <button id="send-btn">发送</button>
            </div>
        `;
        
        // 添加样式
        this.addChatStyles();
        
        // 将聊天界面添加到页面中
        document.body.appendChild(chatContainer);
        
        // 绑定事件
        this.bindEvents();
    }
    
    addChatStyles() {
        const style = document.createElement('style');
        style.textContent = `
            .chat-container {
                position: fixed;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                width: 80%;
                max-width: 800px;
                height: 70vh;
                background: white;
                border: 1px solid #ddd;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                display: flex;
                flex-direction: column;
                z-index: 1000;
            }
            
            .chat-header {
                padding: 15px;
                background: #f5f5f5;
                border-bottom: 1px solid #ddd;
            }
            
            .role-selector {
                margin-top: 10px;
            }
            
            .role-selector select, .role-selector input {
                margin-right: 10px;
                padding: 5px;
            }
            
            .chat-messages {
                flex: 1;
                overflow-y: auto;
                padding: 15px;
            }
            
            .message {
                margin-bottom: 15px;
                display: flex;
            }
            
            .message.user {
                justify-content: flex-end;
            }
            
            .message.assistant {
                justify-content: flex-start;
            }
            
            .message-content {
                max-width: 80%;
                padding: 10px 15px;
                border-radius: 18px;
                line-height: 1.5;
            }
            
            .message.user .message-content {
                background: #007bff;
                color: white;
            }
            
            .message.assistant .message-content {
                background: #e9ecef;
                color: #333;
            }
            
            .chat-input-area {
                padding: 15px;
                border-top: 1px solid #ddd;
                display: flex;
            }
            
            #user-input {
                flex: 1;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 4px;
                margin-right: 10px;
            }
            
            #send-btn {
                padding: 10px 20px;
                background: #007bff;
                color: white;
                border: none;
                border-radius: 4px;
                cursor: pointer;
            }
            
            #send-btn:hover {
                background: #0056b3;
            }
            
            .typing-indicator {
                color: #666;
                font-style: italic;
                padding: 10px;
            }
        `;
        document.head.appendChild(style);
    }
    
    bindEvents() {
        document.getElementById('send-btn').addEventListener('click', () => this.sendMessage());
        document.getElementById('user-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
        
        document.getElementById('role-select').addEventListener('change', (e) => {
            const role = e.target.value;
            const customRoleInput = document.getElementById('custom-role');
            
            if (role === '自定义') {
                customRoleInput.style.display = 'inline-block';
            } else {
                customRoleInput.style.display = 'none';
                this.switchRole(role);
            }
        });
        
        document.getElementById('custom-role').addEventListener('input', (e) => {
            const customDesc = e.target.value;
            if (customDesc) {
                this.switchRole('自定义', customDesc);
            }
        });
        
        document.getElementById('clear-history').addEventListener('click', () => {
            this.clearHistory();
        });
    }
    
    switchRole(roleName, customDesc = null) {
        this.currentRole = roleName;
        this.roleDescription = customDesc || this.roles[roleName] || "一个知识渊博、友好乐于助人的助手";
        this.messages = []; // 切换角色时清空历史对话
        this.displayMessage("assistant", `角色已切换为: ${roleName}。现在我将以"${this.roleDescription}"的身份与您对话。`);
    }
    
    async sendMessage() {
        const input = document.getElementById('user-input');
        const userInput = input.value.trim();
        
        if (!userInput) return;
        
        // 添加用户消息到历史
        this.messages.push({ role: "user", content: userInput });
        
        // 显示用户消息
        this.displayMessage("user", userInput);
        input.value = '';
        
        // 显示加载指示器
        const typingIndicator = this.showTypingIndicator();
        
        try {
            // 生成AI响应
            const response = await this.generateResponse(userInput);
            
            // 隐藏加载指示器
            typingIndicator.remove();
            
            // 显示AI响应
            this.displayMessage("assistant", response);
            
            // 添加AI响应到历史
            this.messages.push({ role: "assistant", content: response });
            
        } catch (error) {
            typingIndicator.remove();
            const errorMsg = `发生错误: ${error.message}`;
            this.displayMessage("assistant", errorMsg);
            this.messages.push({ role: "assistant", content: errorMsg });
        }
    }
    
    async generateResponse(userInput) {
        // 构建消息历史
        const messages = [
            { role: "system", content: `你现在是：${this.roleDescription}。请始终以这个角色的身份回答问题。` }
        ];
        
        // 添加历史消息（限制为最近10条以控制token使用）
        const recentMessages = this.messages.slice(-10);
        for (const msg of recentMessages) {
            messages.push({ role: msg.role, content: msg.content });
        }
        
        messages.push({ role: "user", content: userInput });
        
        // 模拟API调用（在实际部署时替换为真实的API调用）
        const response = await this.callDeepSeekAPI(messages);
        return response;
    }
    
    async callDeepSeekAPI(messages) {
        // 实际的API调用
        const response = await fetch(`${this.baseURL}/chat/completions`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${this.apiKey}`
            },
            body: JSON.stringify({
                model: "deepseek-chat",
                messages: messages,
                max_tokens: 1500,
                temperature: 0.7
            })
        });
        
        if (!response.ok) {
            throw new Error(`API请求失败: ${response.status} ${response.statusText}`);
        }
        
        const data = await response.json();
        return data.choices[0].message.content;
    }
    
    displayMessage(role, content) {
        const chatMessages = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        messageDiv.innerHTML = `
            <div class="message-content">
                <strong>${role === 'user' ? '您:' : '助手:'}</strong> ${content}
            </div>
        `;
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    showTypingIndicator() {
        const chatMessages = document.getElementById('chat-messages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.textContent = '助手正在思考中...';
        typingDiv.id = 'typing-indicator';
        
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        return typingDiv;
    }
    
    clearHistory() {
        this.messages = [];
        const chatMessages = document.getElementById('chat-messages');
        chatMessages.innerHTML = `
            <div class="message assistant">
                <div class="message-content">
                    <strong>助手:</strong> 对话历史已清空。您可以开始新的对话。
                </div>
            </div>
        `;
    }
    
    loadSettings() {
        // 从localStorage加载设置（如果有的话）
        const savedSettings = localStorage.getItem('chatbotSettings');
        if (savedSettings) {
            const settings = JSON.parse(savedSettings);
            this.currentRole = settings.currentRole || this.currentRole;
            this.roleDescription = settings.roleDescription || this.roleDescription;
            this.messages = settings.messages || [];
        }
    }
    
    saveSettings() {
        // 保存设置到localStorage
        const settings = {
            currentRole: this.currentRole,
            roleDescription: this.roleDescription,
            messages: this.messages
        };
        localStorage.setItem('chatbotSettings', JSON.stringify(settings));
    }
}

// 初始化聊天机器人
document.addEventListener('DOMContentLoaded', () => {
    new ChatBot();
});