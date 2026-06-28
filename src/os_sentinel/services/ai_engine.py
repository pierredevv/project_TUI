"""AI Engine — Pluggable AI assistant interface."""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Optional

from os_sentinel.config import get_config


class AIProvider(ABC):
    """Abstract base for AI providers."""

    @abstractmethod
    async def ask(self, prompt: str, context: str = "") -> str:
        """Send a question and return the AI response."""
        ...


class MockAIProvider(AIProvider):
    """Built-in mock AI that provides pre-defined educational responses."""

    _RESPONSES = {
        "cpu": (
            "📊 **Análisis de CPU**\n\n"
            "El uso elevado de CPU puede deberse a:\n"
            "• Procesos con bucles intensivos\n"
            "• Compilación o procesamiento de datos\n"
            "• Malware o procesos no autorizados\n\n"
            "**Recomendaciones:**\n"
            "1. Identifique los procesos con mayor consumo en la pestaña Procesos\n"
            "2. Considere reducir la prioridad (nice) de procesos no críticos\n"
            "3. Verifique si hay tareas programadas ejecutándose"
        ),
        "ram": (
            "🧠 **Análisis de Memoria RAM**\n\n"
            "La memoria RAM es un recurso finito. Cuando se agota:\n"
            "• El SO recurre al swap (disco), que es ~100x más lento\n"
            "• Los procesos pueden ser terminados por el OOM Killer (Linux)\n"
            "• El sistema se vuelve notablemente más lento\n\n"
            "**Conceptos SO:**\n"
            "• Paginación: divide la memoria en páginas de tamaño fijo\n"
            "• Page fault: cuando una página no está en RAM\n"
            "• Thrashing: exceso de page faults degrada el rendimiento"
        ),
        "scheduling": (
            "⚙️ **Algoritmos de Planificación de CPU**\n\n"
            "• **FCFS**: Primero en llegar, primero en ser atendido. Simple pero puede causar convoy effect.\n"
            "• **SJF**: Trabajo más corto primero. Óptimo en tiempo de espera promedio pero difícil de predecir.\n"
            "• **Round Robin**: Cada proceso recibe un quantum de tiempo. Justo pero el quantum afecta el rendimiento.\n"
            "• **Prioridades**: Procesos con mayor prioridad se ejecutan primero. Riesgo de inanición."
        ),
        "default": (
            "🤖 **Asistente OS Sentinel**\n\n"
            "Puedo ayudarte a entender:\n"
            "• Métricas del sistema y qué significan\n"
            "• Resultados de auditorías y simulaciones\n"
            "• Conceptos de Sistemas Operativos\n"
            "• Recomendaciones de optimización\n\n"
            "Intenta preguntar sobre CPU, RAM, planificación de procesos, o cualquier alerta que veas."
        ),
    }

    async def ask(self, prompt: str, context: str = "") -> str:
        p = prompt.lower()
        await asyncio.sleep(0.5)  # Simulate latency
        for key, response in self._RESPONSES.items():
            if key in p:
                return response
        return self._RESPONSES["default"]


class OpenAIProvider(AIProvider):
    """OpenAI-compatible provider (GPT-4, etc.)."""

    def __init__(self) -> None:
        cfg = get_config().ai
        self._model = cfg.model
        self._api_key = cfg.api_key
        self._base_url = cfg.base_url or None
        self._max_tokens = cfg.max_tokens
        self._temperature = cfg.temperature

    async def ask(self, prompt: str, context: str = "") -> str:
        try:
            from openai import AsyncOpenAI
        except ImportError:
            return "⚠️ El paquete 'openai' no está instalado. Use: pip install openai"

        if not self._api_key:
            return "⚠️ API key no configurada. Configure OS_SENTINEL_AI_KEY o en config.yaml."

        system_msg = (
            "Eres un asistente experto en Sistemas Operativos y administración de servidores. "
            "Explica conceptos de forma clara y concisa. Responde en español. "
            "Contexto del sistema:\n" + context
        )
        client = AsyncOpenAI(api_key=self._api_key, base_url=self._base_url)
        try:
            response = await client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=self._max_tokens,
                temperature=self._temperature,
            )
            return response.choices[0].message.content or "Sin respuesta."
        except Exception as e:
            return f"⚠️ Error al consultar IA: {e}"


class AIEngine:
    """Facade for the AI system — selects provider based on config."""

    def __init__(self) -> None:
        cfg = get_config().ai
        if cfg.enabled and cfg.provider == "openai":
            self._provider: AIProvider = OpenAIProvider()
        else:
            self._provider = MockAIProvider()

    async def ask(self, prompt: str, context: str = "") -> str:
        return await self._provider.ask(prompt, context)

    @property
    def is_mock(self) -> bool:
        return isinstance(self._provider, MockAIProvider)
