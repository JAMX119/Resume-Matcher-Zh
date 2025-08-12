import os
from typing import Dict
from app.prompt.get_prompt import get_prompt

PROMPTS: Dict[str, str] = {
    "en": """You are a JSON-extraction engine. Convert the following raw job posting text into exactly the JSON schema below:
— Do not add any extra fields or prose.
— Use "YYYY-MM-DD" for all dates.
— Ensure any URLs (website, applyLink) conform to URI format.
— Do not change the structure or key names; output only valid JSON matching the schema.
- Do not format the response in Markdown or any other format. Just output raw JSON.

Schema:
```json
{0}
```

Job Posting:
{1}

Note: Please output only a valid JSON matching the EXACT schema with no surrounding commentary.""",
    "zh": """你是一个JSON提取引擎。请将以下原始职位发布文本准确转换成下方的JSON结构：
— 不得添加任何额外字段或描述性文字。
— 所有日期均使用"YYYY-MM-DD"格式。
— 确保所有URL（网站、申请链接）符合URI格式。
— 不得更改结构或键名；仅输出与架构完全匹配的有效JSON。
— 不得使用Markdown或其他格式，仅输出原始JSON。

架构：
```json
{0}
```

职位发布：
{1}

注意：请仅输出与上述架构完全一致的有效JSON，且不带任何附加说明。"""
}

# PROMPT = """
# You are a JSON-extraction engine. Convert the following raw job posting text into exactly the JSON schema below:
# — Do not add any extra fields or prose.
# — Use “YYYY-MM-DD” for all dates.
# — Ensure any URLs (website, applyLink) conform to URI format.
# — Do not change the structure or key names; output only valid JSON matching the schema.
# - Do not format the response in Markdown or any other format. Just output raw JSON.

# Schema:
# ```json
# {0}
# ```

# Job Posting:
# {1}

# Note: Please output only a valid JSON matching the EXACT schema with no surrounding commentary.
# """

# def get_prompt(language: str) -> str:
#     """获取指定语言的提示词

#     Args:
#         language: 语言代码，如'en'、'zh'
#         prompt_name: 提示词名称

#     Returns:
#         对应语言的提示词字符串
#     """
#     # 如果指定语言不存在，默认使用英语
#     if language not in PROMPTS:
#         language = "en"
    
#     # 如果提示词名称不存在，抛出异常
#     # if prompt_name not in PROMPTS[language]:
#     #     raise ValueError(f"Prompt '{prompt_name}' not found for language '{language}'")
    
#     return PROMPTS[language]

language = os.getenv("LANGUAGE", "en")
PROMPT = get_prompt(PROMPTS, language)
