"""
应用配置模块
统一管理所有环境变量和配置项
"""
from pydantic_settings import BaseSettings
from typing import Optional
from pydantic import Field


class Settings(BaseSettings):
    """应用配置类"""
    
    # 服务配置
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = True
    
    # 数据库配置
    database_url: str
    
    # Redis 配置
    redis_url: str = "redis://localhost:6379/0"
    
    # Coze API 配置
    coze_api_token: str
    coze_api_base_url: str = "https://api.coze.com/v1"
    
    # Coze 工作流/Bot ID 配置
    coze_workflow_book_search: str
    coze_workflow_video_gen: str
    coze_workflow_avg_game: str
    coze_workflow_tarot: str
    coze_bot_roleplay: str
    
    # 视频生成专用工作流（3种类型）
    coze_workflow_video_3min: str = Field(default="7573560214344777747")
    coze_workflow_video_speak: str = Field(default="7574340307308953638")
    coze_workflow_video_quote: str = Field(default="7574383245074612260")
    
    # Celery 配置
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    
    # JWT 配置
    secret_key: str = "your-secret-key-change-in-production"
    
    # 其他配置
    cors_origins: list = ["*"]
    max_workers: int = 4
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# 创建全局配置实例
settings = Settings()
