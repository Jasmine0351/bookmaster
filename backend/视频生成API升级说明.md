# 视频生成API升级说明

## 📌 升级内容

根据您提供的Coze技能说明，视频生成功能已从单一类型升级为**3种视频类型**，每种类型对应不同的工作流和参数要求。

---

## 🎬 支持的视频类型

### 1. 技能1：三分钟介绍书籍视频 (`three_min_intro`)
**工作流ID**: `7573560214344777747`

**必需参数**:
- `book_name`: 书籍名称
- `author`: 作者名称

**示例请求**:
```json
{
  "video_type": "three_min_intro",
  "book_name": "三体",
  "author": "刘慈欣",
  "user_id": "user123"
}
```

**Bot处理逻辑**:
- 如果用户没有输入书籍信息，会调用 `searchBooks` 插件获取 `book_title`
- 最终调用工作流 `V3fenzhongshudan_video_1`，传入 `author` 和 `book` 参数

---

### 2. 技能3：假如书籍会说话视频 (`book_speaks`)
**工作流ID**: `7574340307308953638`

**必需参数**:
- `book_name`: 书籍名称
- `author`: 作者名称
- `ip_name`: 自媒体IP名称（如抖音名称）

**可选参数**:
- `text`: 文案内容（不提供则自动从 `searchBooks` 获取 `book_content`）

**示例请求**:
```json
{
  "video_type": "book_speaks",
  "book_name": "活着",
  "author": "余华",
  "ip_name": "小明读书",
  "text": "这本书讲述了一个人的一生...",
  "user_id": "user123"
}
```

**Bot处理逻辑**:
- 用户需明确说明自媒体名称（如"我的抖音名称是XXX"）
- 如果没有提供文案，会调用 `searchBooks` 获取 `book_content` 和 `book_title`
- 调用工作流 `V_ifbook_canspeak_1`，传入：
  - `author_name`: 作者名
  - `ip_name`: 自媒体名称
  - `book_name`: 书名
  - `text`: 文案

---

### 3. 技能6：书籍金句视频 (`golden_quote`)
**工作流ID**: `7574383245074612260`

**必需参数**:
- `book_name`: 书籍名称

**可选参数**:
- `author`: 作者名称（推荐提供）

**示例请求**:
```json
{
  "video_type": "golden_quote",
  "book_name": "百年孤独",
  "user_id": "user123"
}
```

**Bot处理逻辑**:
- 用户需明确说明"制作书籍金句"
- 调用工作流 `V_book_video_v2__2`，传入 `book` 变量（书名）

---

## 🔧 代码修改清单

### 1. `src/schemas/__init__.py`
新增 `VideoType` 枚举和更新 `VideoGenerateRequest`:

```python
class VideoType(str, Enum):
    THREE_MIN_INTRO = "three_min_intro"
    BOOK_SPEAKS = "book_speaks"
    GOLDEN_QUOTE = "golden_quote"

class VideoGenerateRequest(BaseModel):
    video_type: VideoType
    book_name: str
    author: Optional[str] = None
    ip_name: Optional[str] = None  # 技能3需要
    text: Optional[str] = None      # 技能3可选
    user_id: str
```

### 2. `src/config/settings.py`
新增3个工作流ID配置:

```python
coze_workflow_video_3min: str = Field(default="7573560214344777747")
coze_workflow_video_speak: str = Field(default="7574340307308953638")
coze_workflow_video_quote: str = Field(default="7574383245074612260")
```

### 3. `src/modules/video/service.py`
更新 `create_video_task` 方法，支持3种类型和参数校验:

```python
async def create_video_task(
    self,
    user_id: str,
    book_name: str,
    video_type: VideoType,
    author: Optional[str] = None,
    ip_name: Optional[str] = None,
    text: Optional[str] = None
) -> Dict[str, Any]:
    # 参数校验
    if video_type == VideoType.BOOK_SPEAKS:
        if not ip_name:
            raise ValueError("生成'假如书籍会说话'视频需要提供ip_name")
    # ...
```

### 4. `src/modules/video/tasks.py`
更新 Celery 任务，根据 `video_type` 选择工作流:

```python
@celery_app.task(bind=True, max_retries=3)
def generate_video_task(
    self,
    task_id: str,
    book_name: str,
    video_type: str,
    author: str = None,
    user_id: str = "system",
    ip_name: str = None,
    text: str = None
):
    if video_type == "three_min_intro":
        workflow_id = settings.coze_workflow_video_3min
        query = f"请为《{book_name}》（作者：{author}）生成一个三分钟的介绍视频"
    elif video_type == "book_speaks":
        workflow_id = settings.coze_workflow_video_speak
        query = f"我的抖音名称是{ip_name}，我要为《{book_name}》..."
    elif video_type == "golden_quote":
        workflow_id = settings.coze_workflow_video_quote
        query = f"请为《{book_name}》制作书籍金句视频"
    # ...
```

### 5. `src/modules/video/controller.py`
更新API文档和参数传递:

```python
@router.post("/generate", response_model=SuccessResponse)
async def generate_video(request: VideoGenerateRequest):
    """
    创建视频生成任务（支持3种视频类型）
    
    ## 视频类型说明
    - **three_min_intro**: 三分钟介绍书籍视频
    - **book_speaks**: 假如书籍会说话视频
    - **golden_quote**: 书籍金句视频
    """
    result = await video_service.create_video_task(
        user_id=request.user_id,
        book_name=request.book_name,
        video_type=request.video_type,
        author=request.author,
        ip_name=request.ip_name,
        text=request.text
    )
```

---

## ⚙️ 环境配置

请在 `.env` 文件末尾添加以下配置（已生成在 `.env.video_workflows` 文件中）:

```bash
# 视频生成专用工作流（3种类型）
COZE_WORKFLOW_VIDEO_3MIN=7573560214344777747     # 技能1
COZE_WORKFLOW_VIDEO_SPEAK=7574340307308953638    # 技能3
COZE_WORKFLOW_VIDEO_QUOTE=7574383245074612260    # 技能6
```

---

## 🧪 测试示例

### 测试技能1（三分钟介绍）
```bash
curl -X POST 'http://localhost:8000/api/videos/generate' \
  -H 'Content-Type: application/json' \
  -d '{
    "video_type": "three_min_intro",
    "book_name": "三体",
    "author": "刘慈欣",
    "user_id": "test_user"
  }'
```

### 测试技能3（书籍会说话）
```bash
curl -X POST 'http://localhost:8000/api/videos/generate' \
  -H 'Content-Type: application/json' \
  -d '{
    "video_type": "book_speaks",
    "book_name": "活着",
    "author": "余华",
    "ip_name": "小明读书",
    "text": "这本书讲述了一个普通人的一生",
    "user_id": "test_user"
  }'
```

### 测试技能6（书籍金句）
```bash
curl -X POST 'http://localhost:8000/api/videos/generate' \
  -H 'Content-Type: application/json' \
  -d '{
    "video_type": "golden_quote",
    "book_name": "百年孤独",
    "user_id": "test_user"
  }'
```

---

## 📊 API响应示例

**成功响应**:
```json
{
  "success": true,
  "message": "视频生成任务已创建（类型：three_min_intro），请稍后查询结果",
  "data": {
    "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "status": "PENDING",
    "message": "视频生成任务已创建（类型：three_min_intro），请稍后查询结果"
  }
}
```

**查询任务状态**:
```bash
curl http://localhost:8000/api/videos/task/{task_id}
```

---

## ⚠️ 注意事项

1. **技能3必需参数**: `ip_name` 是必需的，否则会返回错误
2. **文案自动获取**: 如果技能3不提供 `text`，系统会尝试调用 `searchBooks` 获取
3. **工作流ID**: 确保 `.env` 中配置的工作流ID与Coze平台一致
4. **异步处理**: 视频生成是异步任务，需通过 `task_id` 查询结果

---

## 🎯 下一步

1. ✅ 将 `.env.video_workflows` 中的配置追加到 `.env` 文件
2. ✅ 重启服务：`bash 快速杀死服务.sh && bash start.sh`
3. ✅ 访问 http://localhost:8000/docs 测试新接口
4. ✅ 使用上述 curl 命令测试3种视频类型

---

**升级完成时间**: 2025-12-21  
**升级人员**: AI Assistant  
**版本**: v2.0

