# ⬢ OS Sentinel

**Plataforma Inteligente de Simulación Predictiva, Auditoría y Optimización de Servidores basada en Sistemas Operativos.**

> *"Analizar el presente para anticipar posibles comportamientos futuros mediante simulación basada en Sistemas Operativos."*

---

## 📸 Características

| Módulo | Descripción |
|:---|:---|
| 📊 **Dashboard** | Monitoreo en tiempo real de CPU, RAM, Swap, Disco, Red |
| 📋 **Procesos** | Lista de procesos con búsqueda, filtrado y ordenamiento |
| ⚙️ **Simulación** | Motor de scheduling: FCFS, SJF, Round Robin, Prioridades |
| 🔮 **Predicciones** | Análisis de tendencias y evaluación de riesgos |
| 🛡️ **Auditoría** | Verificaciones de seguridad, rendimiento y configuración |
| 🤖 **Asistente IA** | Explicaciones y recomendaciones inteligentes |
| 🔔 **Alertas** | Sistema de alertas clasificadas por severidad |
| 📄 **Reportes** | Generación de reportes en Markdown y HTML |
| ⚙️ **Configuración** | Umbrales, intervalos y preferencias personalizables |

---

## 🚀 Instalación

```bash
# Clonar el repositorio
git clone <repo-url>
cd proyecto_feria_2026_SO1

# Crear entorno virtual
python -m venv .venv

# Activar entorno (Windows)
.venv\Scripts\activate

# Activar entorno (Linux/macOS)
source .venv/bin/activate

# Instalar dependencias
pip install -e .
```

## ▶️ Ejecución

```bash
# Ejecutar la aplicación
python -m os_sentinel

# O usando el comando instalado
os-sentinel
```

## 🛠️ Tecnologías

- **Python 3.11+**
- **Textual** — Framework TUI moderno
- **Rich** — Formato de terminal avanzado
- **psutil** — Métricas del sistema
- **Pydantic** — Validación de datos
- **SQLite** — Persistencia
- **PyYAML** — Configuración

## 📁 Arquitectura

```
src/os_sentinel/
├── app.py              # Aplicación principal Textual
├── config.py           # Gestión de configuración
├── models/             # Modelos de datos (Pydantic)
├── services/           # Lógica de negocio
│   ├── monitor.py      # Monitor del sistema
│   ├── process_monitor.py
│   ├── simulation.py   # Motor de simulación
│   ├── predictor.py    # Motor predictivo
│   ├── auditor.py      # Motor de auditoría
│   ├── optimizer.py    # Motor de optimización
│   ├── ai_engine.py    # Motor IA
│   ├── alert_manager.py
│   ├── history.py      # Persistencia SQLite
│   └── reporter.py     # Generación de reportes
└── ui/                 # Interfaz de usuario
    ├── styles/         # Textual CSS
    ├── screens/        # Pantallas
    └── widgets/        # Widgets reutilizables
```

## ⌨️ Atajos de Teclado

| Tecla | Acción |
|:---|:---|
| `1` | Dashboard |
| `2` | Procesos |
| `3` | Simulación |
| `4` | Predicciones |
| `5` | Auditoría |
| `6` | Asistente IA |
| `7` | Alertas |
| `8` | Reportes |
| `9` | Configuración |
| `q` | Salir |

---

*Proyecto para Feria Universitaria — Ingeniería Informática*
