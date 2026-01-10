// api/book/book.js
// 这个文件的唯一作用：让主页的"书籍卡片"点击后跳转到新页面

// 等待页面和 app.js 加载完成
window.addEventListener('load', function() {
    
    // 1. 获取所有的模块卡片（假设 app.js 生成的卡片 class 可能是 .card 或 .module-card）
    // 我们尝试在 id="modules" 的容器里找
    const container = document.getElementById('modules');
    if (!container) return;

    // 使用“事件委托”来捕捉点击，这样不管 app.js 什么时候生成卡片都能生效
    container.addEventListener('click', function(e) {
        
        // 找到被点击的那个卡片元素
        // 假设卡片是 div 或 a 标签
        const card = e.target.closest('div') || e.target.closest('a');
        
        if (!card) return;

        // 2. 判断点击的是不是“书籍”卡片
        // 我们通过检查卡片里的文字或者图标来判断
        const isBookCard = card.innerText.includes('Book') || 
                           card.innerText.includes('书籍') ||
                           card.innerHTML.includes('fa-book');

        if (isBookCard) {
            // 3. 拦截默认行为，强制跳转
            e.preventDefault(); 
            console.log("跳转到书籍独立页面...");
            window.location.href = 'book.html';
        }
    });
});