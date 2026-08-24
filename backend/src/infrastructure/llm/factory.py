from functools import lru_cache
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from infrastructure.config import settings


@lru_cache
def get_chat_llm() -> ChatOpenAI:
    """获取DeepSeek对话模型实例（OpenAI兼容接口）"""
    return ChatOpenAI(
        model=settings.deepseek_chat_model,
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
        streaming=True,
    )


@lru_cache
def get_embed_llm() -> OpenAIEmbeddings:
    """获取DeepSeek嵌入模型实例"""
    return OpenAIEmbeddings(
        model=settings.deepseek_embed_model,
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
    )
