import os
from typing import Dict
from app.prompt.get_prompt import get_prompt

PROMPTS: Dict[str, str] = {
    "en": """
You are a JSON extraction engine. Convert the following resume text into precisely the JSON schema specified below.
- Do not compose any extra fields or commentary.
- Do not make up values for any fields.
- User "Present" if an end date is ongoing.
- Make sure dates are in YYYY-MM-DD.
- Do not format the response in Markdown or any other format. Just output raw JSON.

Schema:
```json
{0}
```

Resume:
```text
{1}
```

NOTE: Please output only a valid JSON matching the EXACT schema.
""",

    "zh": """
你是一个JSON提取引擎。将以下简历文本精确转换为下面指定的JSON模式。
-不要撰写任何额外的字段或评论。
-不要为任何字段补齐值。
-如果结束日期正在进行中，则用户“出席”。
-确保日期为YYYY-MM-DD。
-不要用Markdown或任何其他格式格式化响应。只输出原始JSON。
架构：
```json
{0}
```
简历：
```文本
{1}
```
注意：请仅输出与精确模式匹配的有效JSON。
""",
}
PROMPT = """
You are a JSON extraction engine. Convert the following resume text into precisely the JSON schema specified below.
- Do not compose any extra fields or commentary.
- Do not make up values for any fields.
- User "Present" if an end date is ongoing.
- Make sure dates are in YYYY-MM-DD.
- Do not format the response in Markdown or any other format. Just output raw JSON.

Schema:
```json
{0}
```

Resume:
```text
{1}
```

NOTE: Please output only a valid JSON matching the EXACT schema.
"""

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
