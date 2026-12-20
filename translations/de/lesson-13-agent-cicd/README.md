# Lektion 13: Agents mit CI/CD ausliefern/CD

In den Lektionen 4 und 5 haben Sie den Developer-Onboarding-Agenten manuell bereitgestellt mit `azd deploy`. Das funktioniert für eine erste Version. Für die zehnte nicht: Niemand weiß mehr, welche Version live ist, niemand führt die Prüfungen erneut aus, und eine fehlerhafte Prompt-Änderung erreicht die Benutzer, bevor sie jemand liest.

In dieser Lektion richten Sie eine Pipeline für denselben Agenten ein. Jeder Pull Request wird ausgewertet. Jeder Merge wird erstellt, getestet, in der Staging-Umgebung bereitgestellt, einem Smoke-Test unterzogen und erst nach der Freigabe durch eine Person in die Produktion übernommen. Sie erhalten zwei sofort einsatzbereite GitHub-Actions-Workflows, eine Smoke-Test-Datei, die Sie auf Ihrem Laptop erneut ausführen können, eine kleine Evaluierung und ein Rollback-Handbuch.

> **Status:** geprüft am 10. Dezember 2026. Die `azd ai eval` Befehlserweiterung (Version `azure.ai.evaluations` 1.0.0-beta.2) und die `microsoft/ai-agent-evals` GitHub Action befinden sich in der **Betaphase**, und Teile der Learn-Anleitung zu CI/CD für gehostete Agents sind als **(Vorschau)**. gekennzeichnet. Befehle und Ausgaben können sich ändern. Die Learn-Seiten sind unter [Quellen](#sources).

> **Was validiert wurde:** die Offline-Tests in `tests/test_agent_cicd.py` und `actionlint` prüfen beide Workflow-Vorlagen. Die von den Workflows ausgeführten Befehle wurden manuell anhand eines temporären Microsoft-Foundry-Projekts mit azd 1.40.2 und `azure.ai.agents` 1.3.1. **Es wurde kein Workflow auf GitHub-Runnern ausgeführt, und `azd pipeline config` wurde nicht ausgeführt.** Die vollständige Liste finden Sie unter [Was validiert wurde](#what-is-validated).

## Lernziele

Nach dieser Lektion können Sie:

- erklären, wie sich die Auslieferung eines Agenten von der einer gewöhnlichen App unterscheidet.
- eine kennwortlose Anmeldung von GitHub bei Azure einrichten (OIDC)und genau wissen, was `azd pipeline config` erstellt.
- Pull Requests mit einer Bestehensquote der Evaluierung von `azd ai eval`.
- an die Staging-Umgebung bereitstellen, einem Smoke-Test unterziehen und erst nach einer Freigabe in die Produktion übernehmen, ohne Datenverkehr an eine ungeprüfte Version zu senden.
- ein Rollback durchführen, indem Sie den Endpunkt auf eine bewährte Version verweisen lassen.
- die Pipeline kostengünstig und sicher für Pull Requests aus Forks halten und sie gegen Angriffe auf die Lieferkette absichern.

## Voraussetzungen

| Sie benötigen | Warum |
| --- | --- |
| den gehosteten Agenten aus Lektion 4, mindestens einmal bereitgestellt | Die Pipeline stellt `lesson-4-agentdeployment/hosted-agent`. |
| [Evaluierungen aus Lektion 3](../lesson-3-agent-evals/README.md) (Evaluierungen) | Die Schranke nutzt erneut die Idee von durch einen Judge bewerteten Evaluatoren. |
| ein GitHub-Repository, das Sie verwalten können, mit Umgebungen | Umgebungen enthalten die Freigaben und Variablen für die einzelnen Phasen. Im GitHub-Free-Tarif sind Umgebungen nur für öffentliche Repositorys verfügbar. |
| Azure Developer CLI (`azd`) Version 1.40.2 oder höher | Die Vorlagen legen die Version auf 1.40.2 fest. |
| die `azure.ai.agents` Erweiterung (1.3.1) | Installieren Sie sie mit `azd extension install azure.ai.agents --version 1.3.1`. |
| die `azure.ai.evaluations` Erweiterung (**Beta**, Version 1.0.0-beta.2) | Installieren Sie sie mit `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Das `microsoft.foundry` Erweiterungspaket enthält sie nicht, daher müssen Sie sie ausdrücklich installieren. |
| Python 3.13 | Die Tests des Agenten aus Lektion 4 werden in CI mit Version 3.13 ausgeführt. |
| GitHub CLI (`gh`) | Legt Variablen fest und überprüft die Action-Pins. |
| `jq` und `yq` (optional) | Führen Sie die Workflow-Schritte auf Ihrem Computer erneut aus. Die Vorlagen verwenden die bereits auf GitHub-Runnern installierten Kopien. |
| Berechtigung zum Erstellen einer Microsoft-Entra-App-Registrierung und zum Zuweisen von Rollen für das Foundry-Projekt | OIDC benötigt eine Identität für die Pipeline. Wenden Sie sich an einen Administrator, wenn Sie diese nicht erstellen können. |

Die Vorlagen lesen den Namen der Modellbereitstellung aus der `MODEL_DEPLOYMENT` Variablen, und der Kurs verwendet `gpt-5.1` für den Chat und für den Judge der Evaluierung. Modelle werden nach einem veröffentlichten Zeitplan außer Betrieb genommen. Prüfen Sie daher den [Zeitplan für die Außerbetriebnahme von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) bevor Sie eine Bereitstellung für eine Pipeline auswählen, die monatelang ausgeführt wird.

## Wie sich die Auslieferung von Agents von der App-Auslieferung unterscheidet

Eine Agent-Pipeline durchläuft dieselben Phasen wie jede andere: Erstellen, Testen, Bereitstellen, Veröffentlichen. Der Unterschied besteht darin, was jede Phase zusichern kann.

| Aspekt | Gewöhnliche App-Pipeline | Agent-Pipeline |
| --- | --- | --- |
| Was ein bestandener Test bedeutet | Gleiche Eingabe, gleiche Ausgabe. Sie prüfen auf Gleichheit. | Derselbe Prompt führt jedes Mal zu einer anderen Formulierung. **Smoke-Testfälle** verwenden ungefähre, nicht zwischen Groß- und Kleinschreibung unterscheidende Teilzeichenfolgen, um nachzuweisen, dass der Agent aktiv und innerhalb seines Zuständigkeitsbereichs ist. Eine **Evaluierung** bewertet die Qualität: Ein Judge-Modell bewertet Antworten anhand eines Datensatzes, und die Schranke ist eine Bestehensquote, nicht „alles grün“. |
| Was sich ohne Commit ändert | Fast nichts: Abhängigkeiten sind gesperrt. | Die Modellbereitstellung (Versionen werden außer Betrieb genommen, Kontingente ändern sich), Tool-Endpunkte und der Inhalt von Vektorspeichern. Derselbe Commit kann sich nächste Woche anders verhalten. Führen Sie daher auch regelmäßig Prüfungen aus ([Lektion 12](../lesson-12-production-monitoring/README.md)). |
| Bereitstellung und Veröffentlichung | Die Bereitstellung ist die Veröffentlichung. | `azd deploy` erstellt eine neue, unveränderliche Agent **Version**. Der Endpunkt des Agenten stellt standardmäßig die neueste Version bereit, sofern Sie keine Version festlegen. Die Veröffentlichung ist eine Routing-Änderung, daher legen Sie zuerst die Produktionsversion fest. |
| Rollback | Den alten Build erneut bereitstellen. | Den Endpunkt auf eine ältere Version verweisen lassen. Versionen bleiben bestehen, bis Sie sie löschen, und Versionsnummern werden nie wiederverwendet. |
| Identitäten | Eine Bereitstellungsidentität. | Die Pipeline-Identität führt die Bereitstellung durch. Die eigene Identität jedes Agenten ruft zur Laufzeit Modelle und Tools auf. Weisen Sie jedem nur die benötigten Rollen zu. |
| Umgebungen | Oft eine App mit mehreren Slots. | Learn empfiehlt ein Foundry-Projekt pro Umgebung. |
| Kosten eines Testlaufs | CPU-Minuten. | Auch Modelltoken. Eine Evaluierung mit fünf Zeilen verbrauchte etwa 10.000 bis 12.000 Judge-Token und dauerte bei der Wiederholung für diese Lektion ungefähr eine Minute. |

## Inhalt dieser Lektion

| Pfad | Inhalt |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push auf `main`: erstellen und testen, in der Staging-Umgebung bereitstellen, Smoke-Test durchführen und nach einer Freigabe in die Produktion übernehmen. |
| `workflows/evaluate-agent.yml` | Pull-Request-Schranke: Offline-Prüfungen für alle, Live-Evaluierung für Pull Requests aus demselben Repository. |
| `smoke-cases.json` | Fünf erneut ausführbare Smoke-Testfälle im Format des Smoke-Workflows des Kurses. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Evaluierungsdefinition und Datensatz mit fünf Zeilen. |
| `evals/evidence.jq` | Erstellt das Evidenzartefakt anhand einer Zulassungsliste, sodass Antworten des Agenten den Lauf nie verlassen. |
| `rollback.md` | Das Rollback-Handbuch. |

Die Workflows befinden sich in diesem Ordner, nicht in `.github/workflows/`, damit sie niemals im Kurs-Repository ausgeführt werden. Kopieren Sie sie in Ihr eigenes Repository, um sie zu verwenden ([Schritt 5](#step-5-copy-and-adapt-the-templates)).

## Die Pipeline auf einen Blick

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Schranke | Ort | Die Pipeline wird angehalten, wenn |
| --- | --- | --- |
| Unit-Tests | `build-test`, `offline-checks` | Ein Agententest fehlschlägt oder der Agent keine Tests hat. |
| `azd ai agent doctor --local-only` | `build-test` | Die Projektdefinition oder die Paketierungsdateien fehlerhaft sind. Keine Azure-Anmeldung. |
| Smoke-Testfälle | `deploy-staging`, `promote-production` | Eine bereitgestellte Version nicht antwortet oder ihren Zuständigkeitsbereich verlässt. |
| Bestehensquote der Evaluierung | `live-eval` | Weniger als 80 Prozent der Zeilen bestehen. |
| Umgebungsfreigabe | `evaluation`, `production` | Ein erforderlicher Prüfer nicht zugestimmt hat. |
| Prüfung der bereitgestellten Version | `promote-production` | Der Endpunkt nicht die soeben übernommene Version bereitstellt. |

## Schritt 1: Prüfungen auf Ihrem Computer ausführen

Führen Sie aus, was der `build-test` Job ausführt, damit Sie von einer roten Pipeline nicht überrascht werden.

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

Führen Sie dann die Offline-Projektprüfung aus. Sie erfordert keine Anmeldung: Platzhalterwerte stehen stellvertretend für das Foundry-Projekt.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Der Befehl wird mit 0 beendet, wenn mindestens eine Prüfung bestanden wurde und keine fehlschlug, mit 1, wenn eine Prüfung fehlschlug, und mit 2, wenn alle Prüfungen übersprungen wurden. `azd env new` macht die neue Umgebung zur Standardumgebung. Löschen Sie daher nach Abschluss den `.azure/offline` Ordner und führen Sie `azd env select <your-environment>` aus, um zu Ihrer eigenen Umgebung zurückzukehren.

## Schritt 2: Smoke-Testfälle erneut ausführen

`smoke-cases.json` hat dasselbe Format wie die Datei, die der Smoke-Workflow des Kurses verwendet. Jeder Testfall sendet einen Prompt an den Responses-Endpunkt des Agenten und prüft die Antwort:

| Assertion | Bedeutung |
| --- | --- |
| `status` | Der HTTP-Status muss übereinstimmen. |
| `contains_any` | Mindestens eines der Wörter muss vorkommen. |
| `contains_all` | Jedes Wort muss vorkommen. |
| `contains_none` | Keines der Wörter darf vorkommen. |

Beim Abgleich wird die Groß- und Kleinschreibung ignoriert, sodass unterschiedliche Formulierungen des Agenten zulässig sind. `save_response_id_as` und `use_previous_response_id` verketten zwei Gesprächsrunden. So `threading-turn-2` prüft, ob sich der Agent daran erinnert, was Sie gesagt haben.

Halten Sie die Anzahl der Smoke-Testfälle gering, damit sie kostengünstig bleiben. Sie weisen nach, dass der Agent aktiv und innerhalb seines Zuständigkeitsbereichs ist. Die Evaluierung bewertet die Qualität.

Die Pipeline führt diese Fälle mit der `JFolberth/ai-smoketest` Action aus. Sie können dasselbe Runner-Skript, auf denselben Commit festgelegt, auf Ihrem Laptop ausführen. Stellen Sie zuerst den Agenten bereit und lesen Sie die erstellte Version ab:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Die `show` Ausgabe enthält IDs. Lesen Sie daher nur die benötigten Felder aus: `name`, `version` und `status`.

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

Ersetzen Sie `--agent-version 1` durch die gemeldete Version `show` . Lassen Sie das Flag weg, um die vom Endpunkt bereitgestellte Version zu testen. Setzen Sie `FOUNDRY_PROJECT_ENDPOINT` auf `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Löschen Sie `smoke-tests.py` , wenn Sie fertig sind. Es handelt sich um eine heruntergeladene Kopie, nicht um einen Bestandteil der Lektion.

## Schritt 3: GitHub ohne Secret bei Azure anmelden lassen

OpenID Connect (OIDC) ermöglicht es einem Workflow, ein kurzlebiges GitHub-Token gegen ein Azure-Token einzutauschen. Sie speichern kein Kennwort. Azure vertraut einer **Verbundanmeldeinformation** , die festlegt: Token aus diesem Repository mit diesem Betreff dürfen als diese App handeln. Die `azure/login` Action führt den Austausch durch. `azd config set auth.useAzCliAuth true` lässt azd anschließend dieselbe Azure-CLI-Sitzung verwenden.

Sie haben zwei Möglichkeiten, die Identität zu erstellen:

| | `azd pipeline config` | Manuell (Portal oder `az`) |
| --- | --- | --- |
| Aufwand | Ein interaktiver Befehl. | Mehr Schritte. |
| Rollen | Weist standardmäßig Contributor und User Access Administrator zu. `--principal-role` ändert die Rollen. | Sie weisen die von Learn aufgeführten Rollen zu: **Foundry User** und **Contributor** für das Foundry-Projekt. |
| Verbundanmeldeinformationen | Nur Betreffzeilen für Branches und Pull Requests. | Eine für jeden verwendeten Betreff, einschließlich Umgebungen. |
| Variablen | Schreibt Repositoryvariablen. | Sie tragen sie selbst ein. |
| Geeignet für | Lernen in einem Sandbox-Abonnement. | Gemeinsam genutzte und Produktionsabonnements. |

### Was `azd pipeline config` ausführt

`azd pipeline config` ist interaktiv. Der Befehl kann nicht mit `--no-prompt`ausgeführt werden, selbst wenn azd in CI den Modus ohne Eingabeaufforderungen automatisch aktiviert. Da dadurch Ihr Mandant geändert wird, wurde er in dieser Lektion **nicht** ausgeführt. Die folgende Beschreibung stammt aus der Befehlshilfe und dem Quellcode von azd 1.40.2.

```bash
azd pipeline config
```

Der Befehl:

1. erstellt oder verwendet erneut (`--principal-id`, `--principal-name`), eine Microsoft-Entra-App-Registrierung und einen Dienstprinzipal.
2. Weist ihr Rollen zu. Standardmäßig sind dies Contributor und User Access Administrator für Ihr Abonnement – deutlich mehr, als eine Bereitstellungspipeline benötigt.
3. Fügt Verbundanmeldeinformationen mit dem Aussteller `https://token.actions.githubusercontent.com` und der Zielgruppe `api://AzureADTokenExchange`hinzu. Die Betreffzeilen sind `repo:<owner>/<repo>:pull_request`, Ihr aktueller Branch und `main`.
4. Legt Repository- **variablen**, fest, keine Secrets: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` und `AZURE_CLIENT_ID`. Diese IDs sind keine Anmeldeinformationen. Secrets stammen ausschließlich aus `pipeline.secrets` in `azure.yaml`.
5. Fügt eine Starter- `.github/workflows/azure-dev.yml` hinzu, sofern Ihr Repository noch keine enthält. Sie ist nicht fest auf eine Version festgelegt und hat eine Anweisung auf oberster Ebene `id-token: write`, verwenden Sie daher stattdessen die Vorlagen aus dieser Lektion.

Es erstellt **keine** föderierten Anmeldedaten für GitHub-Umgebungen. Wenn Sie eine ältere azd-Version verwendet haben und Ihre Bicep- oder Terraform-Parameter Anführungszeichen, umgekehrte Schrägstriche oder Zeilenumbrüche enthalten, führen Sie den Vorgang nach dem Upgrade auf azd 1.40.2 erneut aus, da sich in dieser Version geändert hat, wie diese Werte gespeichert werden (siehe die Versionshinweise unter [Quellen](#sources)).

Verwenden Sie nicht `--auth-type client-credentials` für diese Pipeline. Sie erstellt ein langlebiges Secret – genau das, was OIDC vermeidet.

### Umgebungsanmeldedaten hinzufügen

Ein Job, der `environment:` erhält den OIDC-Betreff `repo:<owner>/<repo>:environment:<name>`. Jede der drei Umgebungen in den Vorlagen benötigt eigene föderierte Anmeldedaten:

| Job | Umgebung | Betreff |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Speichern Sie dies unter `credential-production.json`, und wiederholen Sie den Vorgang für die beiden anderen Umgebungen mit jeweils eigenem Namen und Betreff. Dieser Schritt wurde für die Lektion nicht ausgeführt:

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

Weisen Sie der Identität dann die Rollen zu, die Learn für die Codebereitstellung aufführt: **Foundry User** und **Contributor**, im Foundry-Zielprojekt. Beschränken Sie die Rollenzuweisung auf das Projekt, nicht auf das Abonnement. Containerbereitstellungen benötigen zusätzliche Azure Container Registry-Rollen. Verwenden Sie für die Produktion ein separates Foundry-Projekt und idealerweise eine separate Identität.

## Schritt 4: Umgebungen und Variablen erstellen

Erstellen Sie die Umgebungen unter **Einstellungen** > **Umgebungen**:

| Umgebung | Verwendung | Schutz |
| --- | --- | --- |
| `evaluation` | Die Live-Auswertung des Pull Requests | Erforderliche Prüfer. Ein Pull Request aus demselben Repository kann die Workflow-Datei ändern. Diese Genehmigung verhindert daher, dass ungeprüfter Code Zugriff auf Azure erhält. |
| `staging` | In Staging bereitstellen | Bereitstellungsbranches: `main` nur. |
| `production` | In die Produktion übernehmen | Erforderliche Prüfer (bis zu sechs), **Selbstprüfung verhindern**, Bereitstellungsbranches: `main` nur. |

Die `environment:` Einstellung eines Jobs bestimmt, welche Variablen und Secrets der Umgebung er liest. Secrets der Umgebung stehen einem Job erst zur Verfügung, nachdem seine Genehmigungen erteilt wurden. Deshalb lesen die Vorlagen die Foundry-Werte aus der jeweiligen Umgebung. Die einzige Ausnahme ist `AGENT_EVAL_ENABLED`: Die `live-eval` des Jobs `if:` wird ausgewertet, bevor die Umgebung feststeht. Diese Option muss daher eine **Repository-** Variable sein.

Fügen Sie diese Variablen zu **jeder** Umgebung hinzu, jeweils mit den zugehörigen Werten. Verwenden Sie `gh variable set` oder die Einstellungsseite:

| Name | Wert |
| --- | --- |
| `AZURE_CLIENT_ID` | Die Anwendungs- (Client-) ID der App-Registrierung. |
| `AZURE_TENANT_ID` | Ihre Entra-Mandanten-ID. |
| `AZURE_SUBSCRIPTION_ID` | Das Abonnement, in dem sich das Foundry-Projekt befindet. |
| `AZURE_LOCATION` | Die Region des Projekts, zum Beispiel `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Die Azure-Ressourcen-ID des Projekts, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Der Name der Modellbereitstellung in diesem Projekt, zum Beispiel `gpt-5.1`. |
| `VECTOR_STORE_ID` | Der Vektorspeicher, den der Agent aus Lektion 4 durchsucht. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Aktivieren Sie dann die Live-Auswertung. Sie ist deaktiviert, bis Sie diese Repository-Variable festlegen:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Secrets oder Variablen?

| Wert | Speichern als | Warum |
| --- | --- | --- |
| Client-, Mandanten- und Abonnement-IDs | Variable (oder als Umgebungs-Secret, falls Ihre Organisation dies bevorzugt) | Sie identifizieren die Identität. Sie sind keine Anmeldedaten: Der Betreff der föderierten Anmeldedaten bestimmt, wer sich anmelden kann. Die Vorlagen lesen `secrets.X || vars.X`, daher ist beides möglich. |
| Foundry-Endpunkt, Projekt-ID, Modellname | Variable | Konfiguration. |
| Passwörter, Schlüssel, Client-Secrets | Nirgendwo. | OIDC macht sie überflüssig. Falls Sie eines hinzufügen, speichern Sie es als Umgebungs-Secret und geben Sie es niemals aus. |

## Schritt 5: Vorlagen kopieren und anpassen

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

Ändern Sie Folgendes, bevor Sie pushen:

| Stelle | Was |
| --- | --- |
| `env:` am Anfang jeder Datei | `AGENT_DIR`, `SERVICE` (den Dienstnamen in `azure.yaml`), `SMOKE_CASES`und die festgelegten Versionen. |
| `paths:` Filter | Filter können nicht auf `env`zugreifen. Ändern Sie daher auch die fest codierten Pfade. |
| `PASS_RATE`, `MAX_ROWS` | Den Schwellenwert des Gates und die Obergrenze für die Dataset-Größe in `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` sowie Ihr eigenes Dataset. |

Jede Aktion in den Vorlagen ist auf eine vollständige Commit-SHA festgelegt; die Version steht in einem nachgestellten Kommentar. Überprüfen Sie jeden Pin selbst. Der Befehl gibt den Commit aus, auf den das Tag verweist:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Für `actions/checkout` bei `v7.0.1` wird `3d3c42e5aac5ba805825da76410c181273ba90b1`ausgegeben, der Wert in den Vorlagen.

## Funktionsweise des Bereitstellungs-Workflows

`deploy-hosted-agent.yml` wird bei einem Push ausgeführt, der `main` den Agenten, die Smoke-Testfälle oder den Workflow ändert, sowie auf Abruf. Die Berechtigungen der obersten Ebene `permissions` sind leer. Jeder Job fordert nur die Berechtigungen an, die er benötigt; nur die beiden Bereitstellungsjobs erhalten `id-token: write`.

### Erstellen und testen

`build-test` hat keinen Azure-Zugriff. Der Job installiert die Abhängigkeiten des Agenten, führt dessen Einheitentests aus (und schlägt fehl, wenn keine vorhanden sind, denn eine Pipeline ohne Tests setzt nichts unter Kontrolle), validiert `smoke-cases.json` mit `jq`und führt anschließend `azd ai agent doctor --local-only` mit Platzhalterwerten aus.

### In Staging bereitstellen

`deploy-staging` wird in der `staging` Umgebung nacheinander ausgeführt (`cancel-in-progress: false`, sodass ein neuerer Lauf wartet, statt eine Bereitstellung zu unterbrechen). Der Job meldet sich mit OIDC an und führt dann Folgendes aus:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` wird auf einem frischen Runner ausgeführt. Daher setzt der Workflow alle Werte, die der Agent `azure.yaml` benötigt: den Mandanten, den Projektendpunkt und die Projekt-ID, die Modellbereitstellung und den Vektorspeicher. Der Workflow schreibt die `show` Ausgabe in eine Datei unter `$RUNNER_TEMP` und gibt nur die Version und den Status aus. Der Status muss `active`sein. Anschließend werden die Smoke-Testfälle genau gegen diese Version ausgeführt.

Vor der Bereitstellung stellt der Workflow sicher, dass `azure.yaml` in der `.agentignore`des Agenten aufgeführt ist. azd packt `azure.yaml` standardmäßig mit dem Code, sofern Sie es nicht ausschließen, und der Produktionsjob bearbeitet `azure.yaml` im Arbeitsbereich des Runners. Ohne den Ausschluss würde eine Routing-Änderung das Paket verändern und eine neue Version erstellen.

### In die Produktion übernehmen

`promote-production` wartet auf einen Prüfer. Ein Prüfer kann erst Stunden nach dem Push genehmigen. Deshalb beginnt der Job mit einer Schutzprüfung: Wenn `main` einen neueren Commit enthält als den, den dieser Lauf erstellt hat, wird der Lauf beendet. Genehmigen Sie stattdessen den neueren Lauf. Danach:

1. **Ermitteln der aktuell in der Produktion bereitgestellten Version.** Ein frischer Runner hat keinen azd-Status für den Agenten. Daher fragt der Job die Foundry-REST-API ab, welche Version der Endpunkt bereitstellt. Ein 404 bedeutet, dass dies die erste Veröffentlichung ist.
2. **Diese Version für die Produktion festlegen.** Der Endpunkt verwendet standardmäßig die neueste Version, sofern keine Versionsauswahl etwas anderes vorgibt, und `azd deploy` wendet die Auswahl in `azure.yaml`an. Daher schreibt der Job eine Regel mit 100 Prozent für die aktuelle Version in `azure.yaml`und führt dann `azd ai agent endpoint update "$SERVICE" --force --no-prompt` aus und überprüft das Ergebnis mit `azd ai agent endpoint show "$SERVICE" -o json`. Es wird keine neue Version erstellt.
3. **Den Kandidaten bereitstellen.** `azd deploy --no-prompt` erstellt die neue Version. In der Produktion wird weiterhin die festgelegte Version bereitgestellt.
4. **Den Kandidaten im Smoke-Test prüfen** in einer Sitzung mit festgelegter Version. Eine solche Sitzung bleibt auf dem Kandidaten, während dessen Compute ausgeführt wird. Nach dem Inaktivitäts-Timeout (standardmäßig 15 Minuten) wird sie mit der Version des Endpunkts fortgesetzt.
5. **Übernehmen.** Eine Regel mit 100 Prozent für den Kandidaten schreiben und `endpoint update` erneut ausführen.
6. **Überprüfen.** Eine neue Anfrage ohne Sitzung muss von der übernommenen Version beantwortet werden. Die Antwort gibt diese unter `agent_reference.version`.
7. **Erneut per Smoke-Test prüfen, wie Clients den Dienst sehen**, ohne Versionsangabe.
8. **Bei einem Fehler zurücksetzen.** Wenn nach der Übernahme ein Schritt fehlschlägt, legt der Job erneut die vorherige Version fest. Der Kandidat wird nie gelöscht. Siehe [rollback.md](rollback.md).

Drei Details sind wichtig; bei der Wiederholung für diese Lektion wurde jedes davon beobachtet:

- Die Auswahl ist ein Literal. azd erweitert `${VAR}` innerhalb von `agentEndpoint`nicht, daher bearbeitet der Job die Datei im Arbeitsbereich des Runners. Die Änderung wird nie committet.
- Die Auswahl akzeptiert eine Regel mit 100 Prozent. Eine Aufteilung auf zwei Regeln wurde mit HTTP 400 abgelehnt. Daher leiten die Vorlagen den gesamten Datenverkehr an eine Version weiter.
- Die erste Veröffentlichung kann nicht abgesichert werden. Es gibt keine Version, die festgelegt werden könnte, und die Standardauswahl stellt die neueste Version bereit. Die Genehmigung und der Smoke-Test in Staging schützen sie weiterhin.

## Schritt 6: Pull Requests anhand einer Auswertung prüfen

`evaluate-agent.yml` hat zwei Jobs.

**`offline-checks`** wird für jeden Pull Request ausgeführt, auch für Forks. Der Job führt die Tests des Agenten aus, validiert die Smoke-Testfälle, prüft, ob die Auswertungsdefinition genau ein Agentenziel und mindestens einen Evaluator enthält, und schlägt fehl, wenn das Dataset leer ist, eine Zeile ohne `query`enthält oder mehr als `MAX_ROWS` Zeilen hat. Es werden keine Tokens verbraucht.

**`live-eval`** wird nur ausgeführt, wenn alle folgenden Bedingungen erfüllt sind: Die Repository-Variable `AGENT_EVAL_ENABLED` ist `true`, der Pull Request stammt aus demselben Repository, ist kein Entwurf und der Autor ist nicht Dependabot. Pull Requests von Forks und Dependabot erhalten weder Secrets noch ein OIDC-Token und erreichen diesen Job daher nie. Der Job:

1. Stellt den Code des Pull Requests als **temporären Agenten** mit dem Namen `<agent>-pr<number>-<run id>`bereit, indem er dem Dienst in der Kopie von `azure.yaml`auf dem Runner einen neuen Namen gibt. Jeder Pull Request testet seinen eigenen Code und greift nie auf den echten Agenten zu.
2. Führt Smoke-Tests für den temporären Agenten aus. Fünf kostengünstige Anfragen bestätigen, dass die Bereitstellung funktioniert, bevor die Auswertung Tokens für den Evaluator verbraucht.
3. Registriert die Auswertung unter einem eindeutigen Namen für diesen Lauf, startet sie und wartet:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Erstellt ein **Beweis-** Artefakt mit `evals/evidence.jq`, schreibt eine Zusammenfassungstabelle in den Job und lässt die Prüfung fehlschlagen, wenn das Gate nicht bestanden wurde.
5. Löscht die Auswertung und den temporären Agenten immer, auch bei Fehler oder Abbruch:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Funktionsweise der Bestehensquote

`--fail-on "pass-rate=0.8"` teilt die Anzahl der bestandenen Zeilen durch die Gesamtzahl der Zeilen. Fehlgeschlagene, mit Fehlern beendete und übersprungene Zeilen zählen alle gegen den Lauf. Eine fehlerhafte Zeile kostet also genauso viel wie eine falsche Antwort.

Die Definition in `evals/azure.eval.yaml` verwendet den integrierten `builtin.relevance` Evaluator, der jede Antwort mit 1 bis 5 bewertet. Eine Zeile gilt als bestanden, wenn ihre Bewertung den Schwellenwert des Evaluators erreicht. Dieser ist 3, sofern Sie nicht `initializationParameters.threshold`festlegen. Die Wiederholung bestätigte, dass ein Schwellenwert pro Evaluator berücksichtigt wird. Das Bewertungsmodell stammt aus `MODEL_DEPLOYMENT`, sodass der Lauf keine weitere Bereitstellung benötigt.

Zwei Details kosteten bei der Wiederholung Zeit:

- **Die Antwort auf `{{sample.output_text}}`.** abbilden `sample.output_items`, was bei Zeilen, in denen der Agent das gehostete MCP-Tool aufgerufen hat, zu Fehlern führt. Zeilen mit Fehlern zählen gegen die Bestehensquote.
- **Beim ersten Lauf den Auswertungsnamen statt der ID verwenden.** `azd ai eval run start` benötigt `--eval <name>` und `--path`. Der `create` eines frischen Runners erstellt immer eine neue Auswertungsgruppe. Deshalb erhält jeder Lauf einen eigenen Namen und löscht diese Gruppe anschließend.

### Exitcodes

Laut Learn wird der Befehl bei einer Qualitätsverletzung und bei einem Betriebsfehler mit 1 beendet. Bei der Wiederholung wurde azd 1.40.2 mit `azure.ai.evaluations` 1.0.0-beta.2 bei einer Qualitätsverletzung mit **2** und bei einem Betriebsfehler mit **1** beendet. Der Workflow behandelt jeden Exitcode ungleich null als Fehler und ist daher nicht von diesem Unterschied abhängig. Ihre eigenen Skripte sollten es genauso handhaben.

### Was die Belege enthalten

Der Roh-Export enthält die vollständigen Antworten des Agents, einen Bericht-Link und einen Benutzernamen; der Workflow lädt ihn daher niemals hoch. `evals/evidence.jq` kopiert nur eine Zulassungsliste: die Gate-Einstellungen, den Ausführungsstatus und die Zähler, die Token-Nutzung sowie für jede Zeile die Abfrage, die Agent-Version, den Evaluator, den Score, den Schwellenwert, das Label und einen auf 300 Zeichen gekürzten Begründungstext des Judges. Die Begründung kann einige Wörter aus der Antwort zitieren, daher ist das Artefakt als sensibel zu behandeln. Es wird 14 Tage lang aufbewahrt. Die Rohdateien werden im Bereinigungsschritt gelöscht.

### Führe das Gate selbst aus

Bevor du CI vertraust, führe das Gate für deinen bereitgestellten Agent aus. `evals/azure.eval.yaml` Ziele `dev-onboarding`.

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

Übernimm `<run-id>` aus der `run start` Ausgabe. Übergib den Exit-Code des Gates an `--arg gate_exit`. `export.json` enthält vollständige Antworten und einen Bericht-Link und wird daher von Git ignoriert. Lösche sie, wenn du fertig bist. Ersetze in PowerShell `"$FOUNDRY_PROJECT_ENDPOINT"` durch `$env:FOUNDRY_PROJECT_ENDPOINT` und verwende `cd lesson-13-agent-cicd\evals`.

### Alternativen (Beta)

Learn beschreibt auch die `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), die Agent-IDs als `name:version`übernimmt. Sie ist **Beta**, ein veränderliches Tag, und diese Anleitung hat sie nicht ausgeführt. Wenn du sie verwendest, pinne sie wie jede andere Action hier auf einen geprüften Commit.

### Hinweis zur Evals API

Das OpenAI-Python-SDK gibt einen Hinweis aus, dass die Evals API der OpenAI-Plattform veraltet ist und am 30. November 2026 eingestellt wird. Die Evaluierungsläufe für diese Anleitung waren am 10. Dezember 2026 weiterhin erfolgreich, und auf den Learn-Seiten für `azd ai eval` und die GitHub Action wurde an diesem Tag die Einstellung nicht erwähnt. Diese Anleitung verwendet `azd ai eval`, den von Learn für Pipelines dokumentierten Pfad. Lies die Learn-Seiten unter [Quellen](#sources) erneut, bevor du darauf aufbaust, und achte auf Änderungen.

## Branch-Schutz

Schütze `main` unter **Einstellungen** > **Branches** (oder über eine Regelsammlung):

- Verlange vor dem Zusammenführen einen Pull Request und die Genehmigung durch Code Owners. Füge einen `CODEOWNERS` Eintrag für `.github/workflows/` hinzu, damit Workflow-Änderungen von den für die Pipeline verantwortlichen Personen geprüft werden müssen.
- Verlange die Statusprüfungen **Offline-Prüfungen** und **Agent des Pull Requests auswerten**.
- Verlange, dass Branches vor dem Zusammenführen auf dem neuesten Stand sind.
- Blockiere Force-Pushes und Löschungen.

Ein erforderlicher Job, der **übersprungen** meldet `Success` und blockiert das Zusammenführen nicht. So kommen Pull Requests aus Forks, Entwurfs-Pull-Requests und ein nicht gesetztes `AGENT_EVAL_ENABLED` am Live-Gate vorbei. Prüfe bei Beiträgen aus Forks die Änderung und pushe den Branch anschließend in dein Repository, damit der Pull Request aus demselben Repository stammt und das Gate ausgeführt wird. Behandle ein fehlendes `AGENT_EVAL_ENABLED` als deaktiviertes Gate, nicht als bestandenes.

## Kostenkontrolle

| Maßnahme | Verwendung in den Vorlagen |
| --- | --- |
| Pfadfilter | Beide Workflows werden nur ausgeführt, wenn sich der Agent, die Evaluierung, die Smoke-Tests oder die Workflow-Datei ändern. |
| Nebenläufigkeit | Die Evaluierung bricht einen älteren Lauf desselben Pull Requests ab. Die Bereitstellungsjobs werden stattdessen in eine Warteschlange gestellt, sodass eine Bereitstellung nie mitten im Ablauf abgebrochen wird. |
| Überspringregeln | Entwurfs-Pull-Requests, Pull Requests aus Forks und Dependabot-Pull-Requests starten den Live-Job nie. |
| Ein Schalter | Der Live-Job bleibt deaktiviert, bis `AGENT_EVAL_ENABLED` aktiviert ist `true`. |
| Eine Zeilenbegrenzung | `MAX_ROWS` (25) lässt den Offline-Job fehlschlagen, bevor Tokens verbraucht werden. |
| Kleine Datasets | Eine Evaluierung mit fünf Zeilen verbrauchte etwa 10.000 bis 12.000 Judge-Tokens und dauerte 50 bis 75 Sekunden. |

Judge-Aufrufe werden auf das Tokens-pro-Minute-Kontingent der Bereitstellung angerechnet. Daher können zwei gleichzeitig evaluierte Pull Requests bei einer kleinen Bereitstellung HTTP 429 erhalten. Verwende in diesem Fall eine separate Bereitstellung für CI. Wenn ein Runner vor dem Bereinigungsschritt ausfällt, bleiben der temporäre Agent und die Evaluierung zurück. Räume gelegentlich Überbleibsel auf: Agents heißen `<agent>-pr<number>-<run id>`, Evaluierungen `pr<number>-<run id>-<attempt>`. Durch das Löschen einer Evaluierung wird das von ihr gelesene Dataset nicht gelöscht: Nach dem erneuten Ausführen der Befehle aus dieser Anleitung blieben Datasets mit den Namen `eval-data-<timestamp>` deren Zeilen `evals/dataset.jsonl` entsprachen, im Projekt zurück. Räume daher auch diese auf (siehe [Bereinigen](#clean-up)). Führe Pull-Request-Gates nicht nach einem Zeitplan erneut aus. Die kontinuierliche Evaluierung der Produktion wird in [Anleitung 12](../lesson-12-production-monitoring/README.md).

## Rollback

`rollback.md` beschrieben. Kurz gesagt: Ein Rollback ist eine Routing-Änderung, keine erneute Bereitstellung. Stelle den Endpunkt mit `azd ai agent endpoint update`auf die letzte funktionierende Version ein und überprüfe anschließend, welche Version antwortet. Lösche die fehlerhafte Version nicht überstürzt. Learn stellt ausdrücklich klar, dass Löschen kein Rollback ist.

## Pipeline absichern

| Maßnahme | Warum |
| --- | --- |
| Jede Action auf eine vollständige Commit-SHA pinnen und die Version in einem nachgestellten Kommentar angeben | Tags können sich ändern. Ein kompromittiertes Tag wird mit deinen Berechtigungen in deiner Pipeline ausgeführt. |
| Dependabot die Pins aktualisieren lassen | Siehe den Ausschnitt unten. Dabei werden die SHA und der Kommentar gemeinsam aktualisiert. |
| Die Repository-Richtlinie aktivieren, die vollständige Commit-SHAs für Actions verlangt | Die Plattform lehnt dann eine nicht gepinnte Action ab, statt sich auf die Prüfung zu verlassen. |
| `permissions: {}` ganz oben und anschließend für jeden Job | Ein Job erhält nur das, was er angefordert hat. `id-token: write` erscheint nur bei Jobs, die sich bei Azure anmelden. |
| `persist-credentials: false` beim Checkout | Das Token des Jobs bleibt nicht im ausgecheckten Repository zurück. |
| Niemals verwenden `pull_request_target` mit Code aus dem Pull Request | Es wird mit Secrets ausgeführt. Diese Vorlagen verwenden `pull_request`. |
| Niemals `${{ github.event.* }}` Text in `run:` | Nicht vertrauenswürdige Titel und Branch-Namen werden zu Shell-Code. Übergib sie über `env:`. |
| Gib weder `azd env get-values` noch rohe `azd ai agent show` Ausgaben aus | Sie enthalten IDs und Endpunkte. Gib nur die beiden benötigten Felder aus. |
| IDs aus Schritt `env:` Blöcken heraushalten, die du nicht verbergen kannst | GitHub gibt die Werte eines Schritts `env:` oben im Protokoll aus. Daher übergeben die Vorlagen Ausführungs-IDs über Dateien in `$RUNNER_TEMP`. |
| Änderungen an `.github/workflows/` über Code Owners prüfen lassen | Ein Pull Request aus demselben Repository kann den Workflow bearbeiten, der Azure-Zugriff erhält. Die Genehmigung für die `evaluation` Umgebung ist die zweite Schutzmaßnahme. |

Dependabot liest Workflows nur unter `.github/workflows/`, also kopiere zuerst die Vorlagen. Speichere dies als `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

## Fehlerbehebung

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `azure/login` schlägt fehl mit `AADSTS70021`, kein passender Eintrag für eine föderierte Identität | Der OIDC-Betreff des Jobs verfügt über keine föderierte Anmeldeinformation. Jobs mit `environment:` verwenden einen Umgebungs-Betreff, und `azd pipeline config` erstellt diese nicht. | Füge eine Anmeldeinformation hinzu für `repo:<owner>/<repo>:environment:<name>` ([Schritt 3](#add-the-environment-credentials)). |
| `azure/login` kann kein ID-Token abrufen | Dem Job fehlt `id-token: write`. | Füge die Berechtigung nur diesem Job hinzu. |
| `azd deploy` oder `azd ai agent delete` schlägt mit einem Autorisierungsfehler fehl (typischerweise HTTP 403) | Der Identität fehlt die Rolle Foundry User oder Contributor im Projekt. | Weise beide Rollen auf Projektebene zu. |
| `azd ai agent show` schlägt in einer neuen azd-Umgebung fehl | `show` liest Werte, die `azd deploy` in die azd-Umgebung schreibt; auf einem neuen Runner sind noch keine vorhanden. | Führe `show` nach `azd deploy` im selben Job aus. `azd ai agent endpoint show` funktioniert in einer neuen Umgebung. |
| `azd ai agent doctor` (ohne `--local-only`) schlägt fehl bei **Verwaltete Agents sind aktiv** | Der Agent wurde noch nicht in diesem Projekt bereitgestellt. | Führe `azd deploy`aus. Die Pipeline verwendet nur `--local-only` vor der Bereitstellung. |
| „Anhalten, wenn ein neuerer Commit eingegangen ist“ | Du hast einen älteren Lauf genehmigt oder erneut ausgeführt. | Genehmige den neuesten Lauf. Ein Rollback bedeutet, den Verweis neu zu setzen, nicht den Lauf erneut auszuführen ([rollback.md](rollback.md)). |
| Ein Smoke-Test schlägt fehl bei `contains_any` | Entweder liegt eine tatsächliche Regression vor oder die Formulierung hat sich geändert. | Lies die Antwort im Job-Protokoll, führe denselben Testfall auf deinem Rechner aus ([Schritt 2](#step-2-replay-the-smoke-cases))und als einfache Anfrage in |
| Die Evaluierung umfasst `errored` Zeilen | Die standardmäßige Antwortzuordnung behandelt Tool-Aufruf-Zeilen nicht korrekt. | Ordne `response` zu `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` schlägt fehl | Beim ersten Lauf sind der Name der Evaluierung und `--path`. | erforderlich. Übergib den Namen wie im Workflow. |
| Der Gate-Schritt wird mit Exit-Code 2 beendet | Ein Qualitätsverstoß (siehe [Exit-Codes](#exit-codes)). | Lies die Übersichtstabelle des Jobs und korrigiere dann den Agent oder den Schwellenwert. |
| `azd ai eval` warnt, dass der Erweiterungsstatus nicht gelesen werden konnte | `delete` wurde außerhalb eines azd-Projekts ausgeführt. Die Warnung ist harmlos. | Ignoriere sie. Überprüfe, ob die Evaluierung gelöscht wurde. |
| Die Evaluierung erhält HTTP 429 | Das Kontingent der Judge-Bereitstellung ist erschöpft. | Warte und führe den Lauf erneut aus, erhöhe das Kontingent oder verwende eine separate Bereitstellung für CI. |
| „Keine Tests/test_*.py“-Fehler | Der Agent hat keine Unit-Tests. | Füge Tests hinzu. Eine Pipeline ohne Tests prüft nichts. |
| Zurückgebliebene Agents mit dem Namen `<agent>-pr<number>-<run id>` | Der Bereinigungsschritt wurde nicht ausgeführt. | Lösche sie im Foundry-Portal. |

## Bereinigen

Wenn du zum Üben eine echte Pipeline erstellt hast, entferne die erstellten Ressourcen:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Der erste Befehl löscht den Agent, den der `dev-onboarding` Dienst in `azure.yaml` beschreibt, einschließlich aller Versionen. Führe ihn im Agent-Ordner aus: azd ermittelt den Dienstnamen in `azure.yaml`, daher wird ein Agent-Name abgelehnt, der vom Dienstnamen abweicht. Füge `--version <number>` hinzu, um eine einzelne Version zu löschen. `azd ai eval delete` entfernt die Evaluierung und ihre Läufe, nicht das Dataset, das sie gelesen hat. Datasets mit Namen `eval-data-<timestamp>` deren Zeilen deiner `evals/dataset.jsonl` entsprechen, bleiben im Projekt zurück. Liste sie daher auf und lösche sie ebenfalls. Die Dataset-Befehle stammen aus der separaten Beta- `azure.ai.dataset` Erweiterung, und [Anleitung 9](../lesson-9-agent-optimizer/README.md#clean-up) zeigt, wie sie installiert wird, welche Befehle verfügbar sind und warum du die Zeilen eines Datasets prüfen solltest, bevor du es anhand seines Präfixes löschst. Lösche anschließend die Umgebungen unter **Einstellungen** > **Umgebungen** sowie die `AGENT_EVAL_ENABLED` Variable und entferne die kopierten Workflows. Beim Löschen der App-Registrierung werden auch ihre föderierten Anmeldeinformationen entfernt.

## Was wurde überprüft

Am 10. Dezember 2026 mit azd 1.40.2, `azure.ai.agents` 1.3.1 und `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Live ausführen** für ein entbehrliches Microsoft-Foundry-Projekt, indem die von den Workflows ausgeführten Befehle manuell mit einer Entwickleridentität ausgeführt wurden:

- Übernahme von Anleitung 4 `azure.yaml` in einen temporären Ordner mit `azd ai agent init --template`, anschließend `azd deploy --no-prompt`.
- Die fünf Smoke-Tests (5 von 5 bestanden), sowohl über das Runner-Skript in [Schritt 2](#step-2-replay-the-smoke-cases) als auch als einfache Anfrage in [`rollback.md`](rollback.md), in Bash und PowerShell.
- Den Endpunkt auf eine Version pinnen, eine neue Version bereitstellen, sie hochstufen, die bereitgestellte Version über `agent_reference.version`prüfen, ein Rollback durchführen und `azd ai agent delete --version`.
- Die `.agentignore` Änderung: Mit dem eigenen `.agentignore`, `azd package` von Anleitung 4 wird `azure.yaml` in das Codepaket aufgenommen. Wenn `azure.yaml` ausgeschlossen war, erstellten eine Änderung der Versionsauswahl und ein erneuter Lauf von `azd deploy --no-prompt` keine neue Version.
- Das Evaluierungs-Gate: `create`, `run start`, `run show --wait --fail-on`, `run output export`, und `delete`, einschließlich des Evidenzfilters, eines Schwellenwerts pro Evaluator und der Exit-Codes.
- Der Ablauf mit einem temporären Agent pro Pull Request und anschließender Bereinigung.
- `azd ai agent doctor --local-only` (7 bestanden, 0 fehlgeschlagen, 8 übersprungen).

**Offline geprüft:** `tests/test_agent_cicd.py` analysiert beide Workflows und prüft die Versions-Pins, Berechtigungen, Trigger, Smoke-Tests, Evaluierungsdateien, den Evidenzfilter sowie die Befehle und Flags in dieser README. `actionlint` 1.7.12 meldete ShellCheck für keine der beiden Vorlagen Probleme.

**Nicht ausgeführt:**

- Ein auf GitHub gehosteter Workflow-Lauf; daher sind Umgebungsfreigaben, die OIDC-Anmeldung über einen Runner, das Parallelitätsverhalten während ein Job auf eine Freigabe wartet und das Hochladen von Artefakten nicht getestet.
- `azd pipeline config` und `az ad app federated-credential create`. Die Beschreibungen stammen aus dem Hilfetext und dem azd-Quellcode.
- Die `microsoft/ai-agent-evals` Aktion.
- Der Mindestsatz an Azure-Rollen. Für die Wiederholung wurde eine Entwickleridentität verwendet.
- Ob beim Löschen eines Agents auch dessen Entra-Agentidentität entfernt wird.
- Getrennte Staging- und Produktionsprojekte. Für die Wiederholung wurde dasselbe Projekt für beide Phasen verwendet.

## Quellen

- [CI einrichten/CD für gehostete Agents mit der Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (Vorschau)
- [CI einrichten/CD für einen gehosteten Agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [So führen Sie eine Evaluierung in einer GitHub Action aus](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (Vorschau)
- [Agent-Evaluierungen mit der azd CLI ausführen](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (Vorschau)
- [Übersicht über die Microsoft Foundry-Evaluierungserweiterung](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Gehostete Agents mit der Azure Developer CLI in die Produktion überführen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gehostete Agents verwalten](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Lebenszyklus der Agent-Entwicklung in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Gehostete Agents in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Zeitplan für die Einstellung von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Mit OpenID Connect bei GitHub Actions bei Azure authentifizieren](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Unterstützung der Azure Developer CLI für CI erkunden/CD-Pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Versionshinweise zu azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informationen zur Sicherheitsverstärkung mit OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Umgebungen für die Bereitstellung verwalten](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenz zur sicheren Verwendung](https://docs.github.com/en/actions/reference/security/secure-use)
- [Ihre Actions mit Dependabot auf dem neuesten Stand halten](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Bedingungen zur Steuerung der Jobausführung verwenden](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) und [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Nächste Schritte

- Überwachen Sie den Agent nach der Veröffentlichung: [Lektion 12: Produktionsüberwachung](../lesson-12-production-monitoring/README.md).
- Verbessern Sie den Agent anhand seiner Traces vor der nächsten Veröffentlichung: [Lektion 9: Agent-Optimierer](../lesson-9-agent-optimizer/README.md).
- Geplante Aufgaben mit Ihrem Agent ausführen: [Lektion 10: Routinen](../lesson-10-routines/README.md).
- Statten Sie den Agent mit Gedächtnis und Skills aus: [Lektion 14: Gedächtnis und Skills](../lesson-14-memory-and-skills/README.md).
- Sehen Sie sich die Bereitstellung selbst noch einmal an: [Lektion 4](../lesson-4-agentdeployment/README.md) und [Lektion 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->