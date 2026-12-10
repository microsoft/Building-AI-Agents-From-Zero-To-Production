# Creación de agentes de IA desde cero hasta producción

![Creación de agentes de IA desde cero hasta producción](../../translated_images/es/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Compatibilidad con varios idiomas

#### Traducciones mantenidas con [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Árabe](../ar/README.md) | [Bengalí](../bn/README.md) | [Búlgaro](../bg/README.md) | [Birmano (Myanmar)](../my/README.md) | [Chino (Simplificado)](../zh-CN/README.md) | [Chino (Tradicional, Hong Kong)](../zh-HK/README.md) | [Chino (Tradicional, Macao)](../zh-MO/README.md) | [Chino (Tradicional, Taiwán)](../zh-TW/README.md) | [Croata](../hr/README.md) | [Checo](../cs/README.md) | [Danés](../da/README.md) | [Neerlandés](../nl/README.md) | [Estonio](../et/README.md) | [Finés](../fi/README.md) | [Francés](../fr/README.md) | [Alemán](../de/README.md) | [Griego](../el/README.md) | [Hebreo](../he/README.md) | [Hindi](../hi/README.md) | [Húngaro](../hu/README.md) | [Indonesio](../id/README.md) | [Italiano](../it/README.md) | [Japonés](../ja/README.md) | [Canarés](../kn/README.md) | [Jemer](../km/README.md) | [Coreano](../ko/README.md) | [Lituano](../lt/README.md) | [Malayo](../ms/README.md) | [Malayalam](../ml/README.md) | [Maratí](../mr/README.md) | [Nepalí](../ne/README.md) | [Pidgin nigeriano](../pcm/README.md) | [Noruego](../no/README.md) | [Persa (Farsi)](../fa/README.md) | [Polaco](../pl/README.md) | [Portugués (Brasil)](../pt-BR/README.md) | [Portugués (Portugal)](../pt-PT/README.md) | [Punyabí (Gurmují)](../pa/README.md) | [Rumano](../ro/README.md) | [Ruso](../ru/README.md) | [Serbio (Cirílico)](../sr/README.md) | [Eslovaco](../sk/README.md) | [Esloveno](../sl/README.md) | [Español](./README.md) | [Suajili](../sw/README.md) | [Sueco](../sv/README.md) | [Tagalo (Filipino)](../tl/README.md) | [Tamil](../ta/README.md) | [Telugu](../te/README.md) | [Tailandés](../th/README.md) | [Turco](../tr/README.md) | [Ucraniano](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamita](../vi/README.md)

> **Prefieres clonar el repositorio localmente?**
>
> Este repositorio incluye traducciones a más de 50 idiomas, lo que aumenta considerablemente el tamaño de la descarga. Para clonar sin las traducciones, usa una extracción dispersa:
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
> Así tendrás todo lo necesario para completar el curso y la descarga será mucho más rápida.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Un curso que enseña los fundamentos del ciclo de vida del desarrollo de agentes de IA

[![Licencia de GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/blob/master/LICENSE?WT.mc_id=academic-105485-koreyst)
[![Colaboradores de GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problemas de GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Solicitudes de incorporación de cambios de GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Se aceptan solicitudes de incorporación de cambios](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[![Discord de Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

## 🌱 Primeros pasos

Este curso incluye lecciones sobre los fundamentos de la creación y la implementación de agentes de IA.

Cada lección se basa en la anterior, por lo que recomendamos empezar por el principio y avanzar hasta el final.

Si quieres explorar más temas sobre agentes de IA, puedes consultar el [Curso de agentes de IA para principiantes](https://aka.ms/ai-agents-beginners).

### Conoce a otros estudiantes y resuelve tus dudas

Si te atascas o tienes preguntas sobre la creación de agentes de IA, únete al canal dedicado de Discord en [Discord de Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### Requisitos

Cada lección tiene su propio ejemplo de código que puedes ejecutar localmente. Puedes [crear una bifurcación de este repositorio](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) para crear tu propia copia.

Este curso utiliza actualmente lo siguiente:

- [Microsoft Agent Framework (MAF)](https://aka.ms/ai-agents-beginners/agent-framework)
- [Microsoft Foundry](https://azure.microsoft.com/products/ai-foundry) — un proyecto con un modelo implementado de **la serie GPT-5** modelo (por ejemplo `gpt-5.1`). No **uses** los modelos GPT-4o retirados / ni los modelos GPT-4.1.
- [Azure OpenAI Service](https://azure.microsoft.com/products/ai-foundry/models/openai)
- [Azure CLI](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — inicia sesión con `az login` antes de ejecutar cualquier ejemplo
- **Python 3.12 o posterior**

Asegúrate de tener acceso a estos servicios antes de empezar.

> **💰 Costos y limpieza.** Las lecciones prácticas crean recursos reales de Azure: un proyecto de Microsoft Foundry,
> una implementación de modelo, un almacén vectorial y (en las lecciones 4–6) agentes alojados y cajas de herramientas.
> Estos pueden generar costos mientras existan. Cuando termines una lección o el curso, elimina los
> recursos que ya no necesites. Lo más sencillo es poner todo en un grupo de recursos dedicado
> y eliminar el grupo entero cuando hayas terminado:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> También puedes eliminar agentes, almacenes vectoriales y cajas de herramientas individuales desde el portal de Foundry.

> **Nota sobre los modelos.** Este curso ofrece todos los modelos a través de **Microsoft Foundry**. No **utiliza**
> los *GitHub Models*, que dejará de estar disponible el **30 de julio de 2026** — Microsoft Foundry es la
> ruta oficial de migración. Si tienes código antiguo que llama a GitHub Models, dirígelo a una implementación de modelo de Foundry
> en su lugar.

Próximamente habrá más opciones de alojamiento de modelos y servicios. 

## 🗃️ Lecciones

| **Lección**         | **Descripción**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Diseño de agentes](./lesson-1-agent-design/README.md)       | Introducción al caso de uso del agente «Incorporación de desarrolladores» y a cómo diseñar agentes eficaces  |
| [Desarrollo de agentes](./lesson-2-agent-development/README.md)  | Con Microsoft Agent Framework (MAF), crea un conjunto de agentes especializados para ayudar a los nuevos desarrolladores a incorporarse.       |
| [Evaluación de agentes](./lesson-3-agent-evals/README.md)  | Con Microsoft Foundry, descubre el rendimiento de nuestros agentes de IA y cómo mejorarlo. |
| [Implementación de agentes](./lesson-4-agentdeployment/README.md)   | Con agentes alojados en Microsoft Foundry y OpenAI ChatKit, descubre cómo implementar un agente de IA en producción.       |
| [Agentes alojados en producción](./lesson-5-hosted-agents-production/README.md)   | Lleva un agente alojado a producción empresarial: agentes alojados frente a hosts de capacidades, almacenamiento propio, memoria y gobernanza.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Define herramientas una sola vez y adminístralas de forma centralizada: crea una caja de herramientas, úsala desde un agente a través de un único punto de conexión MCP y controla de forma segura las versiones de las herramientas.       |
| [Multagente y A2A](./lesson-7-multi-agent-a2a/README.md)   | Combina agentes como servicios en red: expón un agente mediante el protocolo abierto Agent-to-Agent (A2A) y utiliza un agente remoto como par.       |


## 🎒 Otros cursos

Nuestro equipo ofrece otros cursos! Échales un vistazo:

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain
[![LangChain4j para principiantes](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain.js para principiantes](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![LangChain para principiantes](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Azure / Edge / MCP / Agentes
[![AZD para principiantes](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![IA de Edge para principiantes](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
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
[![Programación en pareja con IA y Copilot](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![Copilot para C#/.NET](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Aventura de Copilot](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Colaborar

Este proyecto agradece las contribuciones y sugerencias. Para la mayoría de las contribuciones, debes aceptar un
Acuerdo de licencia de contribuidor (CLA) en el que declaras que tienes derecho a otorgarnos, y que efectivamente nos otorgas,
los derechos para usar tu contribución. Para obtener más información, visita <https://cla.opensource.microsoft.com>.

Cuando envíes una solicitud de incorporación de cambios, un bot de CLA determinará automáticamente si debes proporcionar
un CLA y actualizará la solicitud de incorporación de cambios como corresponda (por ejemplo, con una comprobación de estado o un comentario). Solo tienes que seguir las instrucciones
que te proporcione el bot. Solo tendrás que hacerlo una vez para todos los repositorios que utilicen nuestro CLA.

Este proyecto ha adoptado el [Código de conducta de código abierto de Microsoft](https://opensource.microsoft.com/codeofconduct/).
Para obtener más información, consulta las [preguntas frecuentes sobre el Código de conducta](https://opensource.microsoft.com/codeofconduct/faq/) o
ponte en contacto con [opencode@microsoft.com](mailto:opencode@microsoft.com) si tienes otras preguntas o comentarios.

## Marcas comerciales

Este proyecto puede contener marcas comerciales o logotipos de proyectos, productos o servicios. El uso autorizado de las marcas comerciales o los logotipos de Microsoft
está sujeto a las
[Directrices de marcas comerciales y marca de Microsoft](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
El uso de marcas comerciales o logotipos de Microsoft en versiones modificadas de este proyecto no debe causar confusión ni insinuar que Microsoft lo patrocina.
Todo uso de marcas comerciales o logotipos de terceros está sujeto a las políticas de esos terceros.

## Obtener ayuda

Si te atascas o tienes alguna pregunta sobre cómo crear aplicaciones de IA, únete a:

[![Discord de Microsoft Foundry](https://dcbadge.limes.pink/api/server/nTYy5BXMWG)](https://discord.gg/Kuaw3ktsu6)

Si tienes comentarios sobre el producto o encuentras errores mientras desarrollas, visita:

[![Foro para desarrolladores de Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->