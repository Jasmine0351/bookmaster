let pollingInterval = null;

/**
 * 根据类型显示/隐藏输入框
 */
function toggleInputs() {
    const type = document.getElementById('video-type').value;
    const speaksExtra = document.getElementById('speaks-extra');
    
    if (type === 'book_speaks') {
        speaksExtra.classList.remove('hidden');
    } else {
        speaksExtra.classList.add('hidden');
    }
}

/**
 * 提交任务
 */
async function submitVideoTask() {
    const type = document.getElementById('video-type').value;
    const payload = {
        video_type: type,
        book_name: document.getElementById('book-name').value,
        author: document.getElementById('author').value,
        user_id: window.USER_ID,
        ip_name: document.getElementById('ip-name').value,
        text: document.getElementById('custom-text').value
    };

    if (!payload.book_name) return alert("请填写书籍名称");

    try {
        const result = await window.callApi('/api/videos/generate', 'POST', payload);
        if (result.success) {
            startPolling(result.data.task_id);
            window.showNotification("成功", "任务已创建，开始生成视频...");
        }
    } catch (err) {
        alert("创建失败: " + err.message);
    }
}

/**
 * 状态轮询
 */
function startPolling(taskId) {
    document.getElementById('status-card').classList.remove('hidden');
    document.getElementById('video-result').classList.add('hidden');
    updateProgressBar(10);
    
    if (pollingInterval) clearInterval(pollingInterval);

    pollingInterval = setInterval(async () => {
        try {
            const result = await window.callApi(`/api/videos/task/${taskId}`, 'GET');
            const task = result.data;

            if (task.status === 'PROCESSING') {
                document.getElementById('status-text').innerText = "AI 正在创作视频，请稍候...";
                updateProgressBar(50);
            } else if (task.status === 'COMPLETED') {
                clearInterval(pollingInterval);
                document.getElementById('status-text').innerText = "视频生成成功！";
                updateProgressBar(100);
                showResult(task.result_url);
                loadUserTasks(); // 刷新列表
            } else if (task.status === 'FAILED') {
                clearInterval(pollingInterval);
                document.getElementById('status-text').innerText = "生成失败: " + (task.error_msg || "未知原因");
                updateProgressBar(0);
            }
        } catch (err) {
            console.error("查询任务失败", err);
        }
    }, 5000); // 每 5 秒轮询一次
}

function updateProgressBar(percent) {
    document.getElementById('progress-bar').style.width = percent + '%';
}

function showResult(url) {
    const player = document.getElementById('video-player');
    const container = document.getElementById('video-result');
    
    // 如果返回的是 text: 格式（后端 tasks.py 中的降级逻辑）
    if (url.startsWith('text:')) {
        document.getElementById('status-text').innerText = "生成结果 (文本): " + url.replace('text:', '');
    } else {
        player.src = url;
        container.classList.remove('hidden');
        document.getElementById('download-btn').href = url;
    }
}

/**
 * 加载历史记录
 */
async function loadUserTasks() {
    try {
        const result = await window.callApi(`/api/videos/user/${window.USER_ID}`, 'GET');
        const list = document.getElementById('user-tasks');
        list.innerHTML = '';
        
        result.data.tasks.forEach(task => {
            const item = document.createElement('div');
            item.className = 'task-item';
            item.innerHTML = `
                <strong>${task.book_name}</strong><br>
                <small>${task.status} - ${new Date(task.created_at).toLocaleDateString()}</small>
            `;
            item.onclick = () => {
                if (task.status === 'COMPLETED') showResult(task.result_url);
                else startPolling(task.task_id);
            };
            list.appendChild(item);
        });
    } catch (err) {
        console.error("加载列表失败", err);
    }
}

// 初始化加载历史
document.addEventListener('DOMContentLoaded', loadUserTasks);