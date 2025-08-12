import os
# 导入标准库
import uuid  # 用于生成唯一标识符
import json  # 用于JSON数据处理
import tempfile  # 用于创建临时文件
import logging  # 用于日志记录

# 导入第三方库
from markitdown import MarkItDown  # 用于将文档转换为Markdown
from sqlalchemy.ext.asyncio import AsyncSession  # SQLAlchemy异步会话
from sqlalchemy.future import select  # SQLAlchemy查询构建器
from pydantic import ValidationError  # Pydantic数据验证错误
from typing import Dict, Optional  # 类型注解

# 导入项目内部模块
from app.models import Resume, ProcessedResume  # 简历相关数据库模型
from app.agent import AgentManager  # 智能代理管理器
from app.prompt import prompt_factory  # 提示模板工厂
from app.schemas.json import json_schema_factory  # JSON模式工厂
from app.schemas.pydantic import StructuredResumeModel  # 结构化简历模型
from .exceptions import ResumeNotFoundError, ResumeValidationError  # 自定义异常

# 创建日志器实例
logger = logging.getLogger(__name__)


class ResumeService:
    """
    简历服务类，处理简历的转换、存储、结构化提取和查询等功能。
    """
    def __init__(self, db: AsyncSession):
        """
        初始化ResumeService实例。

        参数:
            db: 异步数据库会话对象
        """
        self.db = db  # 数据库会话
        self.md = MarkItDown(enable_plugins=False)  # 文档转换工具
        # MODEL_NAME = os.getenv("MODEL_NAME") or "gemma3:4b"
        self.json_agent_manager = AgentManager()  # JSON解析代理管理器

    async def convert_and_store_resume(
        self, file_bytes: bytes, file_type: str, filename: str, content_type: str = "md"
    ):
        """
        将简历文件（PDF/DOCX）使用MarkItDown转换为文本并存储到数据库中。

        参数:
            file_bytes: 上传文件的原始字节数据
            file_type: 文件的MIME类型（"application/pdf" 或 "application/vnd.openxmlformats-officedocument.wordprocessingml.document"）
            filename: 原始文件名
            content_type: 输出格式（"md" 表示Markdown或 "html" 表示HTML）

        返回:
            str: 生成的简历ID
        """
        # 创建临时文件存储上传的文件内容
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=self._get_file_extension(file_type)
        ) as temp_file:
            temp_file.write(file_bytes)
            temp_path = temp_file.name

        try:
            # 转换文件内容为文本
            result = self.md.convert(temp_path)
            text_content = result.text_content
            # 存储简历文本到数据库
            resume_id = await self._store_resume_in_db(text_content, content_type)

            # 提取并存储结构化简历数据
            await self._extract_and_store_structured_resume(
                resume_id=resume_id, resume_text=text_content
            )

            return resume_id
        finally:
            # 确保临时文件被删除
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def _get_file_extension(self, file_type: str) -> str:
        """
        根据MIME类型返回相应的文件扩展名。

        参数:
            file_type: 文件的MIME类型

        返回:
            str: 对应的文件扩展名
        """
        if file_type == "application/pdf":
            return ".pdf"
        elif (
            file_type
            == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ):
            return ".docx"
        return ""

    async def _store_resume_in_db(self, text_content: str, content_type: str):
        """
        将解析后的简历内容存储到数据库中。

        参数:
            text_content: 解析后的简历文本内容
            content_type: 内容类型（"md" 或 "html"）

        返回:
            str: 生成的简历ID
        """
        resume_id = str(uuid.uuid4())
        resume = Resume(
            resume_id=resume_id, content=text_content, content_type=content_type
        )

        self.db.add(resume)
        await self.db.flush()
        await self.db.commit()

        return resume_id

    async def _extract_and_store_structured_resume(
        self, resume_id, resume_text: str
    ) -> None:
        """
        从简历文本中提取结构化数据并存储到数据库中。

        参数:
            resume_id: 简历ID
            resume_text: 简历文本内容

        异常:
            ResumeValidationError: 当结构化数据提取失败或存储过程中出错时
        """
        try:
            # 提取结构化JSON数据
            structured_resume = await self._extract_structured_json(resume_text)
            if not structured_resume:
                logger.error("结构化简历提取返回None。")
                raise ResumeValidationError(
                    resume_id=resume_id,
                    message="无法从简历中提取结构化数据。请确保您的简历包含所有必需的部分。",
                )

            # 创建处理后的简历对象
            processed_resume = ProcessedResume(
                resume_id=resume_id,
                personal_data=json.dumps(structured_resume.get("personal_data", {}))
                if structured_resume.get("personal_data")
                else None,
                experiences=json.dumps(
                    {"experiences": structured_resume.get("experiences", [])}
                )
                if structured_resume.get("experiences")
                else None,
                projects=json.dumps({"projects": structured_resume.get("projects", [])})
                if structured_resume.get("projects")
                else None,
                skills=json.dumps({"skills": structured_resume.get("skills", [])})
                if structured_resume.get("skills")
                else None,
                research_work=json.dumps(
                    {"research_work": structured_resume.get("research_work", [])}
                )
                if structured_resume.get("research_work")
                else None,
                achievements=json.dumps(
                    {"achievements": structured_resume.get("achievements", [])}
                )
                if structured_resume.get("achievements")
                else None,
                education=json.dumps(
                    {"education": structured_resume.get("education", [])}
                )
                if structured_resume.get("education")
                else None,
                extracted_keywords=json.dumps(
                    {
                        "extracted_keywords": structured_resume.get(
                            "extracted_keywords", []
                        )
                    }
                    if structured_resume.get("extracted_keywords")
                    else None
                ),
            )

            # 存储到数据库
            self.db.add(processed_resume)
            await self.db.commit()
        except ResumeValidationError:
            # 重新引发验证错误以传播到上传端点
            raise
        except Exception as e:
            logger.error(f"存储结构化简历时出错: {str(e)}")
            raise ResumeValidationError(
                resume_id=resume_id,
                message=f"无法存储结构化简历数据: {str(e)}",
            )

    async def _extract_structured_json(
        self, resume_text: str
    ) -> StructuredResumeModel | None:
        """
        使用AgentManager+JSONWrapper让LLM按照我们需要的确切JSON模式返回数据。

        参数:
            resume_text: 简历文本内容

        返回:
            StructuredResumeModel | None: 结构化的简历数据模型或None

        异常:
            ResumeValidationError: 当简历结构验证失败时
        """
        # 获取结构化简历的提示模板
        prompt_template = prompt_factory.get("structured_resume")
        # 格式化提示，包含JSON模式和简历文本
        prompt = prompt_template.format(
            json.dumps(json_schema_factory.get("structured_resume"), indent=2),
            resume_text,
        )
        logger.info(f"结构化简历提示: {prompt}")
        # 运行代理获取原始输出
        raw_output = await self.json_agent_manager.run(prompt=prompt)

        try:
            # 验证并解析输出为结构化简历模型
            structured_resume: StructuredResumeModel = (
                StructuredResumeModel.model_validate(raw_output)
            )
        except ValidationError as e:
            logger.info(f"验证错误: {e}")
            error_details = []
            for error in e.errors():
                field = " -> ".join(str(loc) for loc in error["loc"])
                error_details.append(f"{field}: {error['msg']}")

            user_friendly_message = "简历验证失败。 " + "; ".join(
                error_details
            )
            raise ResumeValidationError(
                validation_error=user_friendly_message,
                message=f"简历结构验证失败: {user_friendly_message}",
            )
        # 返回模型的字典表示
        return structured_resume.model_dump()

    async def get_resume_with_processed_data(self, resume_id: str) -> Optional[Dict]:
        """
        从数据库中获取简历和处理后的简历数据，并将它们组合起来。

        参数:
            resume_id: 要检索的简历ID

        返回:
            Optional[Dict]: 组合了原始简历和处理后简历数据的字典

        异常:
            ResumeNotFoundError: 如果找不到简历
        """
        # 查询原始简历数据
        resume_query = select(Resume).where(Resume.resume_id == resume_id)
        resume_result = await self.db.execute(resume_query)
        resume = resume_result.scalars().first()

        # 检查简历是否存在
        if not resume:
            raise ResumeNotFoundError(resume_id=resume_id)

        # 查询处理后的简历数据
        processed_query = select(ProcessedResume).where(
            ProcessedResume.resume_id == resume_id
        )
        processed_result = await self.db.execute(processed_query)
        processed_resume = processed_result.scalars().first()

        # 构建组合数据
        combined_data = {
            "resume_id": resume.resume_id,
            "raw_resume": {
                "id": resume.id,
                "content": resume.content,
                "content_type": resume.content_type,
                "created_at": resume.created_at.isoformat()
                if resume.created_at
                else None,
            },
            "processed_resume": None,
        }

        # 如果存在处理后的简历数据，添加到组合数据中
        if processed_resume:
            combined_data["processed_resume"] = {
                "personal_data": json.loads(processed_resume.personal_data)
                if processed_resume.personal_data
                else None,
                "experiences": json.loads(processed_resume.experiences).get(
                    "experiences", []
                )
                if processed_resume.experiences
                else None,
                "projects": json.loads(processed_resume.projects).get("projects", [])
                if processed_resume.projects
                else [],
                "skills": json.loads(processed_resume.skills).get("skills", [])
                if processed_resume.skills
                else [],
                "research_work": json.loads(processed_resume.research_work).get(
                    "research_work", []
                )
                if processed_resume.research_work
                else [],
                "achievements": json.loads(processed_resume.achievements).get(
                    "achievements", []
                )
                if processed_resume.achievements
                else [],
                "education": json.loads(processed_resume.education).get("education", [])
                if processed_resume.education
                else [],
                "extracted_keywords": json.loads(
                    processed_resume.extracted_keywords
                ).get("extracted_keywords", [])
                if processed_resume.extracted_keywords
                else [],
                "processed_at": processed_resume.processed_at.isoformat()
                if processed_resume.processed_at
                else None,
            }

        return combined_data
