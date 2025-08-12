from typing import Dict

def get_prompt(PROMPTS: Dict[str, str], language: str) -> str:
    """获取指定语言的提示词

    Args:
        language: 语言代码，如'en'、'zh'

    Returns:
        对应语言的提示词字符串
    """
    # 如果指定语言不存在，默认使用英语
    if language not in PROMPTS:
        language = "en"
    
    return PROMPTS[language]