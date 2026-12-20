# Revertir un agente hospedado

Una versión de un agente hospedado es inmutable y los números de versión nunca se reutilizan. Por tanto, una reversión es un **cambio de enrutamiento**: que consiste en apuntar el endpoint del agente a la última versión que funcionaba. No se vuelve a compilar ni a implementar nada, y la versión defectuosa sigue disponible para el diagnóstico.

> **Estado:** comprobado el 10 de diciembre de 2026 con azd 1.40.2 y la `azure.ai.agents` extensión 1.3.1. Algunas partes de la guía de Learn para CI/CD de agentes hospedados están marcadas como **(en versión preliminar)**, por lo que los comandos y resultados pueden cambiar. Este runbook forma parte de [Lección 13](README.md).

## Antes de empezar

Necesitas tres cosas:

- El **nombre del agente** (el `name` del servicio en `azure.yaml`) y el **nombre del servicio** (la clave bajo `services:`). En la lección, ambos son `dev-onboarding` . Los `azd ai agent` comandos usan el nombre del servicio. azd se detiene con `no azure.ai.agent service named '<agent-name>' found in azure.yaml` si le das un nombre de agente distinto del nombre del servicio. Las URL de solicitud de abajo usan el nombre del agente.
- El **número de la última versión que funcionaba**. El resumen del trabajo de la ejecución fallida lo muestra como `Previous version`. También puedes consultarlo en el portal de Foundry.
- El entorno de azd para la etapa que estás corrigiendo, creado con `azd env new` o seleccionado con `azd env select <environment>`, y credenciales de inicio de sesión para el proyecto.

## 1. Fija el endpoint en la versión que funcionaba

El endpoint sirve la versión más reciente, a menos que un selector de versión indique lo contrario. Añade un selector al servicio en `azure.yaml`. Usa un número de versión literal, una sola regla y el 100 % del tráfico. azd no expande las referencias `${VAR}` dentro de este bloque.

```yaml
services:
  dev-onboarding:
    agentEndpoint:
      versionSelector:
        versionSelectionRules:
          - type: FixedRatio
            agentVersion: "3"
            trafficPercentage: 100
```

Aplícalo. Esto no crea una versión nueva:

```bash
azd ai agent endpoint update dev-onboarding --force --no-prompt
```

El paso de la canalización **Restaurar la versión anterior** hace lo mismo automáticamente si falla un paso posterior a la promoción, y muestra una advertencia. Ese paso solo restaura la versión anterior. Nunca elimina la versión candidata.

## 2. Comprueba qué sirve el endpoint

Vuelve a consultar el selector. El resultado debe mostrar una regla para la versión que funcionaba, con el 100 %:

```bash
azd ai agent endpoint show dev-onboarding -o json
```

Después, confírmalo con una solicitud real. Envía una **sin** sesión, porque una sesión fijada a una versión permanece en esa versión mientras se ejecuta su proceso de cómputo. La respuesta indica en `agent_reference.version`:

**bash**

```bash
token="$(az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv)"
curl --silent --show-error --fail-with-body --max-time 300 \
  --header @- --header 'Content-Type: application/json' \
  --data '{"input":"Reply with one short sentence."}' \
  "$FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1" \
  <<< "Authorization: Bearer $token" | jq -r '.agent_reference.version'
```

**PowerShell**

```powershell
$token = az account get-access-token --resource https://ai.azure.com/ --query accessToken --output tsv
$uri = "$env:FOUNDRY_PROJECT_ENDPOINT/agents/dev-onboarding/endpoint/protocols/openai/responses?api-version=v1"
$reply = Invoke-RestMethod -Method Post -Uri $uri -Headers @{ Authorization = "Bearer $token" } `
  -ContentType "application/json" -Body '{"input":"Reply with one short sentence."}' -TimeoutSec 300
$reply.agent_reference.version
```

Por último, vuelve a ejecutar los casos de prueba de humo del mismo modo que lo hace la canalización ([Paso 2 de la lección](README.md#step-2-replay-the-smoke-cases)). No envían ninguna versión, así que prueban la ruta que usan tus clientes.

## 3. Averigua quién sigue usando la versión defectuosa

- **Las solicitudes nuevas** siguen el endpoint, por lo que llegan a la versión que funciona en cuanto la actualización se completa correctamente.
- **Las sesiones fijadas a una versión** siguen ejecutándose en ella. Una vez transcurrido el tiempo de espera por inactividad (15 minutos de forma predeterminada) la sesión se reanuda en la versión del endpoint.

## 4. Corrígelo definitivamente

Volver a fijar la versión es una solución provisional. Cuando conozcas la causa, implementa la corrección mediante la canalización:

1. Revierte o corrige el cambio en `main`. La canalización implementará entonces una versión **nueva** , fijará producción en la versión activa en ese momento, probará la versión candidata y la promoverá tras la aprobación.
2. No vuelvas a ejecutar el flujo de trabajo de una confirmación anterior. Su primer paso se detiene intencionalmente cuando `main` hay una confirmación más reciente, para que una ejecución obsoleta nunca pueda sobrescribir una versión más reciente.
3. Anota el número de versión y el motivo en el registro de versiones (la solicitud de incorporación de cambios o un issue). Una fijación manual no se guarda en git, porque la canalización modifica `azure.yaml` solo la copia del ejecutor.

## Elimina una versión defectuosa solo como limpieza

Eliminar una versión no es una reversión, porque no cambia lo que sirve el endpoint. Cuando el endpoint esté fijado de forma segura y ya no necesites la versión, elimina únicamente esa versión:

```bash
azd ai agent delete dev-onboarding --version 4 --force --no-prompt
```

Sin `--version`, el comando elimina todo el agente y todas sus versiones. `--force` finaliza las sesiones activas y es necesario dar el consentimiento cuando se ejecuta con `--no-prompt`.

## Cuando la ruta no cambia

| Síntoma | Causa probable | Qué hacer |
| --- | --- | --- |
| `endpoint update` te pide que confirmes un cambio | azd solicita tu consentimiento para un cambio que rompe la compatibilidad. `--force` omite la confirmación. | Lee el mensaje y luego pasa `--force` si el cambio es el que pretendes realizar. |
| `endpoint show` sigue mostrando la versión defectuosa | La regla no se guardó en el `azure.yaml` que leyó azd. | Comprueba que estés en la carpeta del agente y que el nombre del servicio coincida; después, vuelve a actualizar. |
| Las solicitudes siguen procediendo de la versión defectuosa | El llamante está usando una sesión fijada a esa versión. | Inicia una sesión nueva o espera a que venza el tiempo de espera por inactividad. |
| `azd ai agent show` falla | Lee valores que `azd deploy` escribe en el entorno de azd, y este entorno todavía no tiene ninguno. | Usa `azd ai agent endpoint show`. Funciona en un entorno recién creado. |
| La canalización no restauró la versión | El error ocurrió antes de la promoción, así que producción nunca cambió de versión. | No hay nada que hacer. Comprueba el endpoint para asegurarte. |

## Ver también

- [Lección 13: Implementar agentes con CI/CD](README.md)
- [Administrar agentes hospedados](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Promover agentes hospedados a producción con Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Descargo de responsabilidad**:
Este documento ha sido traducido utilizando el servicio de traducción automática [Co-op Translator](https://github.com/Azure/co-op-translator). Aunque nos esforzamos por la precisión, tenga en cuenta que las traducciones automatizadas pueden contener errores o inexactitudes. El documento original en su idioma nativo debe considerarse la fuente autorizada. Para información crítica, se recomienda una traducción profesional humana. No somos responsables de cualquier malentendido o interpretación errónea que surja del uso de esta traducción.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->