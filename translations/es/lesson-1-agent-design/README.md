# Lección 1: Diseño de agentes de IA

En esta lección, diseñarás un asistente para la primera semana de trabajo de un desarrollador. Elegirás el tipo de agente, decidirás quién se encarga de dirigir las solicitudes entre especialistas y asociarás cada tarea de incorporación con las herramientas y los datos que necesita.

> **Antes de comenzar el curso.** Esta primera lección es conceptual: no hay código que ejecutar.
> A partir de la [Lección 2](../lesson-2-agent-development/README.md) necesitarás: acceso a **Azure
> mediante una suscripción** con acceso a **Microsoft Foundry**, un **`gpt-5.1` modelo desplegado**
> (`gpt-5-codex` para tareas de programación), **Python 3.12+**, y la **CLI de Azure**
> (`az login`). Consulta [Qué necesitas](../README.md#what-you-need) en el README del curso para ver la lista completa
> y los enlaces.

## ¿Qué son los agentes de IA?

![¿Qué son los agentes de IA?](../../../translated_images/es/what-are-ai-agents.47a544a1d03481ab.webp)

Un agente utiliza un modelo e instrucciones para decidir cómo realizar una tarea. Por ejemplo, cuando una persona recién contratada pregunta «¿Quién dirige mi equipo?», el agente de empleados debe buscar la respuesta, no adivinarla.

- **Modelo e instrucciones:** El modelo interpreta la solicitud; sus instrucciones explican su función y cuándo consultar el directorio.
- **Herramientas:** Una herramienta permite al agente hacer algo fuera del modelo, como buscar en un archivo o consultar una API para obtener incidencias abiertas.
- **Estado de la conversación:** El estado conserva el contexto entre turnos. Recordar información entre conversaciones independientes requiere un diseño explícito de almacenamiento y recuperación; no sucede automáticamente.

## Elección de un tipo de agente

Antes de elegir herramientas, decide qué parte del agente necesitas controlar. Microsoft describe los tipos de
agentes dentro de cada plataforma, por lo que un agente de prompts de Foundry y un agente declarativo de Microsoft 365
no son nombres intercambiables. Comienza con esta pregunta sobre producción: **¿quién se encarga de la orquestación
y del entorno de ejecución: Microsoft o tú?** La orquestación es la lógica que elige la siguiente llamada al modelo,
herramienta, especialista o paso de aprobación. El alojamiento administrado no implica necesariamente que Microsoft controle esa
lógica: un agente alojado ejecuta tu código en infraestructura administrada por Foundry.

### Comienza por la plataforma y el límite de responsabilidad

Utiliza esta descripción general para ajustar el grado de control a tu escenario de incorporación, en lugar de
elegir por defecto la opción más flexible.

| Plataforma y opción | Qué proporcionas | ¿Quién se encarga de la orquestación y la ejecución? | Elígela cuando |
|---|---|---|---|
| **Foundry Agent Service: agente de prompts** | Un modelo, instrucciones y herramientas compatibles, guardados como una configuración con versiones | Foundry ejecuta el agente y coordina su modelo y herramientas; lo invocas mediante la API Responses | Las instrucciones y las herramientas compatibles cubren la tarea, sin código de ejecución personalizado |
| **Foundry Agent Service: agente de prompts basado en voz** | La configuración del agente de voz | Foundry administra la orquestación; los clientes se conectan mediante Voice Live | Necesitas interacción hablada en tiempo real sin alojar la orquestación de voz |
| **Foundry Agent Service: agente alojado** | Tu código y framework, empaquetados como un contenedor | Tú controlas la lógica de la aplicación; Foundry proporciona el endpoint, la identidad, el escalado, las sesiones y la observabilidad | Necesitas orquestación, middleware, estado, ramificaciones, aprobaciones humanas o flujos multiagente personalizados |
| **Microsoft 365 Copilot: agente declarativo** | Instrucciones, conocimiento y acciones | Copilot proporciona su orquestador y sus modelos, sin alojamiento adicional del motor | Quieres ampliar Copilot dentro de su orquestación existente y los controles de Microsoft 365 |
| **Microsoft 365 Copilot: agente de motor personalizado** | Tus modelos y tu orquestación | Tú controlas el motor y organizas el alojamiento fuera de Microsoft 365 | Necesitas flujos de trabajo complejos o autónomos, o colaboración entre agentes |

Este curso utiliza **Microsoft Foundry**. Un agente alojado puede usar Microsoft Agent Framework,
LangGraph, OpenAI Agents SDK u otro framework; el contenedor es la unidad de implementación,
no un requisito para usar una biblioteca de orquestación concreta. La resiliencia de los agentes alojados
de larga duración pasó a estar disponible de forma general el **28 de octubre de 2026**. Esa disponibilidad no hace que todas las
aplicaciones sean resilientes automáticamente: incluye en tu diseño la recuperación y la gestión de acciones duplicadas.

Llamar directamente a la **API Responses** es otra opción cuando tu aplicación controla la
definición y no necesita un recurso de agente guardado. No confundas ese patrón con implementar un
agente de prompts con versiones o una aplicación alojada. Los flujos de trabajo declarativos de Foundry (versión preliminar) se retiraron
el **1 de diciembre de 2026**; para nuevos flujos de trabajo personalizados, utiliza orquestación basada en código con Microsoft
Agent Framework en un agente alojado.

### Considera el entorno de Microsoft Copilot como una opción de ejecución

El **entorno de Microsoft Copilot** proporciona un bucle de agente administrado por Microsoft. Elige los pasos a medida que
avanza el trabajo, llama a herramientas, aplica habilidades reutilizables, trabaja con archivos en un entorno aislado y
delega tareas delimitadas a subagentes integrados. No es un cuarto tipo de agente de Foundry.

En Foundry, el entorno entró en **versión preliminar pública el 28 de octubre de 2026**. Selecciónalo para un
**agente de prompts** que necesite trabajar en varios pasos con herramientas, habilidades, archivos o comandos sin que tu
equipo tenga que operar el bucle. El recurso sigue siendo un agente de prompts, invocado mediante su endpoint
específico de la API Responses. Sus capacidades incluyen herramientas de sistema de archivos, shell,
obtención de contenido web y subagentes, habilidades empaquetadas en carpetas `SKILL.md` y herramientas MCP compatibles. Cada conversación tiene un
espacio de trabajo aislado independiente.

> **Punto clave:** En Foundry, selecciona el entorno de Microsoft Copilot **(versión preliminar)** solo al
> crear el agente; no se admite cambiar un agente existente. Este entorno de ejecución tampoco
> admite modelos propios. Microsoft no recomienda la versión preliminar para cargas de trabajo de producción.

Compara los dos entornos de ejecución en el [laboratorio de agentes guardados](../lesson-2-agent-development/saved-agents/README.md):
primero pide una lista de comprobación a un agente de prompts predeterminado y luego pide al entorno que guarde una y la lea en el siguiente turno.

Copilot Studio también ofrece el entorno de Microsoft Copilot junto con su entorno estándar.
La creación en lenguaje natural **(versión preliminar)** sustituye la creación explícita de temas; las habilidades sustituyen
las herramientas de prompts y los hooks sustituyen los temas para el comportamiento del ciclo de vida. Incluye Code
Interpreter y memoria nativos **(versión preliminar)**, con facturación basada en el uso en **Copilot Credits**.
La actualización de Studio **(versión preliminar)** puede crear un nuevo agente del entorno a partir de un agente estándar; no
supongas que los límites de selección de Foundry se aplican de forma idéntica en todas las plataformas.

### Mantén separadas las decisiones de producción

Elige un bucle administrado por Microsoft cuando el comportamiento compatible sea suficiente. Elige un agente alojado
cuando necesites controlar el framework, la orquestación, el middleware, las dependencias o el modelo de procesos.
En ambos casos, revisa las identidades, los permisos de las herramientas, los límites de aprobación, el seguimiento y el costo antes
de la implementación. Un entorno de ejecución administrado no elimina la responsabilidad por lo que hacen tus herramientas.

Para los usuarios de Microsoft 365, los agentes declarativos heredan los controles de seguridad, cumplimiento e
IA responsable de Microsoft 365. Los agentes de motor personalizado te dan el control, pero las responsabilidades de seguridad
y cumplimiento de tu motor siguen siendo tuyas. Los agentes de Foundry también pueden publicarse en Microsoft
Teams y Microsoft 365 Copilot: el lugar donde los usuarios interactúan con un agente no determina quién controla su motor.

> **Punto clave:** ¿Quieres que Microsoft ejecute el bucle de decisiones? Elige un agente declarativo o un agente de
> prompts de Foundry; considera el entorno de Copilot **(versión preliminar)** en Foundry solo después de aceptar sus
> condiciones de versión preliminar. ¿Necesitas controlar ese bucle? Elige un agente de motor personalizado o un agente alojado de Foundry.

### Por qué este curso utiliza un agente alojado

Tu Developer Onboarding Agent abarca las funciones de **búsqueda de empleados**, **recomendación de tareas** y
**asistencia de código** Microsoft Agent Framework te permite controlar su enrutamiento,
las transferencias y la orquestación multiagente en lugar de depender de un bucle administrado fijo. **Por eso,
la Lección 4 implementa un agente alojado.** Esa implementación comienza deliberadamente con un solo agente
que utiliza herramientas para cubrir la búsqueda de empleados, el aprendizaje y la programación, no con el flujo completo de especialistas; las Lecciones 2 y 3
enseñan las transferencias y la Lección 7 añade agentes conectados en red. Un agente alojado mantiene abierta esa vía hacia la
orquestación personalizada sin exigir que administres la infraestructura de alojamiento.

## Nuestro caso de uso de agentes de IA

![¿Qué estamos creando?](../../../translated_images/es/what-are-we-building.1ff3b9a752eb8570.webp)

¡En este curso, vamos a crear una aplicación de agentes de IA que ayudará a los nuevos desarrolladores a incorporarse a nuestro equipo de desarrollo de agentes de IA!

Antes de comenzar cualquier trabajo de desarrollo, el primer paso para crear una aplicación de agentes de IA exitosa es definir escenarios claros sobre cómo esperamos que los usuarios trabajen con nuestros agentes de IA.

Para esta aplicación, trabajaremos con estos escenarios:

**Escenario 1**:  Una persona recién contratada se incorpora a nuestra organización y quiere saber más sobre su nuevo equipo y cómo ponerse en contacto con sus integrantes.

**Escenario 2:** Una persona recién contratada quiere saber cuál sería la mejor tarea para empezar a trabajar.

**Escenario 3:** Una persona recién contratada quiere reunir recursos de aprendizaje y ejemplos de código que le ayuden a comenzar a completar esta tarea.

## Identificación de las herramientas y los servicios

Ahora que hemos creado estos escenarios, el siguiente paso es asociarlos con las herramientas y los servicios que nuestros agentes de IA necesitarán para completar estas tareas.

Este proceso pertenece a la categoría de ingeniería de contexto, ya que nos centraremos en garantizar que nuestros agentes de IA tengan el contexto adecuado en el momento adecuado para completar las tareas.

Hagámoslo escenario por escenario y apliquemos un buen diseño de agentes enumerando las tareas, las herramientas y los resultados deseados de cada agente.

![Diseño de agentes](../../../translated_images/es/agent-design.07edb7ae37f47803.webp)

### Escenario 1: agente de búsqueda de empleados

**Tarea** - Responder preguntas sobre los empleados de la organización, como la fecha de incorporación, el equipo actual, la ubicación y el último puesto.

**Herramientas** - Almacén de datos con la lista actual de empleados y el organigrama

**Resultados** - Poder recuperar información del almacén de datos para responder preguntas generales sobre la organización y preguntas específicas sobre los empleados.

### Escenario 2: agente de recomendación de tareas

**Tarea** - Proponer de una a tres incidencias en las que la persona recién contratada pueda trabajar, según su experiencia como desarrolladora.

**Herramientas** - GitHub MCP Server para obtener incidencias abiertas y crear un perfil del desarrollador

**Resultados** - Relacionar los commits recientes visibles de un desarrollador con las incidencias abiertas de un repositorio que indique. Si el historial disponible es demasiado breve para hacer una recomendación, explicar qué falta.

### Escenario 3: agente asistente de código

**Tarea** - Investigar y proporcionar recursos y generar fragmentos de código para ayudar a la persona, basándose en las incidencias abiertas recomendadas por el agente de recomendación de tareas.

**Herramientas** - Microsoft Learn MCP para buscar recursos; un modelo de programación para generar fragmentos de código personalizados.

**Resultados** - Si solicitas ayuda adicional de programación, el flujo de trabajo utiliza Microsoft Learn MCP para
buscar recursos y luego transfiere la tarea al agente de programación para generar fragmentos con explicaciones.
El ejemplo de programación incluido genera código con el modelo; no ejecuta ese código en Code
Interpreter.

## Diseño de la arquitectura de nuestra aplicación de agentes

Ahora que hemos definido cada uno de nuestros agentes, creemos un diagrama de arquitectura que nos ayude a comprender cómo trabajarán juntos y por separado según la tarea:

![Arquitectura de agentes](../../../translated_images/es/agent-architecture.4fd5efa371e77a3c.webp)

En la Lección 2, el recomendador de tareas de GitHub se ejecuta por separado. Copia una incidencia recomendada en el flujo de incorporación si necesitas ayuda para investigarla o programarla. El propio flujo dirige las solicitudes entre los especialistas en empleados, aprendizaje y programación.

## Próximos pasos

¡Ahora que hemos diseñado cada agente y nuestro sistema de agentes, pasemos a la siguiente lección, donde desarrollaremos cada uno de estos agentes!

## Recursos

- [Introducción a Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [Agentes de prompts en Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/prompt-agents)
- [Usar el entorno de Microsoft Copilot con agentes de prompts (versión preliminar)](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/use-tools-skills-copilot-harness)
- [Anuncio del entorno de Microsoft Copilot y resiliencia de agentes alojados](https://devblogs.microsoft.com/foundry/microsoft-copilot-harness-in-foundry/)
- [Agentes impulsados por el entorno de Microsoft Copilot en Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview)
- [Comparación de agentes declarativos y de motor personalizado para Microsoft 365 Copilot](https://learn.microsoft.com/en-us/plugins/agents-overview)
- [Integración de Microsoft Agent Framework con Foundry Agent Service](https://learn.microsoft.com/en-us/agent-framework/integrations/by-component/agent-services/foundry)
- [Retirada y migración de flujos de trabajo declarativos de Foundry](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/workflow#migration-guide)
- [Resiliencia para agentes alojados de larga duración](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience)

---

**Siguiente:** [Lección 2: Desarrollo de agentes](../lesson-2-agent-development/README.md)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->