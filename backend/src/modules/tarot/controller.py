"""
塔罗占卜路由
"""
from fastapi import APIRouter, HTTPException
from src.schemas import TarotRequest, SuccessResponse
from .service import tarot_service

router = APIRouter(prefix="/api/tarot", tags=["塔罗占卜"])


@router.post("/divine", response_model=SuccessResponse)
async def divine(request: TarotRequest):
    """
    塔罗占卜
    
    - **question**: 占卜问题
    - **user_id**: 用户ID（可选）
    """
    try:
        result = await tarot_service.divine(
            question=request.question,
            user_id=request.user_id
        )
        
        return SuccessResponse(
            success=True,
            message="占卜成功",
            data=result
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"占卜失败: {str(e)}")

