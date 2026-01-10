"""
视频生成路由
"""
from fastapi import APIRouter, HTTPException, Query
from src.schemas import VideoGenerateRequest, SuccessResponse
from .service import video_service

router = APIRouter(prefix="/api/videos", tags=["视频生成"])


@router.post("/generate", response_model=SuccessResponse)
async def generate_video(request: VideoGenerateRequest):
    """
    创建视频生成任务（支持3种视频类型）
    
    ## 视频类型说明
    - **three_min_intro**: 三分钟介绍书籍视频（技能1）
      - 必需：book_name, author
    - **book_speaks**: 假如书籍会说话视频（技能3）
      - 必需：book_name, author, ip_name（自媒体名称）
      - 可选：text（文案，不提供则自动获取）
    - **golden_quote**: 书籍金句视频（技能6）
      - 必需：book_name
    
    ## 请求参数
    - **video_type**: 视频类型（必需）
    - **book_name**: 书籍名称（必需）
    - **author**: 作者名称（部分类型必需）
    - **ip_name**: 自媒体IP名称（仅book_speaks需要）
    - **text**: 文案内容（仅book_speaks可选）
    - **user_id**: 用户ID（必需）
    
    ## 示例请求
    ```json
    {
      "video_type": "three_min_intro",
      "book_name": "三体",
      "author": "刘慈欣",
      "user_id": "user123"
    }
    ```
    
    返回任务ID，可用于查询生成进度
    """
    try:
        result = await video_service.create_video_task(
            user_id=request.user_id,
            book_name=request.book_name,
            video_type=request.video_type,
            author=request.author,
            ip_name=request.ip_name,
            text=request.text
        )
        
        return SuccessResponse(
            success=True,
            message="视频生成任务已创建",
            data=result
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建任务失败: {str(e)}")


@router.get("/task/{task_id}", response_model=SuccessResponse)
async def get_task_status(task_id: str):
    """
    查询视频生成任务状态
    
    - **task_id**: 任务ID
    """
    try:
        result = await video_service.get_task_status(task_id)
        
        return SuccessResponse(
            success=True,
            message="查询成功",
            data=result
        )
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@router.get("/user/{user_id}", response_model=SuccessResponse)
async def get_user_tasks(
    user_id: str,
    limit: int = Query(10, ge=1, le=50)
):
    """
    获取用户的视频任务列表
    
    - **user_id**: 用户ID
    - **limit**: 返回数量（1-50）
    """
    try:
        result = await video_service.get_user_tasks(user_id, limit)
        
        return SuccessResponse(
            success=True,
            message="查询成功",
            data={"tasks": result}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")

