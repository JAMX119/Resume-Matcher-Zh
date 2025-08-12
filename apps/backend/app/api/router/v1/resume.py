# 导入必要的模块
import logging  # 日志模块
import traceback  # 异常跟踪模块

from uuid import uuid4  # 用于生成唯一标识符
from sqlalchemy.ext.asyncio import AsyncSession  # 异步数据库会话
from fastapi.responses import JSONResponse, StreamingResponse  # FastAPI响应类型
from fastapi import (
    APIRouter,  # 路由构建器
    File,  # 文件上传依赖
    UploadFile,  # 上传文件类型
    HTTPException,  # HTTP异常
    Depends,  # 依赖注入
    Request,  # 请求对象
    status,  # HTTP状态码
    Query,  # 查询参数
)

# 导入项目内部模块
from app.core import get_db_session  # 获取数据库会话
from app.services import (
    ResumeService,  # 简历服务
    ScoreImprovementService,  # 简历评分和改进服务
    ResumeNotFoundError,  # 简历未找到异常
    ResumeParsingError,  # 简历解析异常
    ResumeValidationError,  # 简历验证异常
    JobNotFoundError,  # 职位未找到异常
    JobParsingError,  # 职位解析异常
    ResumeKeywordExtractionError,  # 简历关键词提取异常
    JobKeywordExtractionError,  # 职位关键词提取异常
)
from app.schemas.pydantic import ResumeImprovementRequest  # 简历改进请求模型

# 创建简历相关的API路由
resume_router = APIRouter()
# 创建日志器实例
logger = logging.getLogger(__name__)


@resume_router.post(
    "/upload",
    summary="上传PDF或DOCX格式的简历，并以HTML/Markdown格式将其存储到数据库中",
)
async def upload_resume(
    request: Request,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db_session),
):
    """
    接受PDF或DOCX文件，将其转换为HTML/Markdown格式，并存储在数据库中。

    参数:
        request: HTTP请求对象
        file: 上传的简历文件，支持PDF和DOCX格式
        db: 异步数据库会话，通过依赖注入获取

    返回:
        包含处理结果、请求ID和简历ID的JSON响应

    异常:
        HTTPException: 400 - 文件类型不受支持或文件为空
        HTTPException: 422 - 简历验证失败
        HTTPException: 500 - 处理文件时发生内部错误
    """
    # 记录请求、文件和数据库会话信息
    logger.info("request: %s", request)
    logger.info("file: %s", file)
    logger.info("db: %s", db)
    # 获取或生成请求ID
    request_id = getattr(request.state, "request_id", str(uuid4()))

    # 定义允许的文件类型
    allowed_content_types = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ]

    # 检查文件类型
    if file.content_type not in allowed_content_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不支持的文件类型。只允许PDF和DOCX文件。",
        )

    # 读取文件内容并检查是否为空
    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="空文件。请上传有效的文件。",
        )

    # 处理并存储简历
    try:
        resume_service = ResumeService(db) 
        resume_id = await resume_service.convert_and_store_resume(
            file_bytes=file_bytes,
            file_type=file.content_type,
            filename=file.filename,
            content_type="md",  # 转换为Markdown格式
        )
    except ResumeValidationError as e:
        logger.warning(f"简历验证失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except Exception as e:
        logger.error(
            f"处理文件时出错: {str(e)} - 跟踪信息: {traceback.format_exc()}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"处理文件时出错: {str(e)}",
        )

    # 返回成功响应
    return {
        "message": f"文件 {file.filename} 已成功处理为MD格式并存储在数据库中",
        "request_id": request_id,
        "resume_id": resume_id,
    }


@resume_router.post(
    "/improve",
    summary="获取简历评分并提供改进建议",
)
async def score_and_improve(
    request: Request,
    payload: ResumeImprovementRequest,
    db: AsyncSession = Depends(get_db_session),
    stream: bool = Query(
        False, description="Enable streaming response using Server-Sent Events"
    ),
):
    """
    根据提供的工作描述和简历ID获取简历评分并提供改进建议。

    参数:
        request: HTTP请求对象
        payload: 包含简历ID和工作描述的请求模型
        db: 异步数据库会话，通过依赖注入获取
        stream: 是否启用流式响应，使用Server-Sent Events

    返回:
        包含简历评分、改进建议和请求ID的JSON响应或流式响应

    异常:
        HTTPException: 404 - 找不到指定的简历或职位
        HTTPException: 422 - 简历或职位关键词提取失败
        HTTPException: 500 - 处理过程中发生内部错误
    """
    # 获取或生成请求ID
    request_id = getattr(request.state, "request_id", str(uuid4()))
    headers = {"X-Request-ID": request_id}

    # 将请求 payload 转换为字典
    request_payload = payload.model_dump()

    try:
        # 提取并验证简历ID
        resume_id = str(request_payload.get("resume_id", ""))
        if not resume_id:
            raise ResumeNotFoundError(
                message="invalid value passed in `resume_id` field, please try again with valid resume_id."
            )
        # 提取并验证职位ID
        job_id = str(request_payload.get("job_id", ""))
        if not job_id:
            raise JobNotFoundError(
                message="invalid value passed in `job_id` field, please try again with valid job_id."
            )
        # 初始化评分和改进服务
        score_improvement_service = ScoreImprovementService(db=db)

        # 根据是否启用流式响应选择不同的处理方式
        if stream:
            # 返回流式响应
            return StreamingResponse(
                content=score_improvement_service.run_and_stream(
                    resume_id=resume_id,
                    job_id=job_id,
                ),
                media_type="text/event-stream",
                headers=headers,
            )
        else:
            # 非流式处理，获取改进建议
            improvements = await score_improvement_service.run(
                resume_id=resume_id,
                job_id=job_id,
            )
            # 返回JSON响应
            return JSONResponse(
                content={
                    "request_id": request_id,
                    "data": improvements,
                },
                headers=headers,
            )
    # 处理各种异常情况
    except ResumeNotFoundError as e:
        # 处理简历不存在的异常
        logger.error(str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
    except JobNotFoundError as e:
        # 处理职位不存在的异常
        logger.error(str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
    except ResumeParsingError as e:
        # 处理简历解析失败的异常
        logger.error(str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
    except JobParsingError as e:
        # 处理职位解析失败的异常
        logger.error(str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
    except ResumeKeywordExtractionError as e:
        # 处理简历关键词提取失败的异常
        logger.warning(str(e))
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except JobKeywordExtractionError as e:
        # 处理职位关键词提取失败的异常
        logger.warning(str(e))
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e),
        )
    except Exception as e:
        # 处理其他所有异常
        logger.error(f"Error: {str(e)} - traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="sorry, something went wrong!",
        )


@resume_router.get(
    "",
    summary="获取简历数据，包括原始简历和处理后的简历信息",
)
async def get_resume(
    request: Request,
    resume_id: str = Query(..., description="要获取数据的简历ID"),
    db: AsyncSession = Depends(get_db_session),
):
    """
    根据简历ID从resume_model和processed_resume模型中检索简历数据。

    参数:
        request: HTTP请求对象
        resume_id: 要检索的简历ID
        db: 异步数据库会话，通过依赖注入获取

    返回:
        包含请求ID和简历数据的JSON响应

    异常:
        HTTPException: 400 - 未提供简历ID
        HTTPException: 404 - 找不到指定的简历
        HTTPException: 500 - 获取数据时发生内部错误
    """
    # 获取或生成请求ID
    request_id = getattr(request.state, "request_id", str(uuid4()))
    headers = {"X-Request-ID": request_id}

    try:
        # 验证简历ID是否提供
        if not resume_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="必须提供resume_id",
            )

        # 初始化简历服务并获取简历数据
        resume_service = ResumeService(db)
        resume_data = await resume_service.get_resume_with_processed_data(
            resume_id=resume_id
        )
        
        # 检查是否找到简历数据
        if not resume_data:
            raise ResumeNotFoundError(
                message=f"找不到ID为 {resume_id} 的简历"
            )

        # 返回成功响应
        return JSONResponse(
            content={
                "request_id": request_id,
                "data": resume_data,
            },
            headers=headers,
        )
    
    except ResumeNotFoundError as e:
        # 处理简历不存在的异常
        logger.error(str(e))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
            headers=headers,
        )
    except Exception as e:
        # 处理其他异常
        logger.error(
            f"获取简历数据时出错: {str(e)} - 跟踪信息: {traceback.format_exc()}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取简历数据时出错: {str(e)}",
            headers=headers,
        )