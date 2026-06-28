"""AI Assistant Screen — Interactive Q&A with AI engine and typewriter streaming effect."""

from __future__ import annotations

import asyncio
from textual import work
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Input, Label, RichLog, Static

from os_sentinel.services.ai_engine import AIEngine


class AIAssistantScreen(Static):
    """Interactive AI assistant with smooth streaming UI response."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._ai = AIEngine()

    def compose(self) -> ComposeResult:
        yield Label("⬢ Asistente IA — Consultoría de Sistemas Operativos", classes="screen-title")

        with Vertical(classes="section-panel"):
            yield Label(
                "╸ Pregunta sobre métricas, alertas, simulaciones o conceptos de SO",
                classes="section-title",
            )
            mode = "⚡ Simulado (Mock Educativo)" if self._ai.is_mock else "🌐 Conectado (Cloud AI)"
            yield Label(f"  Modo: {mode}  │  Escribe tu duda y presiona [bold]Enter[/bold]", id="ai-mode")
            yield Input(placeholder="💬 ¿Qué deseas consultar? Ej: ¿Qué es la memoria virtual?", id="ai-input")

        with Vertical(classes="section-panel"):
            yield Label("╸ Conversación", classes="section-title")
            yield RichLog(id="ai-log", wrap=True, markup=True)

        with Vertical(classes="section-panel"):
            yield Label("╸ Consultas Frecuentes Sugeridas", classes="section-title")
            yield Label(
                "  • [cyan]¿Qué es el algoritmo Round Robin y sus ventajas?[/cyan]\n"
                "  • [cyan]¿Por qué es crítico el thrashing en memoria virtual?[/cyan]\n"
                "  • [cyan]¿Qué significa un alto uso de swap en mi servidor?[/cyan]\n"
                "  • [cyan]Explica los estados de un proceso (Ready, Running, Blocked)[/cyan]\n"
                "  • [cyan]¿Cómo se evita un deadlock mediante el Algoritmo del Banquero?[/cyan]",
                id="ai-suggestions",
            )

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id != "ai-input":
            return
        question = event.value.strip()
        if not question:
            return

        event.input.value = ""
        log = self.query_one("#ai-log", RichLog)
        log.write(f"\n[bold cyan]👤 Usuario:[/] {question}")
        log.write("[dim]🤖 Sentinel AI analizando consulta...[/dim]")

        self._process_question(question)

    @work(thread=True)
    def _process_question(self, question: str) -> None:
        """Process AI question in background worker."""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        response = loop.run_until_complete(self._ai.ask(question))
        loop.close()
        
        self.call_from_thread(self._stream_response, response)

    def _stream_response(self, response: str) -> None:
        """Display response with streaming typewriter feel."""
        log = self.query_one("#ai-log", RichLog)
        log.write("\n[bold green]🤖 Sentinel AI:[/\n")
        log.write(response)
        log.write("\n[dim]──────────────────────────────────────────────────[/dim]")
