// roleplay.js
let currentConversationId = null;

/**
 * 开始对话 - 调用 /api/roleplay/chat-with-character
 */
async function startRoleplay() {
    const bookTitle = document.getElementById('book-title').value.trim();
    const roleName = document.getElementById('role-name').value.trim();
    const userInput = document.getElementById('first-input').value.trim();

    if (!bookTitle || !roleName || !userInput) {
        alert("请填写完整信息以开启对话");
        return;
    }

    try {
        // 调用后端控制器中定义的 /chat-with-character 接口
        const result = await window.callApi('/api/roleplay/chat-with-character', 'POST', {
            user_id: window.USER_ID,
            book_title: bookTitle,
            role_name: roleName,
            user_input: userInput
        });

        if (result.success) {
            currentConversationId = result.data.conversation_id;
            
            // 切换 UI
            document.getElementById('setup-area').classList.add('hidden');
            document.getElementById('chat-area').classList.remove('hidden');
            document.getElementById('current-role').innerText = result.data.role_name;
            document.getElementById('current-book').innerText = `《${result.data.book_title}》`;

            // 渲染消息
            appendMessage('user', userInput);
            appendMessage('ai', result.data.response);
        }
    } catch (err) {
        console.error("对话开启失败:", err);
    }
}

/**
 * 继续对话 - 调用 /api/roleplay/continue-conversation
 */
async function sendReply() {
    const userMsgInput = document.getElementById('user-msg');
    const text = userMsgInput.value.trim();
    if (!text) return;

    appendMessage('user', text);
    userMsgInput.value = '';

    try {
        // 后端 service 逻辑：如果没有提供 conversation_id，会自动读取活跃对话
        const result = await window.callApi('/api/roleplay/continue-conversation', 'POST', {
            user_id: window.USER_ID,
            user_input: text,
            conversation_id: currentConversationId
        });

        if (result.success) {
            appendMessage('ai', result.data.response);
            currentConversationId = result.data.conversation_id;
            
            // 后端有退出关键词检测
            if (result.data.is_exit) {
                setTimeout(() => alert("角色对话已结束"), 500);
            }
        }
    } catch (err) {
        appendMessage('ai', "对话发生中断: " + err.message);
    }
}

/**
 * 退出角色扮演 - 调用 /api/roleplay/exit-roleplay
 */
async function exitRoleplay() {
    if (!confirm("确定要结束这段对话吗？")) return;

    try {
        await window.callApi('/api/roleplay/exit-roleplay', 'POST', {
            user_id: window.USER_ID,
            user_input: "退出",
            conversation_id: currentConversationId
        });
        location.reload(); // 刷新回到设置页面
    } catch (err) {
        location.reload();
    }
}

function appendMessage(sender, content) {
    const container = document.getElementById('messages');
    const msgDiv = document.createElement('div');
    msgDiv.className = `msg ${sender}-msg`;
    msgDiv.innerText = content;
    container.appendChild(msgDiv);
    container.scrollTop = container.scrollHeight;
}