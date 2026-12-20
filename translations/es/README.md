# Creación de agentes de IA desde cero hasta producción

![Creación de agentes de IA desde cero hasta producción](../../translated_images/es/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Compatibilidad con varios idiomas

#### Traducciones mantenidas con [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Árabe](../ar/README.md) | [Bengalí](../bn/README.md) | [Búlgaro](../bg/README.md) | [Birmano (Myanmar)](../my/README.md) | [Chino (Simplificado)](../zh-CN/README.md) | [Chino (Tradicional, Hong Kong)](../zh-HK/README.md) | [Chino (Tradicional, Macao)](../zh-MO/README.md) | [Chino (Tradicional, Taiwán)](../zh-TW/README.md) | [Croata](../hr/README.md) | [Checo](../cs/README.md) | [Danés](../da/README.md) | [Neerlandés](../nl/README.md) | [Estonio](../et/README.md) | [Finés](../fi/README.md) | [Francés](../fr/README.md) | [Alemán](../de/README.md) | [Griego](../el/README.md) | [Hebreo](../he/README.md) | [Hindi](../hi/README.md) | [Húngaro](../hu/README.md) | [Indonesio](../id/README.md) | [Italiano](../it/README.md) | [Japonés](../ja/README.md) | [Canarés](../kn/README.md) | [Jemer](../km/README.md) | [Coreano](../ko/README.md) | [Lituano](../lt/README.md) | [Malayo](../ms/README.md) | [Malayalam](../ml/README.md) | [Maratí](../mr/README.md) | [Nepalí](../ne/README.md) | [Pidgin nigeriano](../pcm/README.md) | [Noruego](../no/README.md) | [Persa (Farsi)](../fa/README.md) | [Polaco](../pl/README.md) | [Portugués (Brasil)](../pt-BR/README.md) | [Portugués (Portugal)](../pt-PT/README.md) | [Punyabí (Gurmují)](../pa/README.md) | [Rumano](../ro/README.md) | [Ruso](../ru/README.md) | [Serbio (Cirílico)](../sr/README.md) | [Eslovaco](../sk/README.md) | [Esloveno](../sl/README.md) | [Español](./README.md) | [Suajili](../sw/README.md) | [Sueco](../sv/README.md) | [Tagalo (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Tailandés](../th/README.md) | [Turco](../tr/README.md) | [Ucraniano](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamita](../vi/README.md)

> **Preferir clonar localmente?**
>
> Este repositorio incluye traducciones a más de 50 idiomas, lo que aumenta considerablemente el tamaño de la descarga. Para clonar sin las traducciones, usa la extracción dispersa:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Esto te proporciona todo lo que necesitas para completar el curso con una descarga mucho más rápida.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Un curso que enseña los fundamentos del ciclo de vida del desarrollo de agentes de IA

[![Licencia de GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Colaboradores de GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problemas de GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Solicitudes de incorporación de cambios de GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Se aceptan solicitudes de incorporación de cambios](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord de Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Primeros pasos

Este curso incluye lecciones sobre los fundamentos de la creación y la implementación de agentes de IA.

Cada lección se basa en la anterior, por lo que recomendamos empezar por el principio y avanzar hasta el final.

Si quieres explorar más temas sobre agentes de IA, puedes consultar el [Curso de agentes de IA para principiantes](https://aka.ms/ai-agents-beginners).

### Conoce a otros estudiantes y resuelve tus dudas

Si te atascas o tienes preguntas sobre cómo crear agentes de IA, únete a nuestro canal de Discord específico en [Discord de Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Requisitos

Las lecciones 1 y 5 se centran en decisiones de diseño y producción. Las demás lecciones incluyen ejemplos ejecutables. Puedes [crear una bifurcación de este repositorio](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) para crear tu propia copia.

Actualmente, este curso utiliza lo siguiente:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) : un proyecto con un modelo **de la serie GPT-5** implementado (por ejemplo `gpt-5.1`). No **uses** los modelos retirados GPT-4o / ni GPT-4.1.
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) : inicia sesión con `az login` antes de ejecutar cualquier ejemplo
- **Python 3.12 o posterior**

Asegúrate de tener acceso a estos servicios antes de empezar.

**Ciclo de vida de los modelos:** Los modelos de Foundry se retiran según un calendario publicado. Al 10 de diciembre de 2026, Microsoft Learn indica que `gpt-5-codex` (el modelo del agente de programación) se retirará el **17 de marzo de 2027** y `gpt-5.1` el **13 de julio de 2027**; los modelos GPT-5 y GPT-6 más recientes están disponibles de forma general. La mayoría de los ejemplos de agentes de texto leen el nombre de la implementación de una variable de entorno como `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` o `MODEL_DEPLOYMENT`; algunos la requieren, mientras que otros proporcionan un valor predeterminado. Para cambiar a un modelo más reciente, impleméntalo y modifica la variable del ejemplo o la configuración guardada del agente. Algunos manifiestos especifican directamente un modelo, incluido el de la lección 8 `azure.yaml`. Consulta el [calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de empezar. Una comprobación semanal de CI avisa cuando un modelo mencionado en este curso está cerca de retirarse.

### Desarrollar en un contenedor

La [configuración de devcontainer](../../.devcontainer/devcontainer.json) usa la imagen pública
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` y proporciona Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI y extensiones de Python y Bicep
para VS Code. También funciona en GitHub Codespaces. El prefijo `3-` fija la versión principal de la imagen;
fija la versión de Python usada por el curso en CI. `3.12` La configuración del contenedor no requiere un registro privado ni iniciar sesión en Azure.
La configuración del contenedor no requiere un registro privado ni iniciar sesión en Azure.

1. Para el desarrollo local, instala Docker Desktop (u otro entorno de ejecución compatible con Docker) y la extensión de VS Code **Dev Containers** , y luego inicia Docker.
2. Abre este repositorio en VS Code y ejecuta **Dev Containers: Reopen in Container** desde la paleta de comandos, o crea un Codespace para el repositorio.
3. Espera a que la configuración instale los requisitos de Python de la raíz en `/home/vscode/.venvs/course`, seleccionados automáticamente para Python y los terminales nuevos. No actives un entorno virtual creado en el sistema operativo anfitrión.
4. Crea un archivo raíz `.env` a partir de [`.env.example`](../../.env.example), conservando los valores existentes, y completa la configuración del proyecto de Microsoft Foundry y del modelo.
5. En el terminal del contenedor, inicia sesión con `az login --use-device-code`. Para las lecciones de implementación, ejecuta también `azd auth login --use-device-code`.

Sigue las instrucciones de la lección para ejecutar los ejemplos. Se reenvían automáticamente los puertos de DevUI **8090-8096**, y el puerto del servidor A2A
y los puertos de ChatKit **9000**, y **3000** 8001 **8001** se reenvían automáticamente.
Durante la configuración del contenedor no se inician agentes ni se aprovisionan recursos de Azure.

La lección 4 tiene dependencias adicionales de backend, agente hospedado y frontend. Sigue sus
[instrucciones de configuración](./lesson-4-agentdeployment/README.md), utilizando entornos virtuales separados
para sus componentes de Python, de modo que cada uno use sus propios requisitos.
Instala los paquetes del frontend con `npm ci`
desde su directorio de frontend.

Python 3.12 del contenedor de desarrollo puede ejecutar los ejemplos del curso y ChatKit. Para el
entorno de ejecución hospedado en sí, usa su Dockerfile de Python 3.13 o la implementación de la lección mediante `azd` código fuente
; ambos seleccionan el entorno de ejecución independientemente del contenedor de desarrollo.

Al usar GitHub Codespaces en el navegador, inicia el frontend desde ese directorio
permitiendo explícitamente su nombre de host reenviado mediante la ejecución de
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

El contenedor puede acceder al daemon de Docker del host para compilar imágenes de la lección 4. Abre únicamente
repositorios de confianza en él, porque el acceso a Docker permite controlar el daemon del host.
Las credenciales de Azure no se montan desde el host; vuelve a iniciar sesión dentro del contenedor
después de reconstruirlo. Los archivos existentes `.env` nunca se sobrescriben durante la configuración del contenedor.

> **💰 Costos y limpieza.** Las lecciones prácticas crean recursos reales de Azure: un proyecto de Microsoft Foundry
> , una implementación de modelo, un almacén vectorial y (en las lecciones 4 a 6,) agentes hospedados y cajas de herramientas.
> Estos recursos pueden generar costos mientras existan. Al terminar una lección —o el curso—, elimina los
> recursos que ya no necesites. Lo más sencillo es colocar todo en un grupo de recursos dedicado
> y eliminar el grupo completo cuando hayas terminado:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> También puedes eliminar agentes, almacenes vectoriales y cajas de herramientas individuales desde el portal de Foundry.

> **Nota sobre los modelos.** Este curso ofrece todos los modelos a través de **Microsoft Foundry**. No **utiliza**
> GitHub Models, *que se retiró el*, 30 de julio de 2026 **; Microsoft Foundry es la** vía oficial de migración. Si tienes código antiguo que llama a GitHub Models, dirígelo a una implementación de modelo de Foundry
> en su lugar.
> Empieza por

Elegir un tipo de agente [para comparar los agentes de indicaciones y hospedados de Foundry, el entorno de ejecución de Microsoft Copilot](./lesson-1-agent-design/README.md#choosing-an-agent-type)
en versión preliminar **(en Foundry, y los agentes de Microsoft 365 Copilot. El curso mantiene la)** lógica del agente de incorporación para desarrolladores
en tu código mientras Foundry administra su hospedaje en producción.
Para ver la diferencia en el código, ejecuta el

laboratorio de agente de indicaciones guardado y entorno de ejecución administrado [. El agente de indicaciones predeterminado devuelve una lista de comprobación de incorporación. El ejemplo del entorno de ejecución la guarda en un espacio de trabajo de conversación y la recupera en el siguiente turno. Usa](./lesson-2-agent-development/saved-agents/README.md)la lección 4 [en su lugar, cuando necesites que Foundry ejecute tu propio proceso de Python. Consulta la](./lesson-4-agentdeployment/README.md) tabla de disponibilidad de Foundry [antes de elegir un modelo, una herramienta o un entorno de ejecución en versión preliminar.](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) 🗃️ Lecciones

## Lección

| **Descripción**         | **Diseño de agentes**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Introducción al caso de uso del agente de incorporación para desarrolladores y a cómo diseñar agentes eficaces](./lesson-1-agent-design/README.md)       | Desarrollo de agentes  |
| [Usando Microsoft Agent Framework](./lesson-2-agent-development/README.md)  | MAF (, crea un conjunto de agentes especializados para ayudar a los nuevos desarrolladores a incorporarse.)Evaluación de agentes       |
| [Usando Microsoft Foundry, descubre cómo se están desempeñando nuestros agentes de IA y cómo mejorarlos.](./lesson-3-agent-evals/README.md)  | Implementación de agentes |
| [Usando agentes hospedados de Microsoft Foundry y OpenAI ChatKit, descubre cómo implementar un agente de IA en producción.](./lesson-4-agentdeployment/README.md)   | Agentes hospedados en producción       |
| [Lleva un agente hospedado a producción empresarial: agentes hospedados frente a hosts de capacidades, almacenamiento propio, memoria y gobernanza.](./lesson-5-hosted-agents-production/README.md)   | Lleva un agente hospedado a producción empresarial: agentes hospedados frente a hosts de capacidades, almacenamiento propio, memoria y gobernanza.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Define herramientas una sola vez y adminístralas de forma centralizada: crea una caja de herramientas, úsala desde un agente mediante un único endpoint MCP y versiona las herramientas de forma segura.       |
| [Multiagente y A2A](./lesson-7-multi-agent-a2a/README.md)   | Combina agentes como servicios conectados en red: expón un agente mediante el protocolo abierto Agent-to-Agent (A2A) y utiliza un agente remoto como par.       |
| [Agentes alojados en tu propio AKS (Versión preliminar)](./lesson-8-hosted-agents-on-aks/README.md)   | Ejecuta un agente alojado en un clúster de Kubernetes que administres: usa tu propio AKS, el modelo operativo compartido, una comprobación previa del clúster y una guía de implementación.       |
| [Optimizador de agentes (Versión preliminar)](./lesson-9-agent-optimizer/README.md)   | Mejora un agente mediante un ciclo basado en evaluaciones: puntúa una referencia, deja que Agent Optimizer proponga opciones y, luego, revisa y aplica la mejor.       |
| [Rutinas (Versión preliminar)](./lesson-10-routines/README.md)   | Ejecuta un agente según una programación o en respuesta a un evento, consulta el historial de ejecuciones y elimina rutinas para que dejen de consumir tokens.       |
| [Agentes de voz](./lesson-11-voice-agents/README.md)   | Dale voz a un agente: crea un agente de voz administrado, habla con él desde Python sin micrófono y explora el flujo de eventos, la latencia y la seguridad.       |
| [Supervisión en producción](./lesson-12-production-monitoring/README.md)   | Opera un agente después de su lanzamiento: envía trazas a Application Insights, consúltalas con KQL y puntúa el tráfico en vivo mediante evaluación continua (versión preliminar).       |
| [CI/CD para agentes](./lesson-13-agent-cicd/README.md)   | Evita que los agentes sufran regresiones: ejecuta evaluaciones y pruebas de humo en GitHub Actions y promueve a producción una versión probada.       |
| [Memoria y habilidades (Versión preliminar)](./lesson-14-memory-and-skills/README.md)   | Dale a un agente memoria a largo plazo entre conversaciones y empaqueta habilidades reutilizables y versionadas que puedas adjuntar a los agentes.       |


## Validar los ejemplos

El [flujo de validación del curso](../../.github/workflows/smoke-test-hosted-agent.yml) se ejecuta en solicitudes de incorporación de cambios, inserciones en `main`, y semanalmente. La ejecución semanal detecta cambios fuera de este repositorio, incluidas dependencias, nuevas versiones de azd o de la extensión de Foundry y cambios en la documentación. Estos trabajos necesitan acceso a la red para instalar paquetes, pero **no requieren una cuenta de Azure, una implementación de modelo, un PAT ni `.env`**.

| Comprobación | Reproducir localmente |
| --- | --- |
| Comportamiento de los ejemplos de Python y compatibilidad del SDK | Usa un **entorno virtual independiente** en la raíz del repositorio (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, que coincide con su entorno de ejecución)y `lesson-4-agentdeployment/chatkit-server` (3.12). En cada uno, ejecuta `python -m pip install -r requirements.txt`, `python -m pip check`y, luego, `python -m unittest discover -v -s tests`. |
| Contenedor de desarrollo | CI compila toda la `.devcontainer` configuración, incluidas sus características y `postCreateCommand`, y luego ejecuta `python -m pip check` y el conjunto de pruebas raíz como `vscode` en el entorno virtual del curso. Para reproducirlo, vuelve a compilar el contenedor de desarrollo en VS Code o Codespaces y ejecuta esas comprobaciones en su terminal. Las pruebas de contrato del repositorio también requieren que su versión de Python coincida con la matriz de CI del curso. |
| Contratos del repositorio | Parte del conjunto de pruebas raíz (`tests/test_repository_contracts.py`). Falla cuando una definición de azd apunta a un punto de entrada, Dockerfile o carpeta de proyecto inexistente, lee una variable no documentada o tiene un conjunto de pruebas que CI no ejecuta. También analiza el código fuente en busca de modelos retirados, clientes heredados e identificadores o secretos activos. |
| Interfaz de ChatKit | Desde `lesson-4-agentdeployment/chatkit-server/frontend`, ejecuta `npm ci` y `npm run build` con Node.js 22. |
| Empaquetado de la implementación | CI compila el Bicep opcional del registro, crea las imágenes de Docker del agente alojado de la lección 4 y del agente AKS de la lección 8 a partir de sus requisitos fijados, y comprueba `/readiness` en cada uno. Ejecuta `azd ai agent doctor --local-only` con un endpoint de prueba no enrutable en cada `azure.yaml` del curso (alojado, con un entorno de pruebas administrado y [alojado en AKS](./lesson-8-hosted-agents-on-aks/README.md) actualmente). Las solicitudes de incorporación de cambios usan versiones fijadas de azd y de la extensión (`.github/azd-extensions.txt`); la ejecución semanal también instala la versión más reciente con `azd ext install microsoft.foundry`. No implementa ningún agente. |
| Sintaxis del flujo de trabajo | CI ejecuta actionlint en el flujo de trabajo del curso y en las plantillas de implementación y evaluación de la lección 13. Para ejecutarlo localmente, usa `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Comandos de azd documentados | `python .github/scripts/check_azd_docs.py` comprueba los ejemplos de Markdown y los bloques de GitHub Actions `run:` y falla cuando un `azd` comando, subcomando o indicador no está disponible en la CLI instalada. Ejecútalo después de instalar las extensiones indicadas en `.github/azd-extensions.txt`; no requiere iniciar sesión. |
| Ciclo de vida de los modelos | En la ejecución semanal, `python .github/scripts/check_model_lifecycle.py` compara todos los modelos mencionados en el código fuente con [el calendario de retirada de Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Advierte 180 días antes de la retirada y falla 60 días antes. |
| Documentación y sintaxis | CI compila los archivos Python incluidos en el repositorio y comprueba las rutas locales, los anclajes y los enlaces públicos del Markdown de origen. Las traducciones generadas no se editan. |

**Qué requiere Azure:** las comprobaciones locales no pueden determinar si un modelo está disponible en tu región, si una identidad puede leer tus datos o si un agente ofrece una respuesta útil. Para hacer una prueba de humo de una implementación **existente** , ejecuta **Validación del curso de Foundry → Ejecutar flujo de trabajo** en `main`. Elige `hosted`, `prompt`, o `harness` y proporciona el nombre del agente correspondiente. La/comprobación del entorno de pruebas verifica el entorno de ejecución guardado, envía una solicitud a través de su endpoint de Responses asociado al agente, exige que el texto esté completo y no vacío, y elimina la conversación. La comprobación del agente alojado usa los [casos de prueba de humo de la lección 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Ningún trabajo implementa un agente.

Configura la variable del repositorio `FOUNDRY_PROJECT_ENDPOINT`y los secretos `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` y `AZURE_SUBSCRIPTION_ID` para una [identidad de GitHub federada con OIDC](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) con **acceso de usuario de Foundry** al proyecto de prueba. Las llamadas a modelos y herramientas pueden generar cargos. Usa [la lección 3](./lesson-3-agent-evals/README.md) para la evaluación de calidad; una prueba de humo satisfactoria no equivale a una puntuación de calidad.

## 🎒 Otros cursos

Nuestro equipo crea otros cursos! Echa un vistazo a:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j para principiantes](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js para principiantes](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain para principiantes](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agentes
[![AZD para principiantes](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA en el Edge para principiantes](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP para principiantes](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agentes de IA para principiantes](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serie de IA generativa
[![IA generativa para principiantes](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA generativa (.NET)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![IA generativa (Java)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![IA generativa (JavaScript)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Aprendizaje básico
[![Aprendizaje automático para principiantes](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![Ciencia de datos para principiantes](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![IA para principiantes](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Ciberseguridad para principiantes](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![Desarrollo web para principiantes](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![IoT para principiantes](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Desarrollo de XR para principiantes](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Serie Copilot
[![Copilot para programación en pareja con IA](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot para C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Aventura con Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Contribuciones

Este proyecto agradece las contribuciones y sugerencias. La mayoría de las contribuciones requieren que aceptes un
Acuerdo de licencia de colaborador (CLA) en el que declaras que tienes derecho a concedernos y que, de hecho, nos concedes
los derechos para usar tu contribución. Para obtener más información, visita <https://cla.opensource.microsoft.com>.

Cuando envíes una solicitud de incorporación de cambios, un bot de CLA determinará automáticamente si debes proporcionar
un CLA y marcará la solicitud de incorporación de cambios como corresponda (por ejemplo, con una comprobación de estado o un comentario). Solo tienes que seguir las instrucciones
que proporcione el bot. Solo tendrás que hacerlo una vez para todos los repositorios que usen nuestro CLA.

Este proyecto ha adoptado el [Código de conducta de código abierto de Microsoft](https://opensource.microsoft.com/codeofconduct/).
Para obtener más información, consulta las [preguntas frecuentes sobre el Código de conducta](https://opensource.microsoft.com/codeofconduct/faq/) o
ponte en contacto con [opencode@microsoft.com](mailto:opencode@microsoft.com) si tienes otras preguntas o comentarios.

## Marcas comerciales

Este proyecto puede contener marcas comerciales o logotipos de proyectos, productos o servicios. El uso autorizado de las marcas comerciales o los logotipos de Microsoft
está sujeto a las
[directrices de marcas comerciales y marca de Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
El uso de marcas comerciales o logotipos de Microsoft en versiones modificadas de este proyecto no debe causar confusión ni implicar el patrocinio de Microsoft.
Todo uso de marcas comerciales o logotipos de terceros está sujeto a las políticas de esos terceros.

## Obtener ayuda

Si tienes algún problema o preguntas sobre cómo crear aplicaciones de IA, únete a:

[Discord de Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

Si tienes comentarios sobre el producto o encuentras errores al crear aplicaciones, visita:

[![Foro para desarrolladores de Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->