import os
import logging
from typing import Any, Dict, List, Optional
from fastapi.concurrency import run_in_threadpool

from ..exceptions import ProviderError
from .base import Provider, EmbeddingProvider

logger = logging.getLogger(__name__)

class SiliconFlowProvider(Provider):
    def __init__(
        self,
        model_name: str = "Qwen/Qwen2-7B-Instruct",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        api_key = api_key or os.getenv("SILICONFLOW_API_KEY")
        base_url = base_url or os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1")
        
        if not api_key:
            raise ProviderError("SiliconFlow API key is missing")
        
        try:
            import siliconflow
            self._client = siliconflow.OpenAI(
                api_key=api_key,
                base_url=base_url
            )
            self.model = model_name
            self.instructions = ""
        except ImportError:
            raise ProviderError("siliconflow package is not installed. Please install it with 'pip install siliconflow'")
        except Exception as e:
            raise ProviderError(f"Failed to initialize SiliconFlow client: {e}")

    def _generate_sync(self, prompt: str, options: Dict[str, Any]) -> str:
        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.instructions},
                    {"role": "user", "content": prompt}
                ],
                **options,
            )
            return response.choices[0].message.content
        except Exception as e:
            raise ProviderError(f"SiliconFlow - error generating response: {e}") from e

    async def __call__(self, prompt: str, **generation_args: Any) -> str:
        opts = {
            "temperature": generation_args.get("temperature", 0),
            "top_p": generation_args.get("top_p", 0.9),
            "max_tokens": generation_args.get("max_length", 20000),
        }
        return await run_in_threadpool(self._generate_sync, prompt, opts)


class SiliconFlowEmbeddingProvider(EmbeddingProvider):
    def __init__(
        self,
        api_key: Optional[str] = None,
        embedding_model: str = "BAAI/bge-large-en-v1.5",
        base_url: Optional[str] = None
    ):
        api_key = api_key or os.getenv("SILICONFLOW_API_KEY")
        base_url = base_url or os.getenv("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1")
        
        if not api_key:
            raise ProviderError("SiliconFlow API key is missing")
        
        try:
            import siliconflow
            self._client = siliconflow.OpenAI(
                api_key=api_key,
                base_url=base_url
            )
            self._model = embedding_model
        except ImportError:
            raise ProviderError("siliconflow package is not installed. Please install it with 'pip install siliconflow'")
        except Exception as e:
            raise ProviderError(f"Failed to initialize SiliconFlow embedding client: {e}")

    async def embed(self, text: str) -> List[float]:
        try:
            response = await run_in_threadpool(
                self._client.embeddings.create,
                input=text,
                model=self._model
            )
            return response.data[0].embedding
        except Exception as e:
            raise ProviderError(f"SiliconFlow - error generating embedding: {e}") from e