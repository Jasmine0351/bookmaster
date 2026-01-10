// tarot.js

async function handleDivine() {
    const questionInput = document.getElementById('tarot-question');
    if (!questionInput) return;
    
    const question = questionInput.value.trim();
    if (!question) {
        alert("请输入你想问的问题");
        return;
    }

    // 切换 UI 状态
    const inputSection = document.querySelector('.input-section');
    const loadingArea = document.getElementById('loading-area');
    const resultSection = document.getElementById('result-section');
    
    if(inputSection) inputSection.classList.add('hidden');
    if(resultSection) resultSection.classList.add('hidden'); // 重新占卜时隐藏旧结果
    if(loadingArea) loadingArea.classList.remove('hidden');

    try {
        const result = await window.callApi('/api/tarot/divine', 'POST', {
            question: question,
            user_id: window.USER_ID
        });

        if (result.success) {
            renderTarotResult(result.data);
        } else {
            throw new Error(result.message || "请求失败");
        }
    } catch (err) {
        console.error(err);
        alert("星象扰动，请稍后再试: " + err.message);
        if(inputSection) inputSection.classList.remove('hidden');
    } finally {
        if(loadingArea) loadingArea.classList.add('hidden');
    }
}

function renderTarotResult(data) {
    const resultSection = document.getElementById('result-section');
    const cardDisplay = document.getElementById('card-display');
    const interpretationText = document.getElementById('interpretation-text');

    if (!resultSection || !cardDisplay || !interpretationText) return;

    resultSection.classList.remove('hidden');

    // 🛠️ 定义一个清理文本的工具函数（去星号、去井号）
    const cleanText = (text) => {
        if (!text) return "暂无内容";
        return text
            .replace(/\*/g, '')      // 1. 去掉所有星号 (*)
            .replace(/#+\s*/g, '')   // 2. 去掉井号 (#) 以及它后面的空格
            .trim();                 // 3. 去掉首尾多余空白
    };

    // 1. 渲染卡牌
    cardDisplay.innerHTML = '';
    const cards = data.cards || ['神秘卡牌'];
    cards.forEach(cardName => {
        const cardEl = document.createElement('div');
        cardEl.className = 'tarot-card';
        // 使用清理函数
        cardEl.innerText = cleanText(cardName); 
        cardDisplay.appendChild(cardEl);
    });

    // 2. 渲染解读文本
    interpretationText.innerText = cleanText(data.interpretation);

    // 3. 渲染建议
    const adviceContainer = document.getElementById('advice-container');
    const adviceText = document.getElementById('advice-text');
    
    if (data.advice && adviceContainer && adviceText) {
        adviceContainer.classList.remove('hidden');
        // 使用清理函数
        adviceText.innerText = cleanText(data.advice);
    } else if (adviceContainer) {
        adviceContainer.classList.add('hidden');
    }
    
    // 平滑滚动到结果区域
    resultSection.scrollIntoView({ behavior: 'smooth' });
}