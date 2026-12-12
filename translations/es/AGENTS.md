# AGENTS.md

Guía para agentes de codificación de IA (y contribuyentes humanos) que trabajan en este repositorio. Si eres un
agente automatizado haciendo cambios aquí, lee este archivo primero y síguelo.

## Qué es este repositorio

**Construyendo Agentes de IA desde Cero hasta Producción** es un curso de aprendizaje de Microsoft. Enseña a los desarrolladores
a diseñar, construir, evaluar, desplegar y operar agentes de IA en **Microsoft Foundry** usando el
**Microsoft Agent Framework (MAF)**. El contenido está organizado en una secuencia de lecciones, cada una con un
`README.md` y ejemplos en Python ejecutables.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Documentos principales: `README.md` (empieza aquí), `MIGRATION-GUIDE.md` (detalle de migración del SDK), `CHANGELOG.md`.

## Reglas de oro

1. **Nunca hagas commit de secretos.** Solo `*.env.example` están bajo seguimiento; los archivos reales `.env` se ignoran en Git.
   No codifiques de forma fija endpoints, claves, tokens ni cadenas de conexión en ejemplos ni documentación.
2. **No modifiques `translations/` ni `translated_images/`.** Se generan automáticamente mediante una
   acción de GitHub de traducción. No los edites manualmente; realiza los cambios en los archivos de lecciones del nivel superior
   únicamente.
3. **No uses modelos obsoletos.** Usa **`gpt-5.1`** para chat/evaluación y **`gpt-5-codex`** para programación.
   Evita **introducir** el modelo `gpt-4o`, `gpt-4.1`, ni ningún otro modelo retirado, y no uses *GitHub Models*
   (se retiró el 30 de julio de 2026) — todos los modelos se sirven a través de Microsoft Foundry. Los modelos se retiran según
   [el calendario publicado por Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   a fecha del 10 de diciembre de 2026, `gpt-5-codex` se retirará el 17 de marzo de 2027 y `gpt-5.1` el 13 de julio de 2027. La ejecución semanal
   `check_model_lifecycle.py` avisa con 180 días de antelación y falla con 60 días de antelación. Cuando eso ocurra, implementa la
   sustitución, cambia los valores predeterminados, `.env.example` archivos, `azure.yaml` y la documentación a la vez, y repite las
   comprobaciones en vivo de las lecciones antes de fusionar.
4. **Usa la superficie actual del SDK.** Los ejemplos usan los paquetes de componentes de Agent Framework fijados en `requirements.txt`
   con `FoundryChatClient` y la **API de Responses**. No vuelvas a introducir los antiguos
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` patrones.
5. **Mantén la terminología actualizada**: *Microsoft Foundry* (no «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agente alojado en tu propio clúster de AKS (BYO AKS, versión preliminar)*.

## Configuración

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # las muestras se autentican con tu identidad de desarrollador
cp .env.example .env         # luego completa el endpoint de tu proyecto Foundry + modelo
```

Requisitos: **Python 3.12+**, el **Azure CLI** y acceso a un proyecto de **Microsoft Foundry**
con un modelo desplegado de la serie GPT-5. Cada README de lección enumera sus propios prerrequisitos y las variables de entorno
que necesita (ver el `.env.example` a nivel de lección donde esté presente).

## Ejecución de ejemplos

La mayoría de los ejemplos de lección 2 lanzan una **DevUI** local en un puerto dedicado (por ejemplo 8090–8096); el servidor A2A
en la lección 7 escucha en el puerto 9000. Revisa la cadena de documentación/README de cada ejemplo para el comando
y puerto exactos. Como los ejemplos llaman endpoints vivos de Foundry, necesitan un `.env` válido y `az login`.

## Validación de cambios

Usa los [comandos de validación del README](./README.md#validate-the-samples).
Ejecuta cada conjunto de pruebas de contrato de Python en el entorno para su propio `requirements.txt`.

- **Verificación estática (debe superarse antes de confirmar los cambios):** compilar cada ejemplo con byte-compile.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  En Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Enlaces de Markdown:** CI comprueba todo el Markdown de origen con lychee. Comprueba sin conexión los anclajes locales
  y los enlaces públicos con `.github/lychee.toml`.
- **Pruebas de contrato sin conexión:** `tests/test_repository_contracts.py` la compilación falla cuando un azd
  `azure.yaml` apunta a un proyecto, punto de entrada o Dockerfile inexistente, lee una variable que ningún README o
  `.env.example` documenta, o cuando falta un conjunto de pruebas en la matriz de CI. También analiza los archivos de origen en busca de
  modelos retirados, clientes heredados, endpoints de GitHub Models e identificadores o secretos activos. Sus
  mensajes indican el archivo y la regla, nunca el valor coincidente.
- **Definiciones de azd y comandos documentados:** el `manifests` trabajo de CI instala las extensiones de azd enumeradas
  en `.github/azd-extensions.txt`, ejecuta `azd ai agent doctor --local-only` en cada `azure.yaml` que
  encuentra, y ejecuta `python .github/scripts/check_azd_docs.py`, que comprueba los ejemplos de Markdown y los
  bloques de GitHub Actions `run:` para `azd` comandos, subcomandos e indicadores que faltan en la
  CLI instalada. Las solicitudes de incorporación de cambios usan las versiones fijadas de azd y las
  extensiones; la programación semanal también ejecuta la versión más reciente (`azd ext install
  microsoft.foundry`)para que un cambio en origen aparezca allí antes de llegar a los alumnos. Pon
  `docs-check: skip` en la línea anterior a un bloque de código para excluir un ejemplo deliberado de un comando obsoleto.
  En local, instala las mismas extensiones y ejecuta el script desde la raíz del repositorio.
- **Ciclo de vida de los modelos:** en la programación semanal y en las ejecuciones manuales (no en las solicitudes de incorporación de cambios, porque lee
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` detecta todos los nombres de modelo usados en los
  archivos de origen y los compara con el calendario de retirada de Learn. Emite una advertencia 180 días antes de la retirada y falla
  60 días antes o cuando se retira un modelo. Se ignoran los modelos prohibidos por el curso.
- **Prueba de humo:** `.github/workflows/smoke-test-hosted-agent.yml` puede invocar una implementación alojada existente,
  una solicitud predeterminada o una implementación de harness administrado (`workflow_dispatch` en `main`, OIDC).
  Las comprobaciones de las solicitudes de incorporación de cambios no requieren credenciales ni implementaciones de Azure. La lección sobre el alojamiento en AKS
  (La lección 8) solo se cubre sin conexión: pruebas unitarias y `azd ai agent doctor --local-only`.

CI detecta automáticamente `.py` archivos y `azure.yaml` definiciones, por lo que las nuevas muestras se incluyen sin modificar
el flujo de trabajo. Una nueva suite de pruebas (una `tests/` carpeta junto a una `requirements.txt`) necesita una entrada en la
`python-samples` prueba de contrato falla hasta que se añade. No confirmes código que falle
`py_compile`.

## Convenciones para commits

- Escribe commits enfocados con mensajes claros e imperativos.
- Incluye el remolque de coautoría en commits asistidos por agentes:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- No cometas caches generados, entornos virtuales ni archivos `.env` (todos ignorados por git).

## Dónde hacer cambios específicos

| Cambios | Ubicación |
|--------|----------|
| Narrativa del curso / texto de la lección | `lesson-*/README.md` (solo el código fuente — nunca `translations/`) |
| Código ejecutable | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependencias | `requirements.txt` archivos (mantener las versiones fijadas). Dependabot abre actualizaciones semanales agrupadas; fusiónalas solo cuando pase el flujo de validación del curso |
| Documentación de variables de entorno | `.env.example`, a nivel de lección `.env.example` |
| CI / barrera estática | `.github/workflows/` |
| Competencias del curso para asistentes de IA | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->