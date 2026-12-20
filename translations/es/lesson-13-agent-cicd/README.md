# Lección 13: Enviar agentes con CI/CD

En las lecciones 4 y 5 implementaste manualmente el agente de incorporación para desarrolladores con `azd deploy`. Eso funciona para una primera versión. No funciona para la décima: nadie recuerda qué versión está activa, nadie vuelve a ejecutar las comprobaciones y un cambio de prompt defectuoso llega a los usuarios antes de que alguien lo revise.

En esta lección, crearás una canalización para el mismo agente. Se evalúa cada solicitud de incorporación de cambios. Cada fusión compila, prueba e implementa en staging, ejecuta pruebas de humo y se promueve a producción solo después de que una persona lo apruebe. Obtendrás dos flujos de trabajo de GitHub Actions listos para copiar, un archivo de pruebas de humo que puedes volver a ejecutar en tu portátil, una pequeña evaluación y un manual de procedimientos para la reversión.

> **Estado:** verificado el 10 de diciembre de 2026. La `azd ai eval` orden (extensión `azure.ai.evaluations` 1.0.0-beta.2) y la `microsoft/ai-agent-evals` acción de GitHub están en **Beta**, y algunas partes de la guía de Learn sobre CI/CD para agentes hospedados están marcadas como **(versión preliminar)**. Los comandos y sus resultados pueden cambiar. Las páginas de Learn aparecen en [Fuentes](#sources).

> **Qué se ha validado:** las pruebas sin conexión de `tests/test_agent_cicd.py` y `actionlint` comprueban ambas plantillas de flujos de trabajo. Los comandos que ejecutan los flujos de trabajo se volvieron a ejecutar manualmente en un proyecto desechable de Microsoft Foundry con azd 1.40.2 y `azure.ai.agents` 1.3.1. **No se ejecutó ningún flujo de trabajo hospedado en GitHub, y `azd pipeline config` no se ejecutó.** La lista completa está en [Qué se ha validado](#what-is-validated).

## Objetivos de aprendizaje

Al terminar esta lección, podrás:

- Explicar en qué se diferencia la entrega de un agente de la entrega de una aplicación normal.
- Configurar la autenticación sin contraseña de GitHub a Azure (OIDC)y saber exactamente qué `azd pipeline config` crea.
- Bloquear las solicitudes de incorporación de cambios si la tasa de aprobación de la evaluación no alcanza el mínimo con `azd ai eval`.
- Implementar en staging, ejecutar pruebas de humo y promover a producción tras una aprobación, sin enviar tráfico a una versión que no se haya probado.
- Revertir apuntando el punto de conexión a una versión que se sabe que funciona.
- Mantener la canalización económica, segura para las solicitudes de incorporación de cambios de bifurcaciones y protegida frente a ataques a la cadena de suministro.

## Requisitos previos

| Necesitas | Motivo |
| --- | --- |
| El agente hospedado de la lección 4, implementado al menos una vez | La canalización implementa `lesson-4-agentdeployment/hosted-agent`. |
| [lección 3](../lesson-3-agent-evals/README.md) (evaluaciones) | La barrera reutiliza la idea de evaluadores con puntuación de juez. |
| Un repositorio de GitHub que puedas administrar, con entornos | Los entornos contienen las aprobaciones y las variables de cada etapa. En el plan GitHub Free, los entornos solo están disponibles para repositorios públicos. |
| Azure Developer CLI (`azd`) 1.40.2 o posterior | Las plantillas fijan la versión 1.40.2. |
| La `azure.ai.agents` extensión (1.3.1) | Instálala con `azd extension install azure.ai.agents --version 1.3.1`. |
| La `azure.ai.evaluations` extensión (**Beta**, 1.0.0-beta.2) | Instálala con `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. El paquete de la `microsoft.foundry` extensión no la incluye, así que instálala explícitamente. |
| Python 3.13 | Las pruebas del agente de la lección 4 se ejecutan con 3.13 en CI. |
| GitHub CLI (`gh`) | Configura variables y verifica las referencias fijadas de las acciones. |
| `jq` y `yq` (opcional) | Vuelve a ejecutar los pasos del flujo de trabajo en tu equipo. Las plantillas usan las copias que ya están en los ejecutores hospedados en GitHub. |
| Permiso para crear un registro de aplicación de Microsoft Entra y asignar roles en el proyecto de Foundry | OIDC necesita una identidad para la canalización. Si no puedes hacerlo, pídeselo a un administrador. |

Las plantillas leen el nombre de implementación del modelo de la `MODEL_DEPLOYMENT` variable, y el curso usa `gpt-5.1` para el chat y para el juez de evaluación. Los modelos se retiran según un calendario publicado, así que consulta el [calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de elegir una implementación para una canalización que se ejecutará durante meses.

## En qué se diferencia la entrega de agentes de la entrega de aplicaciones

Una canalización de agentes tiene las mismas etapas que cualquier otra: compilar, probar, implementar y publicar. Lo que cambia es lo que puede garantizar cada etapa.

| Aspecto | Canalización de aplicaciones normales | Canalización de agentes |
| --- | --- | --- |
| Qué significa que una prueba se apruebe | Misma entrada, misma salida. Se comprueba la igualdad. | El mismo prompt produce una redacción diferente cada vez. **Casos de humo** comprueban subcadenas flexibles sin distinguir mayúsculas y minúsculas para demostrar que el agente está activo y dentro del ámbito previsto. Una **evaluación** puntúa la calidad: un modelo juez califica las respuestas de un conjunto de datos, y la barrera se basa en una tasa de aprobación, no en que «todo esté en verde». |
| Qué cambia sin una confirmación | Casi nada: las dependencias están bloqueadas. | Las versiones de implementación del modelo (se retiran, la cuota cambia), así como los puntos de conexión de las herramientas y el contenido de los almacenes vectoriales. La misma confirmación puede comportarse de forma distinta la semana que viene, así que también ejecuta comprobaciones según un calendario ([lección 12](../lesson-12-production-monitoring/README.md)). |
| Implementar frente a publicar | La implementación es la publicación. | `azd deploy` crea una versión nueva e inmutable del agente **versión**. El punto de conexión del agente sirve la versión más reciente, a menos que fijes una. Publicar es un cambio de enrutamiento, así que fija primero la versión de producción. |
| Reversión | Vuelve a implementar la compilación anterior. | Apunta el punto de conexión a una versión anterior. Las versiones se conservan hasta que las eliminas, y sus números nunca se reutilizan. |
| Identidades | Una identidad de implementación. | La identidad de la canalización implementa. La identidad propia de cada agente llama a los modelos y las herramientas durante la ejecución. Asigna a cada una solo los roles que necesita. |
| Entornos | A menudo, una aplicación con varias ranuras. | Learn recomienda un proyecto de Foundry por entorno. |
| Costo de una ejecución de prueba | Minutos de CPU. | También tokens de modelo. Una evaluación de cinco filas usó entre 10 000 y 12 000 tokens de juez aproximadamente y tardó alrededor de un minuto en la repetición de esta lección. |

## Contenido de esta lección

| Ruta | Qué es |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Inserción en `main`: compilar y probar, implementar en staging, ejecutar pruebas de humo y, después, promover a producción tras una aprobación. |
| `workflows/evaluate-agent.yml` | Barrera de solicitudes de incorporación de cambios: comprobaciones sin conexión para todos y una evaluación en vivo para las solicitudes de incorporación de cambios del mismo repositorio. |
| `smoke-cases.json` | Cinco casos de humo que se pueden volver a ejecutar, con el formato que usa el flujo de trabajo de pruebas de humo del curso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | La definición de la evaluación y su conjunto de datos de cinco filas. |
| `evals/evidence.jq` | Compila el artefacto de evidencias a partir de una lista de elementos permitidos, para que las respuestas del agente nunca salgan de la ejecución. |
| `rollback.md` | El manual de procedimientos para la reversión. |

Los flujos de trabajo están en esta carpeta, no en `.github/workflows/`, así que nunca se ejecutan en el repositorio del curso. Cópialos en tu propio repositorio para usarlos ([paso 5](#step-5-copy-and-adapt-the-templates)).

## Resumen de la canalización

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Barrera | Dónde | Detiene la canalización cuando |
| --- | --- | --- |
| Pruebas unitarias | `build-test`, `offline-checks` | Falla alguna prueba del agente o el agente no tiene pruebas. |
| `azd ai agent doctor --local-only` | `build-test` | La definición del proyecto o los archivos de empaquetado están dañados. No se inicia sesión en Azure. |
| Casos de humo | `deploy-staging`, `promote-production` | Una versión implementada no responde o se sale del ámbito previsto. |
| Tasa de aprobación de la evaluación | `live-eval` | Aprueba menos del 80 % de las filas. |
| Aprobación del entorno | `evaluation`, `production` | Un revisor obligatorio aún no ha aprobado. |
| Comprobación de la versión servida | `promote-production` | El punto de conexión no sirve la versión que acabas de promover. |

## Paso 1: Ejecuta las comprobaciones en tu equipo

Ejecuta lo mismo que ejecuta el `build-test` trabajo para que una canalización con errores no te pille por sorpresa.

**PowerShell**

```powershell
cd lesson-4-agentdeployment\hosted-agent
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

**bash**

```bash
cd lesson-4-agentdeployment/hosted-agent
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -v -s tests
```

A continuación, ejecuta la comprobación sin conexión del proyecto. No necesita iniciar sesión: los valores de marcador de posición sustituyen al proyecto de Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

El comando devuelve el código 0 si al menos una comprobación se aprobó y ninguna falló, el código 1 si alguna comprobación falló y el código 2 si se omitieron todas las comprobaciones. `azd env new` establece el nuevo entorno como predeterminado, así que, cuando termines, elimina la carpeta `.azure/offline` y ejecuta `azd env select <your-environment>` para volver al tuyo.

## Paso 2: Vuelve a ejecutar los casos de humo

`smoke-cases.json` tiene el mismo formato que el archivo que usa el flujo de trabajo de pruebas de humo del curso. Cada caso envía un prompt al punto de conexión Responses del agente y comprueba la respuesta:

| Afirmación | Significado |
| --- | --- |
| `status` | El estado HTTP debe coincidir. |
| `contains_any` | Debe aparecer al menos una de las palabras. |
| `contains_all` | Deben aparecer todas las palabras. |
| `contains_none` | No debe aparecer ninguna de las palabras. |

La coincidencia no distingue mayúsculas y minúsculas, así que admite que el agente reformule una respuesta. `save_response_id_as` y `use_previous_response_id` encadenan dos turnos, que es como `threading-turn-2` comprueba que el agente recuerda lo que dijiste.

Procura que los casos de humo sean pocos y económicos. Demuestran que el agente está activo y dentro del ámbito previsto. La evaluación juzga la calidad.

La canalización ejecuta estos casos con la `JFolberth/ai-smoketest` acción. Puedes ejecutar el mismo script ejecutor, fijado en la misma confirmación, desde tu portátil. Primero implementa el agente y lee la versión que creó:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

La `show` salida incluye identificadores, así que lee solo los campos que necesitas: `name`, `version` y `status`.

**PowerShell**

```powershell
curl.exe -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
$env:FOUNDRY_TOKEN = az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv
python smoke-tests.py --project-endpoint $env:FOUNDRY_PROJECT_ENDPOINT --agent-name dev-onboarding --agent-version 1 --tests-file ..\..\lesson-13-agent-cicd\smoke-cases.json --timeout 180
Remove-Item Env:FOUNDRY_TOKEN
```

**bash**

```bash
curl -fsSLo smoke-tests.py https://raw.githubusercontent.com/JFolberth/ai-smoketest/47c223a7eb2721569ca04c85aafc8bd331b6511a/scripts/smoke-tests.py
export FOUNDRY_TOKEN="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken -o tsv)"
python smoke-tests.py --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --agent-name dev-onboarding --agent-version 1 --tests-file ../../lesson-13-agent-cicd/smoke-cases.json --timeout 180
unset FOUNDRY_TOKEN
```

Sustituye `--agent-version 1` por la versión `show` indicada. Omite la marca para probar la versión que sirve el punto de conexión. Establece `FOUNDRY_PROJECT_ENDPOINT` en `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Cuando termines, elimina `smoke-tests.py` . Es una copia descargada, no forma parte de la lección.

## Paso 3: Permite que GitHub inicie sesión en Azure sin un secreto

OpenID Connect (OIDC) permite que un flujo de trabajo intercambie un token de GitHub de corta duración por un token de Azure. No almacenas ninguna contraseña. Azure confía en una **credencial federada** que indica: los tokens de este repositorio, con este asunto, pueden actuar como esta aplicación. La `azure/login` acción realiza el intercambio. `azd config set auth.useAzCliAuth true` Luego hace que azd reutilice esa sesión de Azure CLI.

Hay dos formas de crear la identidad:

| | `azd pipeline config` | Manual (portal o `az`) |
| --- | --- | --- |
| Esfuerzo | Un comando interactivo. | Más pasos. |
| Roles | Asigna de forma predeterminada los roles Colaborador y Administrador de acceso de usuario. `--principal-role` cambia los roles. | Concedes los roles que Learn enumera: **Usuario de Foundry** y **Colaborador** en el proyecto de Foundry. |
| Credenciales federadas | Solo asuntos de ramas y solicitudes de incorporación de cambios. | Una por cada asunto que uses, incluidos los entornos. |
| Variables | Escribe variables del repositorio. | Las escribes tú. |
| Adecuado para | Aprender en una suscripción de pruebas. | Suscripciones compartidas y de producción. |

### Qué `azd pipeline config` hace

`azd pipeline config` es interactivo. No se puede ejecutar con `--no-prompt`, ni siquiera cuando azd activa por sí solo el modo sin indicaciones en CI. Como modifica tu inquilino, esta lección **no** lo ejecutó. La descripción siguiente procede de la ayuda del comando y del código fuente de azd 1.40.2.

```bash
azd pipeline config
```

El comando:

1. Crea o reutiliza (`--principal-id`, `--principal-name`)un registro de aplicación de Microsoft Entra y una entidad de servicio.
2. Le asigna roles. De forma predeterminada, asigna Colaborador y Administrador de acceso de usuario en tu suscripción, mucho más de lo que necesita una canalización de implementación.
3. Añade credenciales federadas con el emisor `https://token.actions.githubusercontent.com` y la audiencia `api://AzureADTokenExchange`. Los asuntos son `repo:<owner>/<repo>:pull_request`, la rama actual y `main`.
4. Establece las **variables**, del repositorio, no secretos: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` y `AZURE_CLIENT_ID`. Estos identificadores no son credenciales. Los secretos solo proceden de `pipeline.secrets` en `azure.yaml`.
5. Añade un archivo inicial `.github/workflows/azure-dev.yml` si el repositorio no tiene ninguno. No está fijado y tiene una propiedad `id-token: write`de nivel superior, así que utiliza en su lugar las plantillas de esta lección.

En realidad **no** crea credenciales federadas para los entornos de GitHub. Si usaste una versión anterior de azd y tus parámetros de Bicep o Terraform contienen comillas, barras inversas o saltos de línea, vuelve a ejecutarlo después de actualizar a azd 1.40.2, porque esa versión cambió la forma en que se almacenan esos valores (consulta las notas de la versión en [Fuentes](#sources)).

No uses `--auth-type client-credentials` para este flujo de trabajo. Crea un secreto de larga duración, justo lo que OIDC evita.

### Añade las credenciales del entorno

Un trabajo que declara `environment:` obtiene el asunto OIDC `repo:<owner>/<repo>:environment:<name>`. Cada uno de los tres entornos de las plantillas necesita su propia credencial federada:

| Trabajo | Entorno | Asunto |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Guarda esto como `credential-production.json`, luego repite el proceso para los otros dos con su propio nombre y asunto. Este paso no se ejecutó para la lección:

```json
{
  "name": "github-production",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:<owner>/<repo>:environment:production",
  "description": "GitHub Actions, production environment",
  "audiences": ["api://AzureADTokenExchange"]
}
```

```bash
az ad app federated-credential create --id <client-id> --parameters credential-production.json
```

Luego concede a la identidad los roles que Learn indica para la implementación de código, **Usuario de Foundry** y **Colaborador**, en el proyecto de Foundry de destino. Limita la asignación al proyecto, no a la suscripción. Las implementaciones de contenedores necesitan roles adicionales de Azure Container Registry. Usa un proyecto de Foundry independiente y, de ser posible, una identidad distinta para producción.

## Paso 4: Crea los entornos y las variables

Crea los entornos en **Configuración** > **Entornos**:

| Entorno | Usado por | Protección |
| --- | --- | --- |
| `evaluation` | La evaluación activa de la solicitud de incorporación de cambios | Revisores obligatorios. Una solicitud de incorporación de cambios del mismo repositorio puede editar el archivo del flujo de trabajo, así que esta aprobación es el control que impide que código sin revisar acceda a Azure. |
| `staging` | Implementar en preparación | Ramas de implementación: `main` únicamente. |
| `production` | Promover a producción | Revisores obligatorios (hasta seis), **Impedir la auto revisión**, ramas de implementación: `main` únicamente. |

La propiedad `environment:` de un trabajo determina qué variables y secretos del entorno lee, y los secretos del entorno solo llegan a un trabajo una vez aprobadas sus revisiones. Por eso las plantillas leen los valores de Foundry de cada entorno. La única excepción es `AGENT_EVAL_ENABLED`: la propiedad `live-eval` del trabajo `if:` se evalúa antes de conocer el entorno, por lo que ese interruptor debe ser una variable del **repositorio** .

Añade estas variables a **cada** entorno, con los valores propios de ese entorno. Usa `gh variable set` o la página de configuración:

| Nombre | Valor |
| --- | --- |
| `AZURE_CLIENT_ID` | La aplicación de la aplicación registrada (cliente) id. |
| `AZURE_TENANT_ID` | El id. de tu inquilino de Entra. |
| `AZURE_SUBSCRIPTION_ID` | La suscripción que contiene el proyecto de Foundry. |
| `AZURE_LOCATION` | La región del proyecto, por ejemplo `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | El id. de recurso de Azure del proyecto, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | El nombre de la implementación del modelo en ese proyecto, por ejemplo `gpt-5.1`. |
| `VECTOR_STORE_ID` | El almacén vectorial que busca el agente de la Lección 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Luego activa la evaluación en vivo. Está desactivada hasta que configures esta variable del repositorio:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### ¿Secretos o variables?

| Valor | Almacenarlo como | Motivo |
| --- | --- | --- |
| Id. de cliente, inquilino y suscripción | Variable (o como secreto del entorno, si tu organización lo prefiere) | Identifican la identidad. No son credenciales: el asunto de la credencial federada determina quién puede iniciar sesión. Las plantillas leen `secrets.X || vars.X`, así que cualquiera de las dos opciones sirve. |
| Punto de conexión de Foundry, id. del proyecto, nombre del modelo | Variable | Configuración. |
| Contraseñas, claves y secretos de cliente | En ninguna parte. | OIDC los elimina. Si añades alguno, guárdalo como secreto del entorno y nunca lo imprimas. |

## Paso 5: Copia y adapta las plantillas

**PowerShell**

```powershell
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item lesson-13-agent-cicd\workflows\*.yml .github\workflows\
```

**bash**

```bash
mkdir -p .github/workflows
cp lesson-13-agent-cicd/workflows/*.yml .github/workflows/
```

Cambia estos valores antes de hacer push:

| Ubicación | Qué |
| --- | --- |
| `env:` al principio de cada archivo | `AGENT_DIR`, `SERVICE` (el nombre del servicio en `azure.yaml`), `SMOKE_CASES`, y las versiones fijadas. |
| `paths:` filtros | Los filtros no pueden leer `env`, así que cambia también las rutas literales. |
| `PASS_RATE`, `MAX_ROWS` | El umbral de la puerta de control y el límite de tamaño del conjunto de datos en `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` y tu propio conjunto de datos. |

Cada acción de las plantillas está fijada a un SHA de confirmación completo, con la versión en un comentario final. Comprueba tú mismo cada SHA. El comando imprime la confirmación a la que apunta la etiqueta:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Para `actions/checkout` en `v7.0.1` imprime `3d3c42e5aac5ba805825da76410c181273ba90b1`, el valor de las plantillas.

## Cómo funciona el flujo de trabajo de implementación

`deploy-hosted-agent.yml` se ejecuta al hacer push a `main` que cambie el agente, los casos de prueba rápida o el flujo de trabajo, y también bajo demanda. Los `permissions` de nivel superior están vacíos. Cada trabajo solicita solo lo que necesita, y solo los dos trabajos de implementación obtienen `id-token: write`.

### Compilar y probar

`build-test` no tiene acceso a Azure. Instala las dependencias del agente y ejecuta sus pruebas unitarias (y falla cuando no hay ninguna, porque un flujo de trabajo sin pruebas no controla nada), valida `smoke-cases.json` con `jq`, y luego ejecuta `azd ai agent doctor --local-only` con valores de marcador de posición.

### Implementar en preparación

`deploy-staging` se ejecuta en el entorno de `staging` , de uno en uno (`cancel-in-progress: false`, así que una ejecución más reciente espera en lugar de interrumpir una implementación a medias). Inicia sesión con OIDC y luego:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` se ejecuta en un ejecutor nuevo, así que el flujo de trabajo configura todos los valores que necesita el agente: `azure.yaml` el inquilino, el punto de conexión y el id. del proyecto, la implementación del modelo y el almacén vectorial. El flujo de trabajo escribe la salida de `show` en un archivo dentro de `$RUNNER_TEMP` e imprime solo la versión y el estado. El estado debe ser `active`. Luego, los casos de prueba rápida se ejecutan exactamente contra esa versión.

Antes de implementar, el flujo de trabajo se asegura de que `azure.yaml` figure en el `.agentignore`del agente. azd empaqueta `azure.yaml` junto con el código, a menos que lo excluyas, y el trabajo de producción modifica `azure.yaml` en el espacio de trabajo del ejecutor. Sin la exclusión, un cambio de enrutamiento modificaría el paquete y crearía una versión nueva.

### Promover a producción

`promote-production` espera a que un revisor lo apruebe. Un revisor puede aprobar horas después del push, así que el trabajo comienza con una comprobación: si `main` tiene una confirmación más reciente que la que compiló esta ejecución, se detiene. Aprueba la ejecución más reciente. Luego:

1. **Encuentra la versión que sirve producción actualmente.** Un ejecutor nuevo no tiene estado de azd para el agente, así que el trabajo consulta la API REST de Foundry para saber qué versión sirve el punto de conexión. Un 404 significa que es la primera versión.
2. **Fija producción a esa versión.** El punto de conexión sigue la versión más reciente, a menos que un selector de versión indique lo contrario, y `azd deploy` aplica el selector en `azure.yaml`. Así que el trabajo escribe en `azure.yaml`una regla del 100 % para la versión actual y luego ejecuta `azd ai agent endpoint update "$SERVICE" --force --no-prompt` y comprueba el resultado con `azd ai agent endpoint show "$SERVICE" -o json`. No se crea ninguna versión nueva.
3. **Implementa la versión candidata.** `azd deploy --no-prompt` crea la versión nueva. Producción sigue sirviendo la versión fijada.
4. **Prueba la versión candidata** mediante una sesión fijada a una versión. Una sesión fijada permanece en la versión candidata mientras se ejecuta su proceso de cómputo. Después del tiempo de espera por inactividad (15 minutos de forma predeterminada) se reanuda en la versión del punto de conexión.
5. **Promueve.** Escribe una regla del 100 % para la versión candidata y vuelve a ejecutar `endpoint update` .
6. **Verifica.** Una solicitud nueva, sin sesión, debe obtener una respuesta de la versión promovida. La respuesta indica la versión en `agent_reference.version`.
7. **Vuelve a ejecutar la prueba rápida tal como la ven los clientes**, sin una versión.
8. **Deshaz el cambio si falla.** Si falla algún paso posterior a la promoción, el trabajo vuelve a fijar la versión anterior. Nunca elimina la versión candidata. Consulta [rollback.md](rollback.md).

Hay tres detalles importantes, y la reproducción de esta lección observó cada uno de ellos:

- El selector es literal. azd no expande `${VAR}` dentro de `agentEndpoint`, así que el trabajo modifica el archivo en el espacio de trabajo del ejecutor. La modificación nunca se confirma.
- El selector acepta una regla al 100 %. Se rechazó una división en dos reglas con HTTP 400, así que las plantillas dirigen todo el tráfico a una sola versión.
- La primera versión no puede tener una puerta de control. No hay nada que fijar y el selector predeterminado sirve la versión más reciente. Aun así, la aprobación y la prueba rápida en preparación la protegen.

## Paso 6: Controla las solicitudes de incorporación de cambios con una evaluación

`evaluate-agent.yml` tiene dos trabajos.

**`offline-checks`** se ejecuta en todas las solicitudes de incorporación de cambios, incluidas las de bifurcaciones. Ejecuta las pruebas del agente, valida los casos de prueba rápida, comprueba que la definición de evaluación tenga un destino de agente y al menos un evaluador, y falla si el conjunto de datos está vacío, contiene una fila sin `query`, o tiene más de `MAX_ROWS` filas. No consume tokens.

**`live-eval`** se ejecuta solo si se cumplen todas estas condiciones: la variable del repositorio `AGENT_EVAL_ENABLED` está `true`, la solicitud de incorporación de cambios procede del mismo repositorio, no es un borrador y su autor no es Dependabot. Las solicitudes de incorporación de cambios de bifurcaciones y de Dependabot no reciben secretos ni un token OIDC, así que nunca llegan a este trabajo. El trabajo:

1. Implementa el código de la solicitud de incorporación de cambios como un **agente temporal** llamado `<agent>-pr<number>-<run id>`, asignando un nombre nuevo al servicio en la copia del ejecutor de `azure.yaml`. Cada solicitud de incorporación de cambios prueba su propio código y nunca toca el agente real.
2. Ejecuta pruebas rápidas en el agente temporal. Cinco solicitudes de bajo costo comprueban que la implementación funciona antes de que la evaluación consuma tokens del evaluador.
3. Registra la evaluación con un nombre único para esa ejecución, la inicia y espera:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Crea un artefacto de **evidencia** con `evals/evidence.jq`, escribe una tabla de resumen en el trabajo y falla la comprobación si la puerta de control falla.
5. Siempre, incluso si falla o se cancela, elimina la evaluación y el agente temporal:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cómo funciona la tasa de aprobación

`--fail-on "pass-rate=0.8"` divide las filas aprobadas por el total de filas. Las filas fallidas, con errores y omitidas cuentan en contra de la ejecución, así que una fila defectuosa cuesta tanto como una respuesta incorrecta.

La definición en `evals/azure.eval.yaml` usa el evaluador integrado `builtin.relevance` , que puntúa cada respuesta del 1 al 5. Una fila se aprueba cuando su puntuación alcanza el umbral del evaluador, que es 3 a menos que configures `initializationParameters.threshold`. La reproducción confirmó que se respeta el umbral por evaluador. El modelo evaluador se obtiene de `MODEL_DEPLOYMENT`, así que la ejecución no necesita ninguna otra implementación.

Dos detalles hicieron perder tiempo en la reproducción:

- **Asigna la respuesta a `{{sample.output_text}}`.** La asignación predeterminada envía `sample.output_items`, lo que genera errores en las filas en las que el agente llamó a la herramienta MCP alojada. Las filas con errores cuentan en contra de la tasa de aprobación.
- **Usa el nombre de la evaluación, no su id., para la primera ejecución.** `azd ai eval run start` necesita `--eval <name>` y `--path`. El `create` de un ejecutor nuevo siempre crea un grupo de evaluación nuevo, por eso cada ejecución tiene su propio nombre y lo elimina.

### Códigos de salida

Learn indica que el comando sale con 1 tanto por incumplimiento de calidad como por fallo operativo. En la reproducción, azd 1.40.2 con `azure.ai.evaluations` 1.0.0-beta.2 salió con **2** por incumplimiento de calidad y **1** por error operativo. El flujo de trabajo considera que cualquier código de salida distinto de cero es un fallo, así que no depende de la diferencia. Tus propios scripts deberían hacer lo mismo.

### Qué contiene la evidencia

La exportación sin procesar contiene las respuestas completas del agente, un enlace al informe y un nombre de usuario, por lo que el flujo de trabajo nunca la carga. `evals/evidence.jq` copia solo una lista permitida: la configuración del control, el estado y los recuentos de la ejecución, el uso de tokens y, para cada fila, la consulta, la versión del agente, el evaluador, la puntuación, el umbral, la etiqueta y un motivo del juez limitado a 300 caracteres. El motivo puede citar algunas palabras de la respuesta, así que trata el artefacto como información confidencial. Se conserva durante 14 días. Los archivos sin procesar se eliminan en el paso de limpieza.

### Ejecuta el control tú mismo

Antes de confiar en CI, ejecuta el control en el agente implementado. `evals/azure.eval.yaml` destinos `dev-onboarding`.

```bash
azd extension install azure.ai.evaluations --version 1.0.0-beta.2 --no-prompt
cd lesson-13-agent-cicd/evals
azd ai eval create dev-onboarding-pr-gate --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run start --eval dev-onboarding-pr-gate --path azure.eval.yaml --name local-check --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
azd ai eval run show <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
azd ai eval run output export <run-id> --eval dev-onboarding-pr-gate --path azure.eval.yaml --format json --output-file export.json --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
jq --arg threshold 0.8 --arg gate_exit 0 --arg agent dev-onboarding -f evidence.jq export.json
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
```

Toma `<run-id>` de la salida. Pasa el código de salida del control a `run start` contiene las respuestas completas y un enlace al informe, así que está excluido de Git. Elimínalo cuando termines. En PowerShell, sustituye `--arg gate_exit`. `export.json` por `"$FOUNDRY_PROJECT_ENDPOINT"` y usa `$env:FOUNDRY_PROJECT_ENDPOINT` Alternativas `cd lesson-13-agent-cicd\evals`.

### Beta (Learn también describe la)

GitHub Action `microsoft/ai-agent-evals` , que recibe los ID de los agentes como (`v3-beta`). Es `name:version`Beta **, usa una etiqueta que puede cambiar y esta lección no la ejecutó. Si la adoptas, fíjala a un commit revisado, como cualquier otra acción de este documento.**, Una nota sobre la API de Evals

### El SDK de OpenAI para Python muestra un aviso de que la API de Evals de la plataforma OpenAI está obsoleta y dejará de funcionar el 30 de noviembre de 2026. Las ejecuciones de evaluación de esta lección se completaron correctamente el 10 de diciembre de 2026, y las páginas de Learn sobre

y la GitHub Action, consultadas ese día, no mencionan la obsolescencia. Esta lección usa `azd ai eval` , la ruta que Learn documenta para los flujos de CI. Vuelve a leer las páginas de Learn en `azd ai eval`Fuentes [antes de basarte en ella y estate atento a los cambios.](#sources) Protección de ramas

## Protege

en `main` Settings **Branches** > **o en un conjunto de reglas** (Exige una solicitud de incorporación de cambios antes de fusionar y requiere la aprobación de Code Owners. Añade una):

- entrada para `CODEOWNERS` para que los cambios en los flujos de trabajo necesiten la revisión de quienes son responsables de la canalización. `.github/workflows/` Exige las comprobaciones de estado
- Comprobaciones sin conexión **y** Evaluar el agente de la solicitud de incorporación de cambios **Exige que las ramas estén actualizadas antes de fusionarlas.**.
- Bloquea las inserciones forzadas y las eliminaciones.
- Un trabajo obligatorio que se

omite **informa como** y no bloquea la fusión. Así es como las solicitudes de incorporación de cambios desde bifurcaciones, las solicitudes en borrador y un `Success` sin configurar `AGENT_EVAL_ENABLED` superan el control en vivo. Para contribuciones desde bifurcaciones, revisa el cambio y luego inserta la rama en tu repositorio para que la solicitud de incorporación de cambios provenga del mismo repositorio y ejecute el control. Trata la ausencia de un `AGENT_EVAL_ENABLED` como un control desactivado, no como uno superado.

## Control de costes

| Medida | Cómo la usan las plantillas |
| --- | --- |
| Filtros de rutas | Ambos flujos de trabajo se ejecutan solo cuando cambia el agente, la evaluación, los casos de prueba rápida o el archivo del flujo de trabajo. |
| Concurrencia | La evaluación cancela una ejecución anterior de la misma solicitud de incorporación de cambios. En cambio, los trabajos de implementación se ponen en cola, para que una implementación nunca se interrumpa a mitad de camino. |
| Reglas para omitir ejecuciones | Las solicitudes de incorporación de cambios en borrador, desde bifurcaciones y de Dependabot nunca inician el trabajo en vivo. |
| Un interruptor | El trabajo en vivo permanece desactivado hasta que `AGENT_EVAL_ENABLED` esté `true`. |
| Un límite de filas | `MAX_ROWS` (25) hace que falle el trabajo sin conexión antes de gastar tokens. |
| Conjuntos de datos pequeños | Una evaluación de cinco filas usó unos 10 000 a 12 000 tokens del juez y tardó entre 50 y 75 segundos. |

Las llamadas al juez cuentan para la cuota de tokens por minuto de la implementación, así que dos solicitudes de incorporación de cambios que evalúen a la vez pueden provocar un error HTTP 429 en una implementación pequeña. Si ocurre, usa una implementación aparte para CI. Si un ejecutor se detiene antes del paso de limpieza, el agente temporal y la evaluación quedan ahí. Busca de vez en cuando los elementos sobrantes: los agentes se llaman `<agent>-pr<number>-<run id>`, las evaluaciones `pr<number>-<run id>-<attempt>`. Eliminar una evaluación no elimina el conjunto de datos que leyó: después de volver a ejecutar los comandos de esta lección, los conjuntos de datos llamados `eval-data-<timestamp>` que coincidían con `evals/dataset.jsonl` seguían en el proyecto, así que busca también esos elementos (consulta [Limpieza](#clean-up)). No vuelvas a ejecutar los controles de las solicitudes de incorporación de cambios según un calendario. La evaluación continua de producción es [Lección 12](../lesson-12-production-monitoring/README.md).

## Revertir

`rollback.md` es el procedimiento operativo. En pocas palabras: una reversión es un cambio de enrutamiento, no una nueva implementación. Fija el punto de conexión a la última versión correcta con `azd ai agent endpoint update`y luego verifica qué versión responde. No elimines apresuradamente la versión defectuosa. Learn indica explícitamente que eliminar no equivale a revertir.

## Refuerza la canalización

| Práctica | Motivo |
| --- | --- |
| Fija cada acción a un SHA de commit completo, con la versión en un comentario al final | Las etiquetas cambian. Una etiqueta comprometida ejecuta código en tu canalización con tus permisos. |
| Deja que Dependabot actualice las referencias fijadas | Consulta el fragmento de código siguiente. Actualiza el SHA y el comentario a la vez. |
| Activa la política del repositorio que exige SHA de commit completos para las acciones | Así, la plataforma rechaza las acciones sin fijar, en lugar de depender de la revisión. |
| `permissions: {}` en la parte superior y luego en cada trabajo | Un trabajo no recibe nada que no haya solicitado. `id-token: write` aparece solo en los trabajos que inician sesión en Azure. |
| `persist-credentials: false` en la acción de extracción del código | El token del trabajo no queda en el repositorio donde se ha extraído el código. |
| Nunca uses `pull_request_target` con código de la solicitud de incorporación de cambios | Se ejecuta con secretos. Estas plantillas usan `pull_request`. |
| Nunca pongas texto `${{ github.event.* }}` dentro de `run:` | Los títulos y nombres de ramas no confiables se convierten en código de shell. Pásalos mediante `env:`. |
| No imprimas `azd env get-values` ni la salida `azd ai agent show` sin procesar | Incluyen ID y puntos de conexión. Imprime solo los dos campos que necesitas. |
| Mantén los ID fuera de los bloques `env:` de pasos que no puedas ocultar | GitHub imprime los valores `env:` de un paso al principio de su registro, así que las plantillas pasan los ID de ejecución mediante archivos en `$RUNNER_TEMP`. |
| Revisa los cambios en `.github/workflows/` mediante Code Owners | Una solicitud de incorporación de cambios del mismo repositorio puede editar el flujo de trabajo que obtiene acceso a Azure. La aprobación del `evaluation` entorno es el segundo control. |

Dependabot solo lee los flujos de trabajo de `.github/workflows/`, así que primero copia las plantillas. Guarda esto como `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Solución de problemas

| Síntoma | Causa | Solución |
| --- | --- | --- |
| `azure/login` falla con `AADSTS70021`, no hay ningún registro de identidad federada coincidente | El asunto OIDC del trabajo no tiene una credencial federada. Los trabajos con `environment:` usan un asunto de entorno, y `azd pipeline config` no los crea. | Añade una credencial para `repo:<owner>/<repo>:environment:<name>` ([el paso 3](#add-the-environment-credentials)). |
| `azure/login` no puede obtener un token de ID | El trabajo no tiene el permiso `id-token: write`. | Añade el permiso solo a ese trabajo. |
| `azd deploy` o `azd ai agent delete` falla con un error de autorización (normalmente HTTP 403) | A la identidad le falta el rol Foundry User o Contributor en el proyecto. | Asigna ambos roles en el ámbito del proyecto. |
| `azd ai agent show` falla en un entorno azd recién creado | `show` lee valores que `azd deploy` escribe en el entorno azd, y un ejecutor nuevo aún no tiene ninguno. | Ejecuta `show` después de `azd deploy` en el mismo trabajo. `azd ai agent endpoint show` funciona en un entorno recién creado. |
| `azd ai agent doctor` (sin `--local-only`) falla en **Los agentes hospedados están activos** | El agente aún no se ha implementado en ese proyecto. | Ejecuta `azd deploy`. La canalización solo usa `--local-only` antes de la implementación. |
| «Detenerse si se ha incorporado un commit más reciente» | Aprobaste o volviste a ejecutar una ejecución anterior. | Aprueba la ejecución más reciente. Una reversión consiste en volver a fijar la versión, no en volver a ejecutar ([rollback.md](rollback.md)). |
| Falla un caso de prueba rápida en `contains_any` | Hay una regresión real o ha cambiado la redacción. | Lee la respuesta en el registro del trabajo, ejecuta el mismo caso desde tu equipo ([el paso 2](#step-2-replay-the-smoke-cases))y luego corrige las instrucciones o amplía las palabras aceptadas. |
| La evaluación tiene `errored` filas | La asignación de respuestas predeterminada da errores en las filas de llamadas a herramientas. | Asigna `response` a `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` falla | La primera ejecución necesita el nombre de la evaluación y `--path`. | Pasa el nombre, como hace el flujo de trabajo. |
| El paso del control termina con el código 2 | Se ha superado un umbral de calidad (consulta [Códigos de salida](#exit-codes)). | Lee la tabla del resumen del trabajo y luego corrige el agente o el umbral. |
| `azd ai eval` advierte que no se pudo leer el estado de la extensión | `delete` se ejecutó fuera de un proyecto azd. La advertencia no supone ningún problema. | Ignórala. Comprueba que la evaluación se haya eliminado. |
| La evaluación alcanza el error HTTP 429 | Se ha agotado la cuota de la implementación del juez. | Espera y vuelve a ejecutar, aumenta la cuota o usa una implementación aparte para CI. |
| «No hay pruebas/de prueba_*.py» error | El agente no tiene pruebas unitarias. | Añade pruebas. Una canalización sin pruebas no controla nada. |
| Agentes sobrantes llamados `<agent>-pr<number>-<run id>` | No se ejecutó el paso de limpieza. | Elimínalos en el portal de Foundry. |

## Limpieza

Si creaste una canalización real para practicar, elimina lo que hayas creado:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

El primer comando elimina el agente que el servicio `dev-onboarding` de `azure.yaml` describe, junto con todas sus versiones. Ejecútalo en la carpeta del agente: azd busca el nombre del servicio en `azure.yaml`, así que rechazará un nombre de agente que no coincida con el nombre del servicio. Añade `--version <number>` para eliminar una versión. `azd ai eval delete` elimina la evaluación y sus ejecuciones, no el conjunto de datos que leyó. Los conjuntos de datos llamados `eval-data-<timestamp>` cuyas filas coincidan con tu `evals/dataset.jsonl` permanecen en el proyecto, así que enuméralos y elimínalos también. Los comandos del conjunto de datos provienen de la extensión Beta independiente, y `azure.ai.dataset` la [Lección 9](../lesson-9-agent-optimizer/README.md#clean-up) explica cómo instalarla, cuáles son los comandos y por qué conviene comprobar las filas de un conjunto de datos antes de eliminarlo por prefijo. Después, elimina los entornos en **Settings** > **Environments** y la variable `AGENT_EVAL_ENABLED` , y elimina los flujos de trabajo copiados. Al eliminar el registro de la aplicación, se eliminan sus credenciales federadas.

## Qué se ha validado

Verificado el 10 de diciembre de 2026 con azd 1.40.2, `azure.ai.agents` 1.3.1 y `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Ejecución en vivo** en un proyecto de Microsoft Foundry desechable, ejecutando manualmente con una identidad de desarrollador los comandos que ejecutan los flujos de trabajo:

- Adoptar la lección 4 `azure.yaml` en una carpeta de prueba con `azd ai agent init --template`y luego `azd deploy --no-prompt`.
- Los cinco casos de prueba rápida (5 de 5 aprobados), tanto mediante el script ejecutor de [Paso 2](#step-2-replay-the-smoke-cases) como mediante la solicitud simple de [`rollback.md`](rollback.md), en bash y PowerShell.
- Fijar el punto de conexión a una versión, implementar una versión nueva, promocionarla, comprobar la versión servida mediante `agent_reference.version`, revertir y `azd ai agent delete --version`.
- El cambio de `.agentignore` : con el propio `.agentignore`, `azd package` de la lección 4 `azure.yaml` incluye `azure.yaml` en el paquete de código. Al excluir `azd deploy --no-prompt` , cambiar el selector de versión y ejecutar
- de nuevo no creó ninguna versión nueva. `create`, `run start`, `run show --wait --fail-on`, `run output export`El control de evaluación: `delete`, y
- , incluidos el filtro de evidencia, un umbral por evaluador y los códigos de salida.
- `azd ai agent doctor --local-only` (El flujo que crea un agente temporal por solicitud de incorporación de cambios, con limpieza. 7 aprobados, 0 fallidos, 8 omitidos).

**Comprobado sin conexión:** `tests/test_agent_cicd.py` analiza ambos flujos de trabajo y comprueba las fijaciones, los permisos, los desencadenadores, los casos de prueba rápida, los archivos de evaluación, el filtro de evidencias y los comandos y las marcas de este README. `actionlint` La versión 1.7.12 de ShellCheck no informó de problemas en ninguna de las dos plantillas.

**No ejecutado:**

- Una ejecución de flujo de trabajo alojada en GitHub, por lo que no se han probado las aprobaciones de entorno, el inicio de sesión OIDC desde un ejecutor, el comportamiento de concurrencia mientras un trabajo espera la aprobación ni la carga de artefactos.
- `azd pipeline config` y `az ad app federated-credential create`. Sus descripciones proceden del texto de ayuda y del código fuente de azd.
- La `microsoft/ai-agent-evals` acción.
- El conjunto mínimo de roles de Azure. La repetición usó una identidad de desarrollador.
- Si al eliminar un agente también se elimina su identidad de agente de Entra.
- Proyectos de ensayo y producción independientes. La repetición usó un mismo proyecto para ambas etapas.

## Fuentes

- [Configurar CI/CD para agentes alojados con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (versión preliminar)
- [Configurar CI/CD para un agente alojado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cómo ejecutar una evaluación en GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (versión preliminar)
- [Ejecutar evaluaciones de agentes con la CLI de azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (versión preliminar)
- [Descripción general de la extensión de evaluaciones de Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promover agentes alojados a producción con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Administrar agentes alojados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclo de vida del desarrollo de agentes en Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agentes alojados en Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autenticarse en Azure desde GitHub Actions mediante OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explorar la compatibilidad de Azure Developer CLI con CI/CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Notas de la versión de azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Acerca del refuerzo de la seguridad con OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Administrar entornos para la implementación](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referencia de uso seguro](https://docs.github.com/en/actions/reference/security/secure-use)
- [Mantener tus acciones actualizadas con Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Usar condiciones para controlar la ejecución de trabajos](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) y [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Pasos siguientes

- Supervisa al agente después de la publicación: [Lección 12: supervisión en producción](../lesson-12-production-monitoring/README.md).
- Mejora el agente a partir de sus seguimientos antes de la próxima publicación: [Lección 9: Optimizador de agentes](../lesson-9-agent-optimizer/README.md).
- Ejecuta trabajos programados en tu agente: [Lección 10: rutinas](../lesson-10-routines/README.md).
- Dale memoria y habilidades al agente: [Lección 14: memoria y habilidades](../lesson-14-memory-and-skills/README.md).
- Revisa la implementación en sí: [Lección 4](../lesson-4-agentdeployment/README.md) y [Lección 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->