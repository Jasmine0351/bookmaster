"""
AVG 游戏路由
"""
from fastapi import APIRouter, HTTPException
from src.schemas import GameStartRequest, GameActionRequest, SuccessResponse
from .engine import game_engine

router = APIRouter(prefix="/api/game", tags=["AVG游戏"])


@router.post("/start", response_model=SuccessResponse)
async def start_game(request: GameStartRequest):
    """
    开始新游戏
    
    - **book_name**: 书籍名称
    - **user_id**: 用户ID
    """
    try:
        result = await game_engine.start_game(
            user_id=request.user_id,
            book_name=request.book_name
        )
        
        return SuccessResponse(
            success=True,
            message="游戏开始",
            data=result
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"开始游戏失败: {str(e)}")


@router.post("/action", response_model=SuccessResponse)
async def game_action(request: GameActionRequest):
    """
    执行游戏操作
    
    - **user_id**: 用户ID
    - **choice**: 玩家的选择
    """
    try:
        result = await game_engine.next_round(
            user_id=request.user_id,
            choice=request.choice
        )
        
        return SuccessResponse(
            success=True,
            message="操作成功",
            data=result
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"游戏操作失败: {str(e)}")


@router.get("/state/{user_id}", response_model=SuccessResponse)
async def get_game_state(user_id: str):
    """
    获取当前游戏状态
    
    - **user_id**: 用户ID
    """
    try:
        state = await game_engine.get_game_state(user_id)
        
        if not state:
            raise HTTPException(status_code=404, detail="没有进行中的游戏")
        
        return SuccessResponse(
            success=True,
            message="获取成功",
            data=state
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取状态失败: {str(e)}")


@router.post("/save/{user_id}", response_model=SuccessResponse)
async def save_game(user_id: str):
    """
    保存游戏进度
    
    - **user_id**: 用户ID
    """
    try:
        success = await game_engine.save_game(user_id)
        
        if not success:
            raise HTTPException(status_code=400, detail="没有可保存的游戏")
        
        return SuccessResponse(
            success=True,
            message="游戏已保存",
            data=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存失败: {str(e)}")

