from __future__ import annotations

# 导入必要的模块
from functools import lru_cache  # 用于缓存函数结果
from typing import AsyncGenerator, Generator, Optional  # 用于类型注解

# 导入SQLAlchemy相关模块
from sqlalchemy import event, create_engine  # 事件监听和创建同步引擎
from sqlalchemy.engine import Engine  # 引擎类
from sqlalchemy.orm import Session, sessionmaker  # 会话和会话工厂
from sqlalchemy.ext.asyncio import (
    AsyncEngine,  # 异步引擎类
    AsyncSession,  # 异步会话类
    async_sessionmaker,  # 异步会话工厂
    create_async_engine,  # 创建异步引擎
)

# 导入项目内部模块
from .config import settings  # 配置设置
from ..models.base import Base  # 数据库模型基类


# 数据库配置类，在导入时从环境中获取配置
class _DatabaseSettings:
    """在导入时从环境中获取一次配置。"""

    SYNC_DATABASE_URL: str = settings.SYNC_DATABASE_URL  # 同步数据库连接URL
    ASYNC_DATABASE_URL: str = settings.ASYNC_DATABASE_URL  # 异步数据库连接URL
    DB_ECHO: bool = settings.DB_ECHO  # 是否打印数据库查询日志

    # 数据库连接参数，如果是SQLite则设置check_same_thread=False
    DB_CONNECT_ARGS = (
        {"check_same_thread": False} if SYNC_DATABASE_URL.startswith("sqlite") else {}
    )


# 创建数据库配置实例
settings = _DatabaseSettings()


def _configure_sqlite(engine: Engine) -> None:
    """
    为SQLite数据库进行配置：

    * 启用WAL模式（更好的并发写入）。
    * 强制执行外键约束。
    * 对非SQLite引擎安全无操作。
    """
    if engine.dialect.name != "sqlite":
        return

    @event.listens_for(engine, "connect", once=True)
    def _set_sqlite_pragma(dbapi_conn, _):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()


@lru_cache(maxsize=1)
def _make_sync_engine() -> Engine:
    """创建（或返回）全局同步引擎。"""
    engine = create_engine(
        settings.SYNC_DATABASE_URL,
        echo=settings.DB_ECHO,
        pool_pre_ping=True,
        connect_args=settings.DB_CONNECT_ARGS,
        future=True,
    )
    _configure_sqlite(engine)
    return engine


@lru_cache(maxsize=1)
def _make_async_engine() -> AsyncEngine:
    """创建（或返回）全局异步引擎。"""
    engine = create_async_engine(
        settings.ASYNC_DATABASE_URL,
        echo=settings.DB_ECHO,
        pool_pre_ping=True,
        connect_args=settings.DB_CONNECT_ARGS,
        future=True,
    )
    _configure_sqlite(engine.sync_engine)
    return engine


# ──────────────────────────────────────────────────────────────────────────────
# 会话工厂
# ──────────────────────────────────────────────────────────────────────────────

# 创建同步引擎实例
sync_engine: Engine = _make_sync_engine()
# 创建异步引擎实例
async_engine: AsyncEngine = _make_async_engine()

# 创建同步会话工厂
SessionLocal: sessionmaker[Session] = sessionmaker(
    bind=sync_engine,  # 绑定同步引擎
    autoflush=False,  # 禁用自动刷新
    autocommit=False,  # 禁用自动提交
    expire_on_commit=False,  # 提交后不使对象过期
)

# 创建异步会话工厂
AsyncSessionLocal: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=async_engine,  # 绑定异步引擎
    expire_on_commit=False,  # 提交后不使对象过期
)


def get_sync_db_session() -> Generator[Session, None, None]:
    """
    提供一个*事务性*的同步``Session``。

    如果没有引发异常则提交，否则回滚。始终关闭会话。
    适用于CLI脚本或罕见的同步路径。
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    提供一个*事务性*的异步``AsyncSession``。

    如果没有引发异常则提交，否则回滚。使用异步上下文管理器自动关闭会话。
    适用于大多数异步API路径。
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_models(Base: Base) -> None:
    """
    初始化数据库模型，创建所有表结构。

    使用异步引擎连接，运行同步的创建表操作。
    """
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
