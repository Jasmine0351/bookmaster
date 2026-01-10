// frontend/api/game/game.js

document.addEventListener('DOMContentLoaded', function() {
    
    // === 1. 配置与状态 ===
    const API_BASE = 'http://127.0.0.1:8000/api/game';
    
    // DOM 元素
    const userIdInput = document.getElementById('user-id');
    const bookNameInput = document.getElementById('book-name');
    const startBtn = document.getElementById('start-btn');
    const resumeBtn = document.getElementById('resume-btn');
    const saveBtn = document.getElementById('save-btn');
    const hpVal = document.getElementById('hp-val');
    const hpBar = document.getElementById('hp-bar');
    const roundVal = document.getElementById('round-val');
    const storyContainer = document.getElementById('story-container');
    const choicesContainer = document.getElementById('choices-container');
    const loadingOverlay = document.getElementById('loading-overlay');

    // 初始化 User ID
    let userId = localStorage.getItem('avg_user_id');
    if (!userId) {
        userId = 'user_' + Math.random().toString(36).substr(2, 9);
        localStorage.setItem('avg_user_id', userId);
    }
    if (userIdInput) userIdInput.value = userId;

    // === 工具函数：清理文本（仅用于显示，不用于数据传输） ===
    function cleanText(text) {
        if (!text) return "";
        return text
            .replace(/\*/g, '')      // 去掉所有星号
            .replace(/#+\s*/g, '')   // 去掉井号和后面的空格
            .trim();
    }

    // === 2. 核心 API 调用函数 ===

    async function apiCall(endpoint, method, body = null) {
        setLoading(true);
        try {
            const options = {
                method: method,
                headers: { 'Content-Type': 'application/json' }
            };
            if (body) options.body = JSON.stringify(body);

            const res = await fetch(`${API_BASE}${endpoint}`, options);
            
            // 处理 500 或 422 错误，避免直接崩溃
            if (!res.ok) {
                const errorText = await res.text();
                console.error("API Error:", errorText);
                throw new Error(`服务器连接失败 (${res.status}): 可能AI服务响应超时，请重试。`);
            }

            const data = await res.json();
            if (!data.success) throw new Error(data.error || '业务逻辑错误');

            return data.data;

        } catch (err) {
            console.error(err);
            // 在界面上友好提示错误
            alert('发生错误: ' + err.message);
            return null;
        } finally {
            setLoading(false);
        }
    }

    // 开始游戏
    async function startGame() {
        const bookName = bookNameInput.value.trim();
        if (!bookName) return alert('请输入书籍名称');

        storyContainer.innerHTML = ''; 
        
        const data = await apiCall('/start', 'POST', {
            user_id: userId,
            book_name: bookName
        });

        if (data) updateUI(data, true);
    }

    // 玩家行动 (选择选项)
    async function makeChoice(originalChoiceText) {
        // 1. 在界面上显示用户的选择（显示清理过的文本，好看）
        appendStoryText(cleanText(originalChoiceText), 'user');

        // 2. 发送给后端（必须是原始文本，包含符号，确保后端能匹配）
        const data = await apiCall('/action', 'POST', {
            user_id: userId,
            choice: originalChoiceText 
        });

        if (data) updateUI(data);
    }

    // 恢复状态
    async function resumeGame() {
        const data = await apiCall(`/state/${userId}`, 'GET');
        if (data) {
            storyContainer.innerHTML = ''; 
            if (data.history && data.history.length > 0) {
                data.history.forEach(h => {
                    appendStoryText(cleanText(h.choice), 'user');
                    appendStoryText(cleanText(h.response), 'ai');
                });
            }
            updateUI(data); 
        }
    }

    // 保存进度
    async function saveGame() {
        await apiCall(`/save/${userId}`, 'POST');
        alert('游戏已保存到数据库');
    }

    // === 3. UI 更新逻辑 ===

    function updateUI(gameState, isStart = false) {
        if (hpVal) hpVal.innerText = gameState.hp;
        if (roundVal) roundVal.innerText = gameState.round;
        
        if (hpBar) {
            const hpPercent = Math.max(0, Math.min(100, gameState.hp));
            hpBar.style.width = `${hpPercent}%`;
            hpBar.style.background = hpPercent < 30 ? '#ff4757' : '#2ed573';
        }

        if (saveBtn) saveBtn.disabled = false;

        if (gameState.content) {
            appendStoryText(cleanText(gameState.content), 'ai');
        }

        renderChoices(gameState.choices, gameState.game_over);

        if (gameState.game_over) {
            const endingText = cleanText(gameState.ending || '游戏结束');
            appendStoryText(`<strong>${endingText}</strong>`, 'ai');
            if (saveBtn) saveBtn.disabled = true;
        }
    }

    function renderChoices(choices, isGameOver) {
        choicesContainer.innerHTML = ''; 

        if (isGameOver) {
            const restartBtn = document.createElement('button');
            restartBtn.className = 'choice-btn';
            restartBtn.innerText = '重新开始';
            restartBtn.onclick = startGame;
            choicesContainer.appendChild(restartBtn);
            return;
        }

        if (choices && choices.length > 0) {
            choices.forEach(choice => {
                const btn = document.createElement('button');
                btn.className = 'choice-btn';
                
                // === 关键修改点 ===
                // 按钮上：显示“干净”的文字 (用户看着舒服)
                btn.innerText = cleanText(choice); 
                
                // 点击事件：传递“原始”的文字 (后端逻辑需要)
                // 这样后端就不会报 "Could not find full text" 了
                btn.onclick = () => makeChoice(choice); 
                
                choicesContainer.appendChild(btn);
            });
        } else {
            choicesContainer.innerHTML = '<p style="color:#888;">等待命运的审判...</p>';
        }
    }

    function appendStoryText(text, type) {
        const div = document.createElement('div');
        div.className = `story-text-block ${type}`;
        div.innerHTML = text.replace(/\n/g, '<br>');
        storyContainer.appendChild(div);
        setTimeout(() => {
            storyContainer.scrollTop = storyContainer.scrollHeight;
        }, 100);
    }

    function setLoading(isLoading) {
        if (loadingOverlay) loadingOverlay.style.display = isLoading ? 'flex' : 'none';
    }

    // === 4. 事件绑定 ===
    if(startBtn) startBtn.addEventListener('click', startGame);
    if(resumeBtn) resumeBtn.addEventListener('click', resumeGame);
    if(saveBtn) saveBtn.addEventListener('click', saveGame);
});