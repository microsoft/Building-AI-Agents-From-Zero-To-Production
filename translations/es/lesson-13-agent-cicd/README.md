# Lección 13: Publicar agentes con CI/CD

En las lecciones 4 y 5 implementaste manualmente el agente de incorporación de desarrolladores con `azd deploy`. Eso funciona para una primera versión. No funciona para la décima: nadie recuerda qué versión está activa, nadie vuelve a ejecutar las comprobaciones y un cambio incorrecto en un prompt llega a los usuarios antes de que alguien lo lea.

En esta lección, crearás una canalización para el mismo agente. Se evalúa cada solicitud de incorporación de cambios. Cada combinación se compila, se prueba, se implementa en el entorno de ensayo, se somete a pruebas de humo y se promueve a producción solo después de que una persona la apruebe. Obtendrás dos flujos de trabajo de GitHub Actions listos para copiar, un archivo de pruebas de humo que puedes volver a ejecutar en tu portátil, una pequeña evaluación y un procedimiento de reversión.

> **Estado:** verificado el 10 de diciembre de 2026. La `azd ai eval` extensión (del comando `azure.ai.evaluations` 1.0.0-beta.2) y la `microsoft/ai-agent-evals` acción de GitHub están en **beta**, y algunas partes de la guía de Learn sobre CI/CD para agentes hospedados están marcadas como **(preliminar)**. Los comandos y los resultados pueden cambiar. Las páginas de Learn se enumeran en [Fuentes](#sources).

> **Qué se validó:** Las pruebas sin conexión en `tests/test_agent_cicd.py` y `actionlint` comprueban ambas plantillas de flujo de trabajo. Los comandos que ejecutan los flujos de trabajo se probaron manualmente en un proyecto temporal de Microsoft Foundry con azd 1.40.2 y `azure.ai.agents` 1.3.1. **No se ejecutó ningún flujo de trabajo hospedado en GitHub, y `azd pipeline config` no se ejecutó.** La lista completa está en [Qué se validó](#what-is-validated).

## Objetivos de aprendizaje

Al terminar esta lección, podrás:

- Explicar en qué se diferencia la entrega de un agente de la entrega de una aplicación convencional.
- Configurar la autenticación sin contraseña de GitHub a Azure mediante (OIDC), y saber exactamente qué `azd pipeline config` crea.
- Exigir que las solicitudes de incorporación de cambios superen una tasa de aprobación de evaluación con `azd ai eval`.
- Implementar en el entorno de ensayo, realizar pruebas de humo y promover a producción tras una aprobación, sin enviar tráfico a una versión que no se haya probado.
- Revertir apuntando el punto de conexión a una versión que se sabe que funciona.
- Mantener la canalización económica, segura para las solicitudes de incorporación de cambios de bifurcaciones y protegida frente a ataques a la cadena de suministro.

## Requisitos previos

| Necesitas | Motivo |
| --- | --- |
| El agente hospedado de la lección 4, implementado al menos una vez | La canalización implementa `lesson-4-agentdeployment/hosted-agent`. |
| [Lección 3](../lesson-3-agent-evals/README.md) (evaluaciones) | La condición reutiliza la idea de los evaluadores puntuados por un juez. |
| Un repositorio de GitHub que puedas administrar, con entornos | Los entornos contienen las aprobaciones y las variables de cada etapa. En el plan GitHub Free, los entornos solo están disponibles para repositorios públicos. |
| Azure Developer CLI (`azd`) 1.40.2 o posterior | Las plantillas fijan la versión 1.40.2. |
| La `azure.ai.agents` extensión (1.3.1) | Instálala con `azd extension install azure.ai.agents --version 1.3.1`. |
| La `azure.ai.evaluations` extensión (**beta**, 1.0.0-beta.2) | Instálala con `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. El `microsoft.foundry` paquete de la extensión no la incluye, así que instálala explícitamente. |
| Python 3.13 | Las pruebas del agente de la lección 4 se ejecutan con Python 3.13 en CI. |
| GitHub CLI (`gh`) | Configura variables y verifica las versiones fijadas de las acciones. |
| `jq` y `yq` (opcional) | Vuelve a ejecutar los pasos del flujo de trabajo en tu equipo. Las plantillas usan las copias que ya están en los ejecutores hospedados en GitHub. |
| Permiso para crear un registro de aplicaciones de Microsoft Entra y asignar roles en el proyecto de Foundry | OIDC necesita una identidad para la canalización. Si no puedes crearla, pide ayuda a un administrador. |

Las plantillas leen el nombre de la implementación del modelo de la `MODEL_DEPLOYMENT` variable, y el curso usa `gpt-5.1` para el chat y para el juez de evaluación. Los modelos se retiran según un calendario publicado, así que consulta el [calendario de retirada de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de elegir una implementación para una canalización que se ejecutará durante meses.

## En qué se diferencia la entrega de agentes de la entrega de aplicaciones

Una canalización de agentes tiene las mismas etapas que cualquier otra: compilar, probar, implementar, publicar. Lo que cambia es lo que puede garantizar cada etapa.

| Aspecto | Canalización de aplicaciones convencionales | Canalización de agentes |
| --- | --- | --- |
| Qué significa que una prueba pase | Misma entrada, mismo resultado. Compruebas que sean iguales. | El mismo prompt produce una redacción distinta cada vez. **Los casos de humo** comprueban subcadenas flexibles sin distinguir mayúsculas de minúsculas para demostrar que el agente está activo y dentro de su ámbito. Una **evaluación** puntúa la calidad: un modelo juez califica las respuestas de un conjunto de datos, y el criterio es una tasa de aprobación, no que «todo esté en verde». |
| Qué cambia sin una confirmación | Casi nada: las dependencias están bloqueadas. | Las versiones de la implementación del modelo (se retiran, las cuotas cambian), al igual que los puntos de conexión de herramientas y el contenido del almacén vectorial. La misma confirmación puede comportarse de otra manera la semana que viene, así que ejecuta también comprobaciones con una programación ([Lección 12](../lesson-12-production-monitoring/README.md)). |
| Implementación frente a publicación | La implementación es la publicación. | `azd deploy` crea una nueva versión inmutable del agente **versión**. El punto de conexión del agente sirve la versión más reciente, a menos que fijes una versión concreta. Publicar implica cambiar el enrutamiento, así que primero fija la versión de producción. |
| Reversión | Volver a implementar la compilación anterior. | Apunta el punto de conexión a una versión anterior. Las versiones se conservan hasta que las elimines y los números de versión nunca se reutilizan. |
| Identidades | Una identidad de implementación. | La identidad de la canalización implementa. La identidad propia de cada agente llama a los modelos y las herramientas durante la ejecución. Asígnale solo los roles que necesite. |
| Entornos | A menudo, una aplicación con varias ranuras. | Learn recomienda un proyecto de Foundry por entorno. |
| Coste de una ejecución de prueba | Minutos de CPU. | También tokens de modelo. Una evaluación de cinco filas usó entre 10 000 y 12 000 tokens de juez aproximadamente y tardó alrededor de un minuto al repetirla para esta lección. |

## Contenido de esta lección

| Ruta | Descripción |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Inserción en `main`: compilar y probar, implementar en el entorno de ensayo, realizar pruebas de humo y, después de una aprobación, promover a producción. |
| `workflows/evaluate-agent.yml` | Condición para solicitudes de incorporación de cambios: comprobaciones sin conexión para todos, evaluación en vivo para las solicitudes de incorporación de cambios del mismo repositorio. |
| `smoke-cases.json` | Cinco casos de humo que se pueden volver a ejecutar, con el formato que usa el flujo de trabajo de pruebas de humo del curso. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | La definición de la evaluación y su conjunto de datos de cinco filas. |
| `evals/evidence.jq` | Crea el artefacto de evidencias a partir de una lista de permitidos, para que las respuestas del agente nunca salgan de la ejecución. |
| `rollback.md` | El procedimiento de reversión. |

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

| Condición | Dónde | La canalización se detiene cuando |
| --- | --- | --- |
| Pruebas unitarias | `build-test`, `offline-checks` | Falla alguna prueba del agente o el agente no tiene pruebas. |
| `azd ai agent doctor --local-only` | `build-test` | La definición del proyecto o los archivos de empaquetado están dañados. No se inicia sesión en Azure. |
| Casos de humo | `deploy-staging`, `promote-production` | Una versión implementada no responde o se sale de su ámbito. |
| Tasa de aprobación de la evaluación | `live-eval` | Aprueba menos del 80 % de las filas. |
| Aprobación del entorno | `evaluation`, `production` | Un revisor obligatorio no ha dado su aprobación. |
| Comprobación de la versión servida | `promote-production` | El punto de conexión no sirve la versión que acabas de promover. |

## Paso 1: Ejecuta las comprobaciones en tu equipo

Ejecuta lo mismo que el `build-test` trabajo, para que una canalización fallida nunca te tome por sorpresa.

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

A continuación, ejecuta la comprobación del proyecto sin conexión. No necesita iniciar sesión: se usan valores de marcador de posición en lugar del proyecto de Foundry.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

El comando termina con el código 0 cuando al menos una comprobación se ha superado y ninguna ha fallado, con el código 1 si falla alguna comprobación y con el código 2 si se omiten todas las comprobaciones. `azd env new` convierte el nuevo entorno en el predeterminado, así que, cuando termines, elimina la carpeta `.azure/offline` y ejecuta `azd env select <your-environment>` para volver al tuyo.

## Paso 2: Repite los casos de humo

`smoke-cases.json` tiene el mismo formato que el archivo que usa el flujo de trabajo de pruebas de humo del curso. Cada caso envía un prompt al punto de conexión Responses del agente y comprueba la respuesta:

| Aserción | Significado |
| --- | --- |
| `status` | El estado HTTP debe coincidir. |
| `contains_any` | Debe aparecer al menos una de las palabras. |
| `contains_all` | Deben aparecer todas las palabras. |
| `contains_none` | No debe aparecer ninguna de las palabras. |

La coincidencia no distingue mayúsculas de minúsculas, así que tolera que el agente reformule una respuesta. `save_response_id_as` y `use_previous_response_id` encadenan dos turnos, que es como `threading-turn-2` comprueba que el agente recuerde lo que dijiste.

Usa pocos casos de humo y mantenlos económicos. Demuestran que el agente está activo y dentro de su ámbito. La evaluación juzga la calidad.

La canalización ejecuta estos casos con la `JFolberth/ai-smoketest` acción. Puedes ejecutar el mismo script de ejecución, fijado a la misma confirmación, desde tu portátil. Primero implementa el agente y lee la versión que creó:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

El `show` resultado incluye identificadores, así que lee solo los campos que necesites: `name`, `version` y `status`.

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

Sustituye `--agent-version 1` por la versión `show` indicada. Omite la opción para probar la versión que sirve el punto de conexión. Establece `FOUNDRY_PROJECT_ENDPOINT` en `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Cuando termines, elimina `smoke-tests.py` . Es una copia descargada, no forma parte de la lección.

## Paso 3: Permite que GitHub inicie sesión en Azure sin un secreto

OpenID Connect (OIDC) permite que un flujo de trabajo intercambie un token de GitHub de corta duración por un token de Azure. No almacenas ninguna contraseña. Azure confía en una **credencial federada** que indica que los tokens de este repositorio, con este asunto, pueden actuar como esta aplicación. La `azure/login` acción realiza el intercambio. `azd config set auth.useAzCliAuth true` Luego, hace que azd reutilice esa sesión de la CLI de Azure.

Hay dos maneras de crear la identidad:

| | `azd pipeline config` | Manual (portal o `az`) |
| --- | --- | --- |
| Esfuerzo | Un comando interactivo. | Más pasos. |
| Roles | Concede de forma predeterminada los roles Colaborador y Administrador de acceso de usuario. `--principal-role` permite cambiar los roles. | Concedes los roles que indica Learn: **Usuario de Foundry** y **Colaborador** en el proyecto de Foundry. |
| Credenciales federadas | Solo asuntos de ramas y solicitudes de incorporación de cambios. | Una para cada asunto que uses, incluidos los entornos. |
| Variables | Escribe variables del repositorio. | Las escribes tú. |
| Adecuado para | Aprender en una suscripción de espacio aislado. | Suscripciones compartidas y de producción. |

### Qué `azd pipeline config` hace

`azd pipeline config` es interactivo. No se puede ejecutar con `--no-prompt`, ni siquiera cuando azd activa por sí solo el modo sin solicitud de confirmación en CI. Como modifica tu inquilino, esta lección no lo **ha** ejecutado. La descripción que sigue procede de la ayuda del comando y del código fuente de azd 1.40.2.

```bash
azd pipeline config
```

El comando:

1. Crea o reutiliza (`--principal-id`, `--principal-name`)un registro de aplicaciones y una entidad de servicio de Microsoft Entra.
2. Le asigna roles. De forma predeterminada, concede los roles Colaborador y Administrador de acceso de usuario en la suscripción, mucho más de lo que necesita una canalización de implementación.
3. Añade credenciales federadas con el emisor `https://token.actions.githubusercontent.com` y la audiencia `api://AzureADTokenExchange`. Los asuntos son `repo:<owner>/<repo>:pull_request`, la rama actual y `main`.
4. Establece las **variables**, del repositorio, no secretos: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` y `AZURE_CLIENT_ID`. Estos identificadores no son credenciales. Los secretos solo provienen de `pipeline.secrets` en `azure.yaml`.
5. Añade un `.github/workflows/azure-dev.yml` inicial cuando el repositorio no tiene ninguno. No tiene fijada una versión y usa un `id-token: write`de nivel superior, así que usa las plantillas de esta lección en su lugar.

No **crea credenciales federadas para los entornos de GitHub. Si usaste una versión anterior de azd y tus parámetros de Bicep o Terraform contienen comillas, barras invertidas o saltos de línea, vuelve a ejecutarlo después de actualizar a azd 1.40.2, porque la versión cambió la forma en que se almacenan esos valores** ; consulta las notas de la versión en (consulta [Fuentes](#sources)).

No uses `--auth-type client-credentials` para esta canalización. Crea un secreto de larga duración, que es precisamente lo que OIDC evita.

### Añade las credenciales del entorno

Un trabajo que declara `environment:` obtiene el asunto OIDC `repo:<owner>/<repo>:environment:<name>`. Cada uno de los tres entornos de las plantillas necesita su propia credencial federada:

| Trabajo | Entorno | Asunto |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Guárdalo como `credential-production.json`, y luego repite el proceso para los otros dos, cada uno con su propio nombre y asunto. Este paso no se ejecutó en la lección:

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

A continuación, asigna a la identidad los roles que Learn enumera para la implementación del código: **Usuario de Foundry** y **Colaborador**, en el proyecto de Foundry de destino. Limita la asignación al proyecto, no a la suscripción. Las implementaciones de contenedores necesitan roles adicionales de Azure Container Registry. Usa un proyecto de Foundry independiente y, preferiblemente, una identidad distinta para producción.

## Paso 4: Crea los entornos y las variables

Crea los entornos en **Configuración** > **Entornos**:

| Entorno | Usado por | Protección |
| --- | --- | --- |
| `evaluation` | La evaluación en vivo de la solicitud de incorporación de cambios | Revisores obligatorios. Una solicitud de incorporación de cambios desde el mismo repositorio puede modificar el archivo del flujo de trabajo, por lo que esta aprobación es el control que impide que el código no revisado acceda a Azure. |
| `staging` | Implementar en ensayo | Ramas de implementación: `main` solo. |
| `production` | Promover a producción | Revisores obligatorios (hasta seis), **Impedir la autoevaluación**, ramas de implementación: `main` solo. |

La propiedad `environment:` de un trabajo determina de qué entorno lee las variables y los secretos, y los secretos del entorno solo llegan a un trabajo después de que se aprueben sus aprobaciones. Por eso las plantillas leen los valores de Foundry de cada entorno. La única excepción es `AGENT_EVAL_ENABLED`: el `live-eval` del trabajo `if:` se evalúa antes de conocer el entorno, por lo que esa opción debe ser una variable del **repositorio** .

Añade estas variables a **cada** entorno, con los valores propios de ese entorno. Usa `gh variable set` o la página de configuración:

| Nombre | Valor |
| --- | --- |
| `AZURE_CLIENT_ID` | El identificador de aplicación del registro de aplicaciones (de cliente) . |
| `AZURE_TENANT_ID` | El identificador de tu inquilino de Entra. |
| `AZURE_SUBSCRIPTION_ID` | La suscripción que contiene el proyecto de Foundry. |
| `AZURE_LOCATION` | La región del proyecto, por ejemplo `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | El identificador de recurso de Azure del proyecto, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | El nombre de la implementación del modelo en ese proyecto, por ejemplo `gpt-5.1`. |
| `VECTOR_STORE_ID` | El almacén de vectores que consulta el agente de la lección 4. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

A continuación, activa la evaluación en vivo. Está desactivada hasta que configures esta variable del repositorio:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### ¿Secretos o variables?

| Valor | Almacénalo como | Motivo |
| --- | --- | --- |
| Identificadores de cliente, inquilino y suscripción | Variable (o como secreto del entorno, si tu organización lo prefiere) | Identifican la identidad. No son credenciales: el asunto de la credencial federada determina quién puede iniciar sesión. Las plantillas leen `secrets.X || vars.X`, así que cualquiera de las dos opciones sirve. |
| Punto de conexión de Foundry, identificador del proyecto, nombre del modelo | Variable | Configuración. |
| Contraseñas, claves, secretos de cliente | En ninguna parte. | OIDC los elimina. Si añades uno, guárdalo como secreto del entorno y no lo imprimas nunca. |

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

| Dónde | Qué |
| --- | --- |
| `env:` al principio de cada archivo | `AGENT_DIR`, `SERVICE` (el nombre del servicio en `azure.yaml`), `SMOKE_CASES`, y las versiones fijadas. |
| `paths:` filtros | Los filtros no pueden leer `env`, así que cambia también las rutas literales. |
| `PASS_RATE`, `MAX_ROWS` | El umbral de aprobación y el límite de tamaño del conjunto de datos en `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` y tu propio conjunto de datos. |

Todas las acciones de las plantillas están fijadas a un SHA de confirmación completo, con la versión en un comentario final. Comprueba por tu cuenta cada referencia fijada. El comando imprime la confirmación a la que apunta la etiqueta:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Para `actions/checkout` en `v7.0.1` imprime `3d3c42e5aac5ba805825da76410c181273ba90b1`, el valor de las plantillas.

## Cómo funciona el flujo de trabajo de implementación

`deploy-hosted-agent.yml` se ejecuta al hacer push de cambios en `main` que modifiquen el agente, los casos de prueba rápida o el flujo de trabajo, y bajo demanda. Los valores de nivel superior de `permissions` están vacíos. Cada trabajo solicita solo lo que necesita, y solo los dos trabajos de implementación obtienen `id-token: write`.

### Compilar y probar

`build-test` no tiene acceso a Azure. Instala las dependencias del agente, ejecuta sus pruebas unitarias (y falla si no hay ninguna, porque una canalización sin pruebas no controla nada), valida `smoke-cases.json` con `jq`, y luego ejecuta `azd ai agent doctor --local-only` con valores de marcador de posición.

### Implementar en ensayo

`deploy-staging` se ejecuta en el entorno de `staging` , de uno en uno (`cancel-in-progress: false`, así que una ejecución más reciente espera en lugar de interrumpir una implementación a medias). Inicia sesión con OIDC y luego:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` se ejecuta en un ejecutor nuevo, así que el flujo de trabajo configura todos los valores que necesita el agente: `azure.yaml` necesita: el inquilino, el identificador y el punto de conexión del proyecto, la implementación del modelo y el almacén de vectores. El flujo de trabajo escribe la salida de `show` en un archivo dentro de `$RUNNER_TEMP` e imprime solo la versión y el estado. El estado debe ser `active`. Luego, los casos de prueba rápida se ejecutan exactamente contra esa versión.

Antes de implementar, el flujo de trabajo se asegura de que `azure.yaml` aparezca en `.agentignore`del agente. azd empaqueta `azure.yaml` junto con el código, a menos que lo excluyas, y el trabajo de producción modifica `azure.yaml` en el espacio de trabajo del ejecutor. Sin la exclusión, un cambio de enrutamiento modificaría el paquete y crearía una versión nueva.

### Promover a producción

`promote-production` espera a que un revisor apruebe. Un revisor puede aprobar horas después del push, así que el trabajo empieza con una comprobación: si `main` tiene una confirmación más reciente que la que compiló esta ejecución, se detiene. Aprueba en su lugar la ejecución más reciente. Después:

1. **Busca la versión que sirve producción actualmente.** Un ejecutor nuevo no tiene estado de azd para el agente, así que el trabajo consulta la API REST de Foundry para averiguar qué versión sirve el punto de conexión. Un 404 significa que es la primera versión.
2. **Fija producción a esa versión.** El punto de conexión sigue la versión más reciente, a menos que un selector de versión indique lo contrario, y `azd deploy` aplica el selector en `azure.yaml`. Así que el trabajo escribe en `azure.yaml`una regla del 100 % para la versión actual y luego ejecuta `azd ai agent endpoint update "$SERVICE" --force --no-prompt` y comprueba el resultado con `azd ai agent endpoint show "$SERVICE" -o json`. No se crea ninguna versión nueva.
3. **Implementa la versión candidata.** `azd deploy --no-prompt` crea la versión nueva. Producción sigue sirviendo la versión fijada.
4. **Prueba la versión candidata** mediante una sesión fijada a una versión. Una sesión fijada permanece en la versión candidata mientras se ejecuta su proceso de cómputo. Después del tiempo de espera por inactividad (15 minutos de forma predeterminada) se reanuda en la versión del punto de conexión.
5. **Promover.** Escribe una regla del 100 % para la versión candidata y vuelve a ejecutar `endpoint update` .
6. **Verificar.** Una solicitud nueva, sin sesión, debe responder desde la versión promovida. La respuesta la indica en `agent_reference.version`.
7. **Vuelve a ejecutar la prueba rápida tal como la ven los clientes**, sin una versión especificada.
8. **Revertir si falla.** Si falla cualquier paso posterior a la promoción, el trabajo vuelve a fijar la versión anterior. Nunca elimina la versión candidata. Consulta [rollback.md](rollback.md).

Hay tres detalles importantes, y la repetición de esta lección observó cada uno de ellos:

- El selector es un valor literal. azd no expande `${VAR}` dentro de `agentEndpoint`, así que el trabajo modifica el archivo en el espacio de trabajo del ejecutor. La modificación nunca se confirma.
- El selector acepta una regla al 100 %. Se rechazó una división en dos reglas con HTTP 400, por lo que las plantillas dirigen todo el tráfico a una sola versión.
- La primera versión no puede someterse a esta comprobación. No hay nada que fijar y el selector predeterminado sirve la versión más reciente. La aprobación y la prueba rápida en ensayo siguen protegiéndola.

## Paso 6: Condiciona las solicitudes de incorporación de cambios a una evaluación

`evaluate-agent.yml` tiene dos trabajos.

**`offline-checks`** se ejecuta para todas las solicitudes de incorporación de cambios, incluidas las de bifurcaciones. Ejecuta las pruebas del agente, valida los casos de prueba rápida, comprueba que la definición de evaluación tenga un objetivo de agente y al menos un evaluador, y falla si el conjunto de datos está vacío, tiene una fila sin `query`o tiene más de `MAX_ROWS` filas. No consume tokens.

**`live-eval`** se ejecuta solo cuando se cumplen todas estas condiciones: la variable del repositorio `AGENT_EVAL_ENABLED` está `true`, la solicitud de incorporación de cambios procede del mismo repositorio, no es un borrador y su autor no es Dependabot. Las solicitudes de incorporación de cambios de bifurcaciones y Dependabot no reciben secretos ni un token OIDC, así que nunca llegan a este trabajo. El trabajo:

1. Implementa el código de la solicitud de incorporación de cambios como un **agente temporal** llamado `<agent>-pr<number>-<run id>`, asignando al servicio un nombre nuevo en la copia de `azure.yaml`del ejecutor. Cada solicitud de incorporación de cambios prueba su propio código y nunca toca el agente real.
2. Ejecuta pruebas rápidas en el agente temporal. Cinco solicitudes económicas demuestran que la implementación funciona antes de que la evaluación consuma tokens de juez.
3. Registra la evaluación con un nombre único para la ejecución, la inicia y espera:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Crea un artefacto de **evidencia** con `evals/evidence.jq`, escribe una tabla de resumen en el trabajo y falla la comprobación si no se supera el umbral.
5. Siempre, incluso si falla o se cancela, elimina la evaluación y el agente temporal:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Cómo funciona la tasa de aprobados

`--fail-on "pass-rate=0.8"` divide las filas aprobadas por el total de filas. Las filas fallidas, con errores y omitidas cuentan en contra de la ejecución, por lo que una fila defectuosa perjudica tanto como una respuesta incorrecta.

La definición en `evals/azure.eval.yaml` usa el evaluador integrado `builtin.relevance` , que puntúa cada respuesta del 1 al 5. Una fila se aprueba cuando su puntuación alcanza el umbral del evaluador, que es 3 a menos que configures `initializationParameters.threshold`. La repetición confirmó que se respeta un umbral por evaluador. El modelo juez procede de `MODEL_DEPLOYMENT`, así que la ejecución no necesita ninguna otra implementación.

Dos detalles hicieron perder tiempo en la repetición:

- **Asigna la respuesta a `{{sample.output_text}}`.** La asignación predeterminada envía a `sample.output_items`, que genera un error en las filas en las que el agente llamó a la herramienta MCP alojada. Las filas con errores cuentan en contra de la tasa de aprobados.
- **Usa el nombre de la evaluación, no su identificador, para la primera ejecución.** `azd ai eval run start` necesita `--eval <name>` y `--path`. El `create` de un ejecutor nuevo siempre crea un grupo de evaluación nuevo, por eso cada ejecución recibe su propio nombre y lo elimina.

### Códigos de salida

Learn indica que el comando termina con 1 tanto si se incumple un umbral de calidad como si ocurre un fallo operativo. En la repetición, azd 1.40.2 con `azure.ai.evaluations` 1.0.0-beta.2 terminó con **2** si se incumplía un umbral de calidad y con **1** si ocurría un error operativo. El flujo de trabajo trata cualquier código de salida distinto de cero como un fallo, así que no depende de la diferencia. Tus propios scripts deberían hacer lo mismo.

### Qué contiene la evidencia

La exportación sin procesar contiene todas las respuestas del agente, un enlace al informe y un nombre de usuario, así que el flujo de trabajo nunca la carga. `evals/evidence.jq` solo copia una lista de elementos permitidos: la configuración de la compuerta, el estado y el número de ejecuciones, el uso de tokens y, para cada fila, la consulta, la versión del agente, el evaluador, la puntuación, el umbral, la etiqueta y un motivo del juez truncado a 300 caracteres. El motivo puede citar algunas palabras de la respuesta, así que trata el artefacto como información confidencial. Se conserva durante 14 días. Los archivos sin procesar se eliminan en el paso de limpieza.

### Ejecuta la compuerta tú mismo

Antes de confiar en CI, ejecuta la compuerta contra tu agente implementado. `evals/azure.eval.yaml` destinos `dev-onboarding`.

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

Toma `<run-id>` de la salida. Pasa el código de salida de la compuerta a `run start` La exportación sin procesar contiene las respuestas completas y un enlace al informe, así que se ignora con git. Elimínala cuando termines. En PowerShell, sustituye `--arg gate_exit`. `export.json` por `"$FOUNDRY_PROJECT_ENDPOINT"` y usa `$env:FOUNDRY_PROJECT_ENDPOINT` Alternativas `cd lesson-13-agent-cicd\evals`.

### Beta (Learn también describe la)

GitHub Action `microsoft/ai-agent-evals` , que recibe los identificadores de agente como (`v3-beta`). Es `name:version`Beta **una etiqueta cambiante, y esta lección no la ejecutó. Si la adoptas, fíjala a un commit revisado, como cualquier otra acción aquí.**, Una nota sobre la API de Evals

### El SDK de Python de OpenAI muestra un aviso de que la API de Evals de la plataforma OpenAI está obsoleta y dejará de funcionar el 30 de noviembre de 2026. Las ejecuciones de evaluación de esta lección seguían funcionando el 10 de diciembre de 2026, y las páginas de Learn para

y la GitHub Action, consultadas ese día, no mencionan la obsolescencia. Esta lección usa `azd ai eval` , la ruta que Learn documenta para las canalizaciones. Vuelve a leer las páginas de Learn en `azd ai eval`Fuentes [antes de basarte en ella, y mantente atento a posibles cambios.](#sources) Protección de ramas

## Protege

en `main` Settings **Branches** > **o en un conjunto de reglas** (Exige una solicitud de incorporación de cambios antes de fusionar, y que Code Owners la apruebe. Añade una):

- entrada para `CODEOWNERS` para que los cambios en el flujo de trabajo requieran la revisión de quienes son responsables de la canalización. `.github/workflows/` Exige las comprobaciones de estado
- Comprobaciones sin conexión **y** Evalúa el agente de la solicitud de incorporación de cambios **Exige que las ramas estén actualizadas antes de fusionar.**.
- Bloquea los envíos forzados y las eliminaciones.
- Un trabajo obligatorio que se

omite **aparece como** y no bloquea la fusión. Así es como las solicitudes de incorporación de cambios desde bifurcaciones, las solicitudes en borrador y una variable `Success` sin definir `AGENT_EVAL_ENABLED` pasan la compuerta en vivo. Para contribuir desde una bifurcación, revisa el cambio y luego envía la rama a tu repositorio para que la solicitud de incorporación de cambios provenga del mismo repositorio y ejecute la compuerta. Considera la ausencia de `AGENT_EVAL_ENABLED` como una compuerta desactivada, no como una aprobación.

## Control de costos

| Medida | Cómo la usan las plantillas |
| --- | --- |
| Filtros de rutas | Ambos flujos de trabajo solo se ejecutan cuando cambia el agente, la evaluación, los casos de prueba rápida o el archivo del flujo de trabajo. |
| Concurrencia | La evaluación cancela una ejecución anterior de la misma solicitud de incorporación de cambios. Los trabajos de implementación se ponen en cola, así que una implementación nunca se interrumpe a mitad de camino. |
| Reglas de omisión | Las solicitudes de incorporación de cambios en borrador, desde bifurcaciones y de Dependabot nunca inician el trabajo en vivo. |
| Un interruptor | El trabajo en vivo permanece desactivado hasta que `AGENT_EVAL_ENABLED` esté `true`. |
| Un límite de filas | `MAX_ROWS` (25) hace que falle el trabajo sin conexión antes de gastar tokens. |
| Conjuntos de datos pequeños | Una evaluación de cinco filas usó entre 10 000 y 12 000 tokens de juez y tardó entre 50 y 75 segundos. |

Las llamadas al juez cuentan para la cuota de tokens por minuto de la implementación, así que dos solicitudes de incorporación de cambios que evalúen al mismo tiempo pueden recibir un HTTP 429 en una implementación pequeña. Si ocurre, usa una implementación aparte para CI. Si un ejecutor falla antes del paso de limpieza, el agente temporal y la evaluación quedan ahí. Busca periódicamente los elementos sobrantes: los agentes se llaman `<agent>-pr<number>-<run id>`y las evaluaciones `pr<number>-<run id>-<attempt>`. Eliminar una evaluación no elimina el conjunto de datos que leyó: tras volver a ejecutar los comandos de esta lección, los conjuntos de datos llamados `eval-data-<timestamp>` que coincidían con `evals/dataset.jsonl` seguían en el proyecto, así que busca y elimina también esos (consulta [Limpieza](#clean-up)). No vuelvas a ejecutar las compuertas de solicitudes de incorporación de cambios según una programación. La evaluación continua de producción es [Lección 12](../lesson-12-production-monitoring/README.md).

## Revertir

`rollback.md` es el procedimiento operativo. En resumen: una reversión es un cambio de enrutamiento, no una nueva implementación. Fija el punto de conexión a la última versión válida con `azd ai agent endpoint update`y luego verifica qué versión responde. No elimines precipitadamente la versión defectuosa. Learn deja claro que eliminar no es revertir.

## Refuerza la canalización

| Práctica | Motivo |
| --- | --- |
| Fija cada acción a un SHA de commit completo, con la versión en un comentario al final | Las etiquetas cambian. Una etiqueta comprometida se ejecuta en tu canalización con tus permisos. |
| Deja que Dependabot actualice las referencias fijadas | Consulta el fragmento de código siguiente. Actualiza el SHA y el comentario a la vez. |
| Activa la directiva del repositorio que exige SHA de commit completos para las acciones | Así, la plataforma rechaza una acción sin fijar en lugar de depender de la revisión. |
| `permissions: {}` al principio y luego para cada trabajo | Un trabajo no recibe nada que no haya solicitado. `id-token: write` aparece solo en los trabajos que inician sesión en Azure. |
| `persist-credentials: false` en el paso de extracción del repositorio | El token del trabajo no queda en el repositorio extraído. |
| Nunca uses `pull_request_target` con código de la solicitud de incorporación de cambios | Se ejecuta con secretos. Estas plantillas usan `pull_request`. |
| Nunca pongas texto `${{ github.event.* }}` dentro de `run:` | Los títulos y nombres de ramas no confiables se convierten en código de shell. Pásalos mediante `env:`. |
| No imprimas `azd env get-values` ni la salida sin procesar de `azd ai agent show` salida | Incluyen identificadores y puntos de conexión. Imprime los dos campos que necesitas. |
| Mantén los identificadores fuera de los bloques de paso `env:` que no puedas ocultar | GitHub imprime los valores `env:` de un paso al principio de su registro, así que las plantillas pasan los identificadores de ejecución mediante archivos en `$RUNNER_TEMP`. |
| Revisa los cambios en `.github/workflows/` mediante Code Owners | Una solicitud de incorporación de cambios del mismo repositorio puede modificar el flujo de trabajo que obtiene acceso a Azure. La aprobación del entorno es el segundo control. `evaluation` Dependabot solo lee los flujos de trabajo en |

, así que primero copia las plantillas. Guarda esto como `.github/workflows/`Solución de problemas `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Síntoma

| Causa | Solución | falla con |
| --- | --- | --- |
| `azure/login` , no hay ningún registro de identidad federada coincidente `AADSTS70021`El asunto OIDC del trabajo no tiene una credencial federada. Los trabajos con | usan un asunto de entorno, y `environment:` no los crea. `azd pipeline config` Añade una credencial para | paso 3 `repo:<owner>/<repo>:environment:<name>` ([no puede obtener un token de ID](#add-the-environment-credentials)). |
| `azure/login` Al trabajo le falta | Añade el permiso solo a ese trabajo. `id-token: write`. | o |
| `azd deploy` falla con un error de autorización `azd ai agent delete` normalmente HTTP 403 (La identidad no tiene el rol Foundry User ni Contributor en el proyecto.) | Asigna ambos roles en el ámbito del proyecto. | falla en un entorno azd nuevo |
| `azd ai agent show` lee valores que | `show` escribe en el entorno azd, y un ejecutor nuevo aún no tiene ninguno. `azd deploy` Ejecuta | después de `show` en el mismo trabajo. `azd deploy` funciona en un entorno nuevo. `azd ai agent endpoint show` sin |
| `azd ai agent doctor` (falla en `--local-only`) Los agentes hospedados están activos **El agente aún no se ha implementado en ese proyecto.** | Ejecuta | . La canalización solo usa `azd deploy`antes de la implementación. `--local-only` «Detenerse si ya se incorporó un commit más reciente» |
| Aprobaste o volviste a ejecutar una ejecución anterior. | Aprueba la ejecución más reciente. Una reversión consiste en volver a fijar, no en volver a ejecutar | rollback.md ([Un caso de prueba rápida falla en](rollback.md)). |
| Puede tratarse de una regresión real o de un cambio en la redacción. `contains_any` | Lee la respuesta en el registro del trabajo, ejecuta el mismo caso desde tu equipo | paso 2 ([y luego corrige las instrucciones o amplía los términos.](#step-2-replay-the-smoke-cases))La evaluación tiene |
| filas `errored` La asignación de respuesta predeterminada da error con las filas de llamadas a herramientas. | Asigna | a `response` falla `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` La primera ejecución necesita el nombre de la evaluación y | Pasa el nombre, como hace el flujo de trabajo. `--path`. | El paso de la compuerta termina con el código 2 |
| Se ha incumplido un requisito de calidad | consulta (Códigos de salida [Lee la tabla de resumen del trabajo y luego corrige el agente o el umbral.](#exit-codes)). | avisa de que no se pudo leer el estado de la extensión |
| `azd ai eval` se ejecutó fuera de un proyecto azd. El aviso no supone ningún problema. | `delete` Ignóralo. Comprueba que la evaluación se haya eliminado. | La evaluación recibe HTTP 429 |
| Se agotó la cuota de la implementación del juez. | Espera y vuelve a ejecutar, aumenta la cuota o usa una implementación aparte para CI. | Error «No se encontraron pruebas |
| de prueba/py»_*.El agente no tiene pruebas unitarias. | Añade pruebas. Una canalización sin pruebas no impone ninguna condición. | Agentes sobrantes llamados |
| El paso de limpieza no se ejecutó. `<agent>-pr<number>-<run id>` | Elimínalos en el portal de Foundry. | Limpieza |

## Si creaste una canalización real para practicar, elimina lo que hayas creado:

El primer comando elimina el agente que el

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

servicio en `dev-onboarding` describe, con todas sus versiones. Ejecútalo en la carpeta del agente: azd busca el nombre del servicio en `azure.yaml` , así que se rechaza un nombre de agente distinto del nombre del servicio. Añade `azure.yaml`para eliminar una versión. `--version <number>` elimina la evaluación y sus ejecuciones, no el conjunto de datos que leyó. Los conjuntos de datos llamados `azd ai eval delete` cuyas filas coincidan con tu `eval-data-<timestamp>` permanecen en el proyecto, así que enuméralos y elimínalos también. Los comandos de conjuntos de datos provienen de la extensión Beta independiente, y `evals/dataset.jsonl` Lección 9 `azure.ai.dataset` muestra cómo instalarla, cuáles son los comandos y por qué conviene comprobar las filas de un conjunto de datos antes de eliminarlo por prefijo. Luego elimina los entornos en [Settings](../lesson-9-agent-optimizer/README.md#clean-up) Environments **y la variable** > **, y quita los flujos de trabajo que copiaste. Al eliminar el registro de la aplicación, también se eliminan sus credenciales federadas.** Qué se valida `AGENT_EVAL_ENABLED` Verificado el 10 de diciembre de 2026 con azd 1.40.2,

## 1.3.1 y

1.0.0-beta.2 `azure.ai.agents` Beta `azure.ai.evaluations` Ejecutar en vivo (**en un proyecto desechable de Microsoft Foundry, ejecutando manualmente los comandos de los flujos de trabajo con una identidad de desarrollador:**).

**Adoptar el** de la Lección 4 en una carpeta de prueba con

- , y luego `azure.yaml` Los cinco casos de prueba rápida `azd ai agent init --template`5 de 5 aprobados `azd deploy --no-prompt`.
- , tanto mediante el script ejecutor de (Paso 2)como con la solicitud simple de [, en bash y PowerShell.](#step-2-replay-the-smoke-cases) Fijar el punto de conexión a una versión, implementar una versión nueva, promoverla, comprobar la versión servida mediante [`rollback.md`](rollback.md), revertir y
- El cambio de `agent_reference.version`: el propio `azd ai agent delete --version`.
- de la Lección 4 coloca `.agentignore` en el paquete de código. Al excluir `.agentignore`, `azd package` , cambiar el selector de versión y ejecutar `azure.yaml` de nuevo no creó ninguna versión nueva. `azure.yaml` La compuerta de evaluación: `azd deploy --no-prompt` , y
- , incluidos el filtro de evidencia, un umbral por evaluador y los códigos de salida. `create`, `run start`, `run show --wait --fail-on`, `run output export`El flujo que crea un agente temporal por solicitud de incorporación de cambios, con limpieza. `delete`7 aprobados, 0 fallidos, 8 omitidos
- La exportación sin procesar contiene todas las respuestas del agente, un enlace al informe y un nombre de usuario, así que el flujo de trabajo nunca la carga.
- `azd ai agent doctor --local-only` (solo copia una lista de elementos permitidos: la configuración de la compuerta, el estado y el número de ejecuciones, el uso de tokens y, para cada fila, la consulta, la versión del agente, el evaluador, la puntuación, el umbral, la etiqueta y un motivo del juez truncado a 300 caracteres. El motivo puede citar algunas palabras de la respuesta, así que trata el artefacto como información confidencial. Se conserva durante 14 días. Los archivos sin procesar se eliminan en el paso de limpieza.).

**Verificado sin conexión:** `tests/test_agent_cicd.py` analiza ambos flujos de trabajo y comprueba las fijaciones, los permisos, los desencadenadores, los casos de prueba rápida, los archivos de evaluación, el filtro de evidencias y los comandos y opciones de este README. `actionlint` La versión 1.7.12 no informó de ningún problema con ShellCheck en ninguna de las dos plantillas.

**No ejecutado:**

- Una ejecución de flujo de trabajo hospedada en GitHub, por lo que no se han probado las aprobaciones del entorno, el inicio de sesión con OIDC desde un ejecutor, el comportamiento de la simultaneidad mientras un trabajo espera la aprobación ni la carga de artefactos.
- `azd pipeline config` y `az ad app federated-credential create`. Sus descripciones proceden del texto de ayuda y del código fuente de azd.
- La `microsoft/ai-agent-evals` acción.
- El conjunto mínimo de roles de Azure. La repetición usó una identidad de desarrollador.
- Si al eliminar un agente también se elimina su identidad de agente de Entra.
- Proyectos separados de ensayo y producción. La repetición usó un proyecto para ambas etapas.

## Fuentes

- [Configurar CI/CD para agentes hospedados con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (versión preliminar)
- [Configurar CI/CD para un agente hospedado](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [Cómo ejecutar una evaluación en GitHub Action](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (versión preliminar)
- [Ejecutar evaluaciones de agentes con la CLI de azd](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (versión preliminar)
- [Información general sobre la extensión de evaluaciones de Microsoft Foundry](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Promover agentes hospedados a producción con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Administrar agentes hospedados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Ciclo de vida del desarrollo de agentes en Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Agentes hospedados en Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Calendario de retiro de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Autenticarse en Azure desde GitHub Actions mediante OpenID Connect](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Explorar la compatibilidad de Azure Developer CLI con CI/y CD](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Notas de la versión de azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Acerca del refuerzo de seguridad con OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Administrar entornos para la implementación](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referencia de uso seguro](https://docs.github.com/en/actions/reference/security/secure-use)
- [Mantener las acciones actualizadas con Dependabot](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Usar condiciones para controlar la ejecución de trabajos](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) y [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Pasos siguientes

- Supervisa el agente después de su lanzamiento: [Lección 12: supervisión de producción](../lesson-12-production-monitoring/README.md).
- Mejora el agente a partir de sus trazas antes del próximo lanzamiento: [Lección 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Ejecuta trabajos programados en tu agente: [Lección 10: rutinas](../lesson-10-routines/README.md).
- Dale memoria y habilidades al agente: [Lección 14: memoria y habilidades](../lesson-14-memory-and-skills/README.md).
- Revisa la implementación: [Lección 4](../lesson-4-agentdeployment/README.md) y [Lección 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->