"""Report Generator — Produces Markdown and HTML reports."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from os_sentinel.config import get_config
from os_sentinel.models.report import ReportData


class ReportGenerator:
    """Generates reports in Markdown and HTML formats."""

    def generate(self, data: ReportData) -> dict[str, str]:
        """Generate reports in all configured formats. Returns {format: filepath}."""
        cfg = get_config().reports
        out_dir = Path(cfg.output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        results = {}

        if "markdown" in cfg.formats:
            path = out_dir / f"report_{ts}.md"
            path.write_text(self._to_markdown(data), encoding="utf-8")
            results["markdown"] = str(path)

        if "html" in cfg.formats:
            path = out_dir / f"report_{ts}.html"
            path.write_text(self._to_html(data), encoding="utf-8")
            results["html"] = str(path)

        return results

    def _to_markdown(self, data: ReportData) -> str:
        lines = [
            f"# {data.title}",
            f"**Fecha:** {data.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "---",
            "",
            "## Estado del Sistema",
        ]
        if data.system_snapshot:
            snap = data.system_snapshot
            lines.extend([
                f"- **CPU:** {snap.get('cpu',{}).get('percent_total','N/A')}%",
                f"- **RAM:** {snap.get('memory',{}).get('percent','N/A')}%",
                f"- **Swap:** {snap.get('swap',{}).get('percent','N/A')}%",
                f"- **Procesos:** {snap.get('process_count','N/A')}",
                "",
            ])

        if data.audit_findings:
            lines.extend(["## Auditoría", "| Hallazgo | Severidad | Impacto |", "|:---|:---|:---|"])
            for f in data.audit_findings:
                lines.append(f"| {f.get('title','')} | {f.get('severity','')} | {f.get('impact','')} |")
            lines.append("")

        if data.predictions:
            lines.extend(["## Predicciones", "| Métrica | Riesgo | Valor Actual | Proyectado |", "|:---|:---|:---|:---|"])
            for p in data.predictions:
                lines.append(f"| {p.get('metric','')} | {p.get('risk_level','')} | {p.get('current_value','')}% | {p.get('projected_value','')}% |")
            lines.append("")

        if data.recommendations:
            lines.extend(["## Recomendaciones"])
            for r in data.recommendations:
                lines.extend([f"### {r.get('title','')}", f"{r.get('description','')}", f"**Acción:** {r.get('action','')}", ""])

        if data.alerts:
            lines.extend(["## Alertas", "| Hora | Nivel | Descripción |", "|:---|:---|:---|"])
            for a in data.alerts:
                lines.append(f"| {a.get('timestamp','')} | {a.get('level','')} | {a.get('description','')} |")

        lines.extend(["", "---", f"*Generado por OS Sentinel v{get_config().app.version}*"])
        return "\n".join(lines)

    def _to_html(self, data: ReportData) -> str:
        md = self._to_markdown(data)
        # Simple markdown-to-HTML conversion for the report
        html_body = md.replace("\n", "<br>\n")
        return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>{data.title}</title>
    <style>
        body {{ font-family: 'Segoe UI', sans-serif; max-width: 900px; margin: 40px auto;
               padding: 20px; background: #0d1117; color: #f0f6fc; }}
        h1, h2, h3 {{ color: #58a6ff; }}
        table {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
        th, td {{ border: 1px solid #30363d; padding: 8px 12px; text-align: left; }}
        th {{ background: #161b22; }}
        hr {{ border-color: #30363d; }}
        code {{ background: #161b22; padding: 2px 6px; border-radius: 4px; }}
    </style>
</head>
<body>
{html_body}
</body>
</html>"""
