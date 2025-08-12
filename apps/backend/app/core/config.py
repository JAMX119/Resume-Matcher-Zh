import os
# 导入必要的模块
import sys
import logging
from pydantic_settings import BaseSettings, SettingsConfigDict  # 用于配置管理
from typing import List, Optional, Literal  # 用于类型注解
import os  # 补充导入os模块，因为代码中使用了os.path


# 应用程序配置类，使用Pydantic管理设置
class Settings(BaseSettings):
    PROJECT_NAME: str = "Resume Matcher"  # 项目名称
    FRONTEND_PATH: str = os.path.join(os.path.dirname(__file__), "frontend", "assets")  # 前端资源路径
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]  # 允许的CORS origins
    SYNC_DATABASE_URL: Optional[str]  # 同步数据库连接URL
    ASYNC_DATABASE_URL: Optional[str]  # 异步数据库连接URL
    SESSION_SECRET_KEY: Optional[str]  # 会话密钥
    DB_ECHO: bool = False  # 是否打印数据库查询日志
    PYTHONDONTWRITEBYTECODE: int = 1  # 禁止生成.pyc文件
    openai_api_key: Optional[str]  # OpenAI API密钥
    openai_base_url: Optional[str]  # OpenAI API基础URL
    model_name: Optional[str]  # 模型名称
    embedding_model: Optional[str]  # 嵌入模型名称
    language: Optional[str] = "en"  # 语言设置，默认为英语

    # 配置模型设置，指定环境文件路径和编码
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(__file__), os.pardir, os.pardir, ".env"),
        env_file_encoding="utf-8",
    )


# 创建设置实例
settings = Settings()


# 环境与日志级别映射
_LEVEL_BY_ENV: dict[Literal["production", "staging", "local"], int] = {
    "production": logging.INFO,
    "staging": logging.DEBUG,
    "local": logging.DEBUG,
}


def setup_logging() -> None:
    """
    精确配置根日志记录器一次，

    * 仅控制台输出（StreamHandler -> stderr）
    * ISO - 8601 时间戳
    * 基于环境的日志级别：production -> INFO，其他 -> DEBUG
    * 防止两次调用时创建重复的处理器
    """
    # 获取根日志记录器
    root = logging.getLogger()
    # 如果已经有处理器，则不再配置（防止重复配置）
    if root.handlers:
        return

    # 确定当前环境（默认为production）
    env = settings.ENV.lower() if hasattr(settings, "ENV") else "production"
    # 根据环境获取对应的日志级别
    level = _LEVEL_BY_ENV.get(env, logging.INFO)

    # 创建日志格式化器
    formatter = logging.Formatter(
        fmt="[%(asctime)s - %(name)s - %(levelname)s] %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )

    # 创建控制台处理器（输出到stderr）
    handler = logging.StreamHandler(sys.stderr)
    # 设置格式化器
    handler.setFormatter(formatter)

    # 设置根日志记录器的级别
    root.setLevel(level)
    # 添加处理器到根日志记录器
    root.addHandler(handler)

    # 降低一些噪声大的日志记录器的级别
    for noisy in ("sqlalchemy.engine", "uvicorn.access"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
