import os
from app.prompt.get_prompt import get_prompt
from app.prompt.prompt_multilingual import PROMPTS

# 默认使用英语提示词
language = os.getenv("LANGUAGE", "en")
PROMPT = get_prompt(PROMPTS, language)

# 可以根据需要通过修改语言代码来切换提示词语言
# 例如: PROMPT = get_prompt("zh", "resume_improvement")

# 实际应用中，可以从配置或请求参数中获取语言代码
# 例如: language = config.get("language", "en")
#       PROMPT = get_prompt(language, "resume_improvement")
