"""
LLM 服务

封装统一的 LLM 调用接口，支持：
- Mock 模式（开发测试）
- DeepSeek API（真实 LLM）

使用方式：
    from app.services.llm_service import call_llm

    response = call_llm("你好，请介绍一下自己")
"""

import json
import logging
from typing import Optional

import httpx

from app.config import settings

# 配置日志
logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    """LLM 服务异常"""
    pass


def call_llm(prompt: str, system_message: Optional[str] = None) -> str:
    """
    统一的 LLM 调用函数

    Args:
        prompt: 用户提示词
        system_message: 系统消息（可选）

    Returns:
        LLM 返回的文本内容

    Raises:
        LLMServiceError: LLM 调用失败时抛出
    """
    provider = settings.LLM_PROVIDER.lower()

    if provider == "mock":
        return _call_mock(prompt)
    elif provider == "deepseek":
        return _call_deepseek(prompt, system_message)
    elif provider == "mimo":
        return _call_mimo(prompt, system_message)
    else:
        raise LLMServiceError(f"不支持的 LLM 提供商: {provider}")


def call_llm_json(prompt: str, system_message: Optional[str] = None) -> dict:
    """
    调用 LLM 并强制返回 JSON 格式

    Args:
        prompt: 用户提示词
        system_message: 系统消息（可选）

    Returns:
        解析后的 JSON 字典

    Raises:
        LLMServiceError: LLM 调用或 JSON 解析失败时抛出
    """
    # 在 prompt 末尾强制要求 JSON 格式
    json_prompt = prompt + "\n\n重要：请只返回 JSON 格式，不要返回 markdown 代码块，不要返回任何解释文字。"

    response = call_llm(json_prompt, system_message)

    # 尝试解析 JSON
    try:
        # 清理可能的 markdown 代码块
        cleaned = response.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        logger.error(f"JSON 解析失败: {e}")
        logger.error(f"原始返回内容: {response}")
        raise LLMServiceError(f"LLM 返回的不是有效 JSON: {e}")


def _call_mock(prompt: str) -> str:
    """
    Mock 模式调用（开发测试用）

    Args:
        prompt: 用户提示词

    Returns:
        模拟的 LLM 响应
    """
    # 简单的 mock 响应
    return '{"message": "这是 Mock 模式的响应，请配置 LLM_PROVIDER=deepseek 以使用真实 LLM"}'


def _call_deepseek(prompt: str, system_message: Optional[str] = None) -> str:
    """
    调用 DeepSeek API

    Args:
        prompt: 用户提示词
        system_message: 系统消息（可选）

    Returns:
        DeepSeek 返回的文本内容

    Raises:
        LLMServiceError: 调用失败时抛出
    """
    api_key = settings.DEEPSEEK_API_KEY
    base_url = settings.DEEPSEEK_BASE_URL
    model = settings.DEEPSEEK_MODEL

    if not api_key:
        raise LLMServiceError(
            "DeepSeek API Key 未配置，请在 .env 文件中设置 DEEPSEEK_API_KEY"
        )

    # 构建请求消息
    messages = []
    if system_message:
        messages.append({"role": "system", "content": system_message})
    messages.append({"role": "user", "content": prompt})

    # 构建请求体
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 2000,
        "stream": False
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        # 发送请求
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                f"{base_url}/chat/completions",
                json=payload,
                headers=headers
            )

        # 检查响应状态
        if response.status_code != 200:
            error_msg = f"DeepSeek API 调用失败: HTTP {response.status_code}"
            try:
                error_detail = response.json()
                error_msg += f" - {error_detail.get('error', {}).get('message', '')}"
            except:
                error_msg += f" - {response.text}"
            logger.error(error_msg)
            raise LLMServiceError(error_msg)

        # 解析响应
        result = response.json()
        content = result["choices"][0]["message"]["content"]

        logger.info(f"DeepSeek API 调用成功，模型: {model}")
        return content

    except httpx.TimeoutException:
        error_msg = "DeepSeek API 调用超时"
        logger.error(error_msg)
        raise LLMServiceError(error_msg)
    except httpx.RequestError as e:
        error_msg = f"DeepSeek API 请求错误: {e}"
        logger.error(error_msg)
        raise LLMServiceError(error_msg)
    except KeyError as e:
        error_msg = f"DeepSeek API 响应格式错误: {e}"
        logger.error(error_msg)
        raise LLMServiceError(error_msg)
    except LLMServiceError:
        raise
    except Exception as e:
        error_msg = f"DeepSeek API 调用异常: {e}"
        logger.error(error_msg)
        raise LLMServiceError(error_msg)


def _call_mimo(prompt: str, system_message: Optional[str] = None) -> str:
    """
    调用小米 MIMO API

    Args:
        prompt: 用户提示词
        system_message: 系统消息（可选）

    Returns:
        MIMO 返回的文本内容

    Raises:
        LLMServiceError: 调用失败时抛出
    """
    api_key = settings.MIMO_API_KEY
    base_url = settings.MIMO_BASE_URL
    model = settings.MIMO_MODEL

    if not api_key:
        raise LLMServiceError(
            "MIMO API Key 未配置，请在 .env 文件中设置 MIMO_API_KEY"
        )

    # 构建请求消息
    messages = []
    if system_message:
        messages.append({"role": "system", "content": system_message})
    messages.append({"role": "user", "content": prompt})

    # 构建请求体（OpenAI Compatible API 格式）
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 2000,
        "stream": False
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        # 发送请求
        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                f"{base_url}/chat/completions",
                json=payload,
                headers=headers
            )

        # 检查响应状态
        if response.status_code != 200:
            error_msg = f"MIMO API 调用失败: HTTP {response.status_code}"
            try:
                error_detail = response.json()
                error_msg += f" - {error_detail.get('error', {}).get('message', '')}"
            except:
                error_msg += f" - {response.text}"
            logger.error(error_msg)
            raise LLMServiceError(error_msg)

        # 解析响应
        result = response.json()
        content = result["choices"][0]["message"]["content"]

        logger.info(f"MIMO API 调用成功，模型: {model}")
        return content

    except httpx.TimeoutException:
        error_msg = "MIMO API 调用超时"
        logger.error(error_msg)
        raise LLMServiceError(error_msg)
    except httpx.RequestError as e:
        error_msg = f"MIMO API 请求错误: {e}"
        logger.error(error_msg)
        raise LLMServiceError(error_msg)
    except KeyError as e:
        error_msg = f"MIMO API 响应格式错误: {e}"
        logger.error(error_msg)
        raise LLMServiceError(error_msg)
    except LLMServiceError:
        raise
    except Exception as e:
        error_msg = f"MIMO API 调用异常: {e}"
        logger.error(error_msg)
        raise LLMServiceError(error_msg)
