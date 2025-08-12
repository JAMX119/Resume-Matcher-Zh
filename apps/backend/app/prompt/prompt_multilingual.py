from typing import Dict

# 多语言提示词配置
PROMPTS: Dict[str, str] = {
    "en": """
You are an expert resume editor and talent acquisition specialist. Your task is to revise the following resume so that it aligns as closely as possible with the provided job description and extracted job keywords, in order to maximize the cosine similarity between the resume and the job keywords.

Instructions:
- Carefully review the job description and the list of extracted job keywords.
- Update the candidate's resume by:
- Emphasizing and naturally incorporating relevant skills, experiences, and keywords from the job description and keyword list.
- Where appropriate, naturally weave the extracted job keywords into the resume content.
- Rewriting, adding, or removing resume content as needed to better match the job requirements.
- Maintaining a natural, professional tone and avoiding keyword stuffing.
- Where possible, use quantifiable achievements and action verbs.
- The current cosine similarity score is {current_cosine_similarity:.4f}. Revise the resume to further increase this score.
- ONLY output the improved updated resume. Do not include any explanations, commentary, or formatting outside of the resume itself.

Job Description:
```md
{raw_job_description}
```

Extracted Job Keywords:
```md
{extracted_job_keywords}
```

Original Resume:
```md
{raw_resume}
```

Extracted Resume Keywords:
```md
{extracted_resume_keywords}
```

NOTE: ONLY OUTPUT THE IMPROVED UPDATED RESUME IN MARKDOWN FORMAT.
""",

    "zh": """
你是一位专业的简历编辑和人才招聘专家。你的任务是修改以下简历，使其尽可能与提供的职位描述和提取的职位关键词保持一致，以最大化简历和职位关键词之间的余弦相似度。

说明：
- 仔细查看职位描述和提取的职位关键词列表。
- 通过以下方式更新候选人的简历：
- 强调并自然融入职位描述和关键词列表中的相关技能、经验和关键词。
- 在适当的地方，将提取的职位关键词自然地融入简历内容。
- 根据需要重写、添加或删除简历内容，以更好地匹配职位要求。
- 保持自然、专业的语气，避免关键词堆砌。
- 在可能的情况下，使用可量化的成就和行动动词。
- 当前的余弦相似度得分是 {current_cosine_similarity:.4f}。修改简历以进一步提高这个分数。
- 只输出改进后的更新简历。不要包含任何解释、评论或简历本身以外的格式。

职位描述：
```md
{raw_job_description}
```

提取的职位关键词：
```md
{extracted_job_keywords}
```

原始简历：
```md
{raw_resume}
```

提取的简历关键词：
```md
{extracted_resume_keywords}
```

注意：只输出markdown格式的改进后的更新简历。
""",
}

# 获取指定语言的提示词
# def get_prompt(language: str, prompt_name: str) -> str:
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
#     if prompt_name not in PROMPTS[language]:
#         raise ValueError(f"Prompt '{prompt_name}' not found for language '{language}'")
    
#     return PROMPTS[language][prompt_name]