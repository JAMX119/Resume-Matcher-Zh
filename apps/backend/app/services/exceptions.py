from typing import Optional
# 导入 Optional 类型用于表示可选参数


class ResumeNotFoundError(Exception):
    """
    当数据库中找不到简历时抛出的异常。
    """

    def __init__(self, resume_id: Optional[str] = None, message: Optional[str] = None):
        # 如果提供了简历ID但没有消息，则生成默认消息
        if resume_id and not message:
            message = f"找不到ID为 {resume_id} 的简历。"
        # 如果没有提供消息，则使用通用消息
        elif not message:
            message = "找不到简历。"
        # 调用父类构造函数
        super().__init__(message)
        # 保存简历ID属性
        self.resume_id = resume_id


class JobNotFoundError(Exception):
    """
    当数据库中找不到职位时抛出的异常。
    """

    def __init__(self, job_id: Optional[str] = None, message: Optional[str] = None):
        # 如果提供了职位ID但没有消息，则生成默认消息
        if job_id and not message:
            message = f"找不到ID为 {job_id} 的职位。"
        # 如果没有提供消息，则使用通用消息
        elif not message:
            message = "找不到职位。"
        # 调用父类构造函数
        super().__init__(message)
        # 保存职位ID属性
        self.job_id = job_id


class ResumeValidationError(Exception):
    """
    当结构化简历验证失败时抛出的异常。
    """

    def __init__(
        self,
        resume_id: Optional[str] = None,
        validation_error: Optional[str] = None,
        message: Optional[str] = None,
    ):
        # 如果提供了自定义消息，则使用它
        if message:
            pass
        # 如果提供了验证错误信息，则使用它构建消息
        elif validation_error:
            message = f"简历解析失败: {validation_error}。请确保您的简历包含所有必需的信息并具有正确的格式。"
        # 如果提供了简历ID，则使用它构建消息
        elif resume_id:
            message = f"ID为 {resume_id} 的简历在结构化解析过程中验证失败。"
        # 否则使用通用消息
        else:
            message = "简历在结构化解析过程中验证失败。"
        # 调用父类构造函数
        super().__init__(message)
        # 保存简历ID和验证错误属性
        self.resume_id = resume_id
        self.validation_error = validation_error


class ResumeParsingError(Exception):
    """
    当简历处理和存储到数据库失败时抛出的异常。
    """

    def __init__(self, resume_id: Optional[str] = None, message: Optional[str] = None):
        # 如果提供了简历ID但没有消息，则生成默认消息
        if resume_id and not message:
            message = f"ID为 {resume_id} 的简历解析失败。"
        # 如果没有提供消息，则使用通用消息
        elif not message:
            message = "找不到解析后的简历。"
        # 调用父类构造函数
        super().__init__(message)
        # 保存简历ID属性
        self.resume_id = resume_id


class JobParsingError(Exception):
    """
    当职位处理和存储到数据库失败时抛出的异常。
    """

    def __init__(self, job_id: Optional[str] = None, message: Optional[str] = None):
        # 如果提供了职位ID但没有消息，则生成默认消息
        if job_id and not message:
            message = f"ID为 {job_id} 的职位解析失败。"
        # 如果没有提供消息，则使用通用消息
        elif not message:
            message = "找不到解析后的职位。"
        # 调用父类构造函数
        super().__init__(message)
        # 保存职位ID属性
        self.job_id = job_id


class ResumeKeywordExtractionError(Exception):
    """
    当从简历中提取关键词失败或未提取到关键词时抛出的异常。
    """

    def __init__(self, resume_id: Optional[str] = None, message: Optional[str] = None):
        # 如果提供了简历ID但没有消息，则生成默认消息
        if resume_id and not message:
            message = f"ID为 {resume_id} 的简历关键词提取失败。没有提取的关键词，无法进行简历优化。"
        # 如果没有提供消息，则使用通用消息
        elif not message:
            message = "简历关键词提取失败。没有关键词，无法优化简历。"
        # 调用父类构造函数
        super().__init__(message)
        # 保存简历ID属性
        self.resume_id = resume_id


class JobKeywordExtractionError(Exception):
    """
    当从职位中提取关键词失败或未提取到关键词时抛出的异常。
    """

    def __init__(self, job_id: Optional[str] = None, message: Optional[str] = None):
        # 如果提供了职位ID但没有消息，则生成默认消息
        if job_id and not message:
            message = f"ID为 {job_id} 的职位关键词提取失败。没有职位关键词，无法进行简历优化。"
        # 如果没有提供消息，则使用通用消息
        elif not message:
            message = "职位关键词提取失败。没有职位要求，无法优化简历。"
        # 调用父类构造函数
        super().__init__(message)
        # 保存职位ID属性
        self.job_id = job_id
