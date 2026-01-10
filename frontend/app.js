// ==========================================
// 1. 全局配置与常量
// ==========================================
const API_BASE_URL = 'http://localhost:8000'; // 你的FastAPI后端地址

// 初始化全局 USER_ID (优先读取本地存储)
window.USER_ID = localStorage.getItem('game_user_id') || 'user_' + Date.now();
localStorage.setItem('game_user_id', window.USER_ID);
console.log("App.js 加载成功，当前 USER_ID:", window.USER_ID);

// 模块配置数据
const MODULES = [
    {
        id: 'book',
        title: '书籍搜索',
        icon: 'fas fa-book-open',
        description: '搜索书籍、查看详情和人物关系图谱',
        color: '#F59E0B',
        endpoints: { search: '/api/books/search', detail: '/api/books/detail/{book_name}', graph: '/api/books/relationship-graph' }
    },
    {
        id: 'video',
        title: '视频生成',
        icon: 'fas fa-video',
        description: '基于文本描述生成创意视频内容',
        color: '#8B5CF6',
        endpoint: '/api/videos/generate'
    },
    {
        id: 'game',
        title: 'AVG游戏',
        icon: 'fas fa-gamepad',
        description: '文字冒险游戏，体验沉浸式剧情',
        color: '#10B981',
        endpoints: { start: '/api/game/start', action: '/api/game/action', state: '/api/game/state/{user_id}', save: '/api/game/save/{user_id}' }
    },
    {
        id: 'chat',
        title: '角色扮演聊天',
        icon: 'fas fa-comments',
        description: '与AI角色进行沉浸式对话，支持流式响应',
        color: '#3B82F6',
        endpoints: { message: '/api/chat/message', stream: '/api/chat/stream' }
    },
    {
        id: 'tarot',
        title: '塔罗占卜',
        icon: 'fas fa-wand-magic-sparkles',
        description: '在线塔罗牌占卜，获取每日运势',
        color: '#EC4899',
        endpoint: '/api/tarot/divine'
    },
    {
        id: 'roleplay',
        title: '跨时空对话',
        icon: 'fas fa-user-clock',
        description: '与历史人物进行跨时空对话',
        color: '#6366F1',
        endpoint: '/api/roleplay/chat-with-character'
    }
];

// 游戏模块实例
let gameModule = null;

// ==========================================
// 2. 初始化逻辑
// ==========================================
document.addEventListener('DOMContentLoaded', function() {
    // 渲染模块卡片 (仅在主页执行)
    renderModules();
    
    // 检查后端服务状态
    if (document.getElementById('api-status')) {
        checkBackendStatus();
        setInterval(checkBackendStatus, 30000);
    }

    // 如果是游戏页面，初始化游戏模块
    if (window.location.pathname.includes('/api/game/') && typeof initializeGameModule === 'function') {
        initializeGameModule();
    }
});

// ==========================================
// 3. 核心功能函数
// ==========================================

// 渲染功能模块卡片
function renderModules() {
    const grid = document.getElementById('modules');
    if (!grid) return; // 如果页面上没有 modules 容器，直接跳过
    
    grid.innerHTML = ''; // 清空现有内容

    MODULES.forEach(module => {
        const card = document.createElement('div');
        card.className = 'module-card';
        card.innerHTML = `
            <div class="module-icon" style="color: ${module.color}">
                <i class="${module.icon}"></i>
            </div>
            <h3 class="module-title">${module.title}</h3>
            <p class="module-desc">${module.description}</p>
        `;
        
        // 点击跳转到对应功能页面
        card.addEventListener('click', () => {
            // 确保路径正确，这里假设你的目录结构是 api/模块名/模块名.html
            window.location.href = `api/${module.id}/${module.id}.html`;
        });
        
        grid.appendChild(card);
    });
}

// 检查后端服务状态
async function checkBackendStatus() {
    const apiStatus = document.getElementById('api-status');
    const redisStatus = document.getElementById('redis-status');
    
    if (!apiStatus) return;

    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            apiStatus.className = 'status-online';
            apiStatus.innerHTML = '<i class="fas fa-circle"></i> 后端API: 在线';
            
            if (redisStatus) {
                if (data.redis === 'connected') {
                    redisStatus.className = 'status-online';
                    redisStatus.innerHTML = '<i class="fas fa-circle"></i> Redis: 在线';
                } else {
                    redisStatus.className = 'status-offline';
                    redisStatus.innerHTML = '<i class="fas fa-circle"></i> Redis: 离线';
                }
            }
        } else {
            apiStatus.className = 'status-offline';
            apiStatus.innerHTML = '<i class="fas fa-circle"></i> 后端API: 离线';
        }
    } catch (error) {
        console.error('检查后端状态失败:', error);
        apiStatus.className = 'status-offline';
        apiStatus.innerHTML = '<i class="fas fa-circle"></i> 后端API: 离线';
    }
}

// 初始化游戏模块 (仅在游戏页且 GameModule 加载时有效)
function initializeGameModule() {
    if (typeof GameModule === 'undefined') return;

    const gameConfig = MODULES.find(m => m.id === 'game');
    if (!gameConfig) return;
    
    gameModule = new GameModule({
        baseURL: API_BASE_URL,
        endpoints: gameConfig.endpoints,
        methods: gameConfig.methods || {},
        userId: window.USER_ID
    });
    return gameModule;
}

// 通用API调用函数
async function callApi(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
        };
        
        if (data && ['POST', 'PUT', 'PATCH'].includes(method)) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
        
        if (!response.ok) {
            let errorDetail = `HTTP错误! 状态码: ${response.status}`;
            try {
                const errorData = await response.json();
                errorDetail = errorData.detail || errorData.message || errorDetail;
            } catch (e) {}
            throw new Error(errorDetail);
        }
        
        const result = await response.json();
        return {
            success: result.success === true || result.code === 200,
            message: result.message || '',
            data: result.data || result
        };
        
    } catch (error) {
        console.error('API调用失败:', error);
        return {
            success: false,
            message: error.message,
            data: null
        };
    }
}

// 解析API响应数据
function parseApiData(data) {
    if (typeof data === 'string') {
        try {
            const cleanData = data.replace(/^\uFEFF/, '');
            if (cleanData.trim().startsWith('{') || cleanData.trim().startsWith('[')) {
                return JSON.parse(cleanData);
            }
        } catch (e) {
            console.debug('JSON解析失败，保持原样');
        }
    }
    return data;
}

// 显示通知
function showNotification(title, message, type = 'info') {
    let toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.style.cssText = `position: fixed; bottom: 30px; right: 30px; z-index: 1000;`;
        document.body.appendChild(toastContainer);
    }
    
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    // 简单的内联样式兜底
    toast.style.cssText = `background: white; padding: 15px; margin-top: 10px; border-radius: 5px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); display: flex; align-items: center; min-width: 250px; animation: slideIn 0.3s ease;`;
    
    const icon = type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle';
    const color = type === 'success' ? '#10B981' : type === 'error' ? '#EF4444' : '#3B82F6';

    toast.innerHTML = `
        <i class="fas fa-${icon}" style="color: ${color}; margin-right: 12px; font-size: 1.2em;"></i>
        <div style="flex:1">
            <h4 style="margin:0; font-size:14px; color:#333;">${title}</h4>
            <p style="margin:4px 0 0; font-size:12px; color:#666;">${message}</p>
        </div>
        <button class="toast-close" style="background:none; border:none; color:#999; cursor:pointer; font-size:1.2em;">&times;</button>
    `;
    
    toastContainer.appendChild(toast);
    
    // 关闭逻辑
    const removeToast = () => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        setTimeout(() => toast.remove(), 300);
    };

    setTimeout(removeToast, 5000);
    toast.querySelector('.toast-close').addEventListener('click', removeToast);
}

// 导出全局函数
window.MODULES = MODULES;
window.API_BASE_URL = API_BASE_URL;
window.callApi = callApi;
window.parseApiData = parseApiData;
window.showNotification = showNotification;
window.gameModule = gameModule;
window.initializeGameModule = initializeGameModule;
window.apiRequest = window.callApi; // 兼容旧代码