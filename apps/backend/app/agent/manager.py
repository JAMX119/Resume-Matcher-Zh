import os
from typing import Dict, Any

from .exceptions import ProviderError
from .strategies.wrapper import JSONWrapper, MDWrapper
from .providers.ollama import OllamaProvider, OllamaEmbeddingProvider
from .providers.openai import OpenAIProvider, OpenAIEmbeddingProvider


class AgentManager:
    def __init__(self, strategy: str | None = None, model: str | None = None) -> None:
        # 根据传入的策略参数，选择对应的策略类
        match strategy:
            case "md":
                self.strategy = MDWrapper() 
            case "json":
                self.strategy = JSONWrapper()
            case _:
                self.strategy = JSONWrapper()
        self.model = model or os.getenv("MODEL_NAME") or "gemma3:4b"

    async def _get_provider(self, **kwargs: Any) -> OllamaProvider | OpenAIProvider:
        # 从传入的参数或环境变量中获取API密钥和基础URL
        openai_base_url = kwargs.get("openai_base_url", os.getenv("OPENAI_BASE_URL"))
        openai_api_key = kwargs.get("openai_api_key", os.getenv("OPENAI_API_KEY"))

        # 其次检查OpenAI
        if openai_api_key:
            return OpenAIProvider(
                base_url=openai_base_url,
                api_key=openai_api_key,
                model=self.model
            )

        # 最后检查Ollama
        installed_ollama_models = await OllamaProvider.get_installed_models()
        if self.model in installed_ollama_models:
            return OllamaProvider(model_name=self.model)
        
        # 如果都不匹配，则抛出异常
        raise ProviderError(
            f"Model '{model}' is not found. Check if it's installed in Ollama or provide valid API keys for SiliconFlow/OpenAI"
        )

    async def run(self, prompt: str, **kwargs: Any) -> Dict[str, Any]:
        """
        Run the agent with the given prompt and generation arguments.
        """
        # 获取provider
        provider = await self._get_provider(**kwargs)
        # 运行策略
        return await self.strategy(prompt, provider, **kwargs)


class EmbeddingManager:
    def __init__(self, model: str | None = None) -> None:
        # 初始化EmbeddingManager类，设置默认的embedding模型
        self._model = model or os.getenv("EMBEDDING_MODEL") or "nomic-embed-text:137m-v1.5-fp16" # 获取环境变量EMBEDDING_MODEL的值，如果没有设置则使用默认值

    async def _get_embedding_provider(
        self, **kwargs: Any
    ) -> OllamaEmbeddingProvider | OpenAIEmbeddingProvider:
        # 获取embedding提供者
        openai_api_key = kwargs.get("openai_api_key", os.getenv("OPENAI_API_KEY"))
        model = kwargs.get("embedding_model", self._model)

        # 其次检查OpenAI
        if openai_api_key:
            base_url = kwargs.get("openai_base_url", os.getenv("OPENAI_BASE_URL"))
            return OpenAIEmbeddingProvider(api_key=openai_api_key, embedding_model=model, base_url=base_url)

        # 最后检查Ollama
        installed_ollama_models = await OllamaProvider.get_installed_models()
        if model not in installed_ollama_models:
            raise ProviderError(
                f"Ollama Model '{model}' is not found. Run `ollama pull {model} or pick from any available models {installed_ollama_models}"
            )
        
        return OllamaEmbeddingProvider(embedding_model=model)

    async def embed(self, text: str, **kwargs: Any) -> list[float]:
        """
        Get the embedding for the given text.
        """
        # 获取给定文本的embedding
        provider = await self._get_embedding_provider(**kwargs)
        # 调用_get_embedding_provider方法获取embedding提供者
        return await provider.embed(text)
