# Lektion 13: Agenten mit CI/CD ausliefern/CD

In den Lektionen 4 und 5 hast du den Developer-Onboarding-Agenten manuell bereitgestellt mit `azd deploy`. Das funktioniert für eine erste Version. Beim zehnten Mal funktioniert es nicht mehr: Niemand weiß, welche Version live ist, niemand führt die Prüfungen erneut aus, und eine fehlerhafte Prompt-Änderung erreicht die Nutzer, bevor sie jemand liest.

In dieser Lektion richtest du eine Pipeline für denselben Agenten ein. Jeder Pull Request wird ausgewertet. Jeder Merge wird erstellt, getestet, in der Staging-Umgebung bereitgestellt, einem Smoke-Test unterzogen und erst dann in die Produktion übernommen, wenn eine Person ihn genehmigt hat. Du erhältst zwei sofort einsetzbare GitHub-Actions-Workflows, eine Smoke-Test-Datei, die du auf deinem Laptop erneut ausführen kannst, eine kleine Evaluierung und ein Rollback-Runbook.

> **Status:** geprüft am 10. Dezember 2026. Die `azd ai eval` Befehls (Erweiterung `azure.ai.evaluations` 1.0.0-beta.2) und die `microsoft/ai-agent-evals` GitHub Action befinden sich in der **Beta**, und Teile der Learn-Anleitung zu CI/CD für gehostete Agenten sind als **(Vorschau)**. gekennzeichnet. Befehle und Ausgaben können sich ändern. Die Learn-Seiten sind unter [Quellen](#sources).

> **Was validiert wurde:** die Offline-Tests in `tests/test_agent_cicd.py` und `actionlint` prüfen beide Workflow-Vorlagen. Die von den Workflows ausgeführten Befehle wurden manuell anhand eines temporären Microsoft-Foundry-Projekts mit azd 1.40.2 und `azure.ai.agents` 1.3.1. **Es wurde kein von GitHub gehosteter Workflow ausgeführt, und `azd pipeline config` wurde nicht ausgeführt.** Die vollständige Liste findest du unter [Was validiert wurde](#what-is-validated).

## Lernziele

Nach dieser Lektion kannst du:

- erklären, wie sich die Bereitstellung eines Agenten von der einer gewöhnlichen App unterscheidet.
- eine passwortlose Anmeldung von GitHub bei Azure mit (OIDC)einrichten und genau wissen, was `azd pipeline config` erstellt.
- Pull Requests mit einer Evaluierungs-Erfolgsquote von `azd ai eval`.
- freigeben.
- in einer Staging-Umgebung bereitstellen, einem Smoke-Test unterziehen und nach einer Genehmigung in die Produktion übernehmen, ohne Datenverkehr an eine ungetestete Version zu senden.
- durch Umstellen des Endpunkts auf eine bekannte, funktionierende Version ein Rollback durchführen.

## die Pipeline kostengünstig und sicher für Pull Requests aus Forks halten und gegen Angriffe auf die Lieferkette absichern.

| Voraussetzungen | Du benötigst |
| --- | --- |
| den gehosteten Agenten aus Lektion 4, mindestens einmal bereitgestellt | Die Pipeline stellt `lesson-4-agentdeployment/hosted-agent`. |
| [Evaluierungen aus](../lesson-3-agent-evals/README.md) (Lektion 3) | bereit. Das Gate greift die Idee wertungsbasierter Evaluatoren auf. |
| ein GitHub-Repository, das du verwalten kannst, mit Umgebungen | In Umgebungen werden Genehmigungen und Variablen für die einzelnen Phasen gespeichert. Im GitHub-Free-Tarif sind Umgebungen nur für öffentliche Repositories verfügbar. |
| Azure Developer CLI (`azd`) 1.40.2 oder höher | Die Vorlagen legen 1.40.2 fest. |
| die `azure.ai.agents` Erweiterung (1.3.1) | Installiere sie mit `azd extension install azure.ai.agents --version 1.3.1`. |
| Die `azure.ai.evaluations` Erweiterung (**Beta**, 1.0.0-beta.2) | Installiere sie mit `azd extension install azure.ai.evaluations --version 1.0.0-beta.2`. Das `microsoft.foundry` Erweiterungspaket enthält sie nicht, installiere sie daher ausdrücklich. |
| Python 3.13 | Die Tests des Agenten aus Lektion 4 werden in CI mit 3.13 ausgeführt. |
| GitHub CLI (`gh`) | Legt Variablen fest und überprüft die Action-Pins. |
| `jq` und `yq` (optional) | Führe die Workflow-Schritte auf deinem Computer erneut aus. Die Vorlagen verwenden die bereits auf den von GitHub gehosteten Runnern vorhandenen Kopien. |
| Berechtigung zum Erstellen einer Microsoft-Entra-App-Registrierung und zum Zuweisen von Rollen für das Foundry-Projekt | OIDC benötigt eine Identität für die Pipeline. Bitte einen Administrator um Hilfe, wenn du diese nicht erstellen kannst. |

Die Vorlagen lesen den Namen der Modellbereitstellung aus der `MODEL_DEPLOYMENT` Variablen, und der Kurs verwendet `gpt-5.1` für den Chat und für den Evaluierungs-Judge. Modelle werden nach einem veröffentlichten Zeitplan außer Betrieb genommen. Prüfe daher den [Zeitplan für die Außerbetriebnahme von Modellen](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) bevor du eine Bereitstellung für eine Pipeline auswählst, die monatelang laufen soll.

## Wie sich die Bereitstellung von Agenten von der von Apps unterscheidet

Eine Agenten-Pipeline hat dieselben Phasen wie jede andere: Erstellen, Testen, Bereitstellen, Freigeben. Anders ist, was jede Phase garantieren kann.

| Aspekt | Gewöhnliche App-Pipeline | Agenten-Pipeline |
| --- | --- | --- |
| Was ein bestandener Test bedeutet | Gleiche Eingabe, gleiche Ausgabe. Du überprüfst die Gleichheit. | Derselbe Prompt wird jedes Mal anders formuliert. **Smoke-Test-Fälle** prüfen nicht exakte, sondern lockere, Groß- und Kleinschreibung ignorierende Teilzeichenfolgen, um zu bestätigen, dass der Agent aktiv ist und im vorgesehenen Rahmen arbeitet. Eine **Evaluierung** bewertet die Qualität: Ein Judge-Modell bewertet Antworten anhand eines Datensatzes, und das Gate basiert auf einer Erfolgsquote, nicht darauf, dass „alles grün“ ist. |
| Was sich ohne Commit ändert | Fast nichts: Abhängigkeiten sind festgelegt. | Die Modellbereitstellung (Versionen werden außer Betrieb genommen, Kontingente ändern sich), ebenso Tool-Endpunkte und der Inhalt von Vektorspeichern. Derselbe Commit kann sich nächste Woche anders verhalten. Führe Prüfungen daher auch nach einem Zeitplan aus ([Lektion 12](../lesson-12-production-monitoring/README.md)). |
| Bereitstellung und Freigabe | Die Bereitstellung ist die Freigabe. | `azd deploy` erstellt eine neue, unveränderliche Agenten **Version**. Der Endpunkt des Agenten stellt standardmäßig die neueste Version bereit, sofern du keine bestimmte Version festlegst. Eine Freigabe ist also eine Änderung der Weiterleitung. Lege deshalb zuerst die Produktionsversion fest. |
| Rollback | Stelle den alten Build erneut bereit. | Verweise den Endpunkt auf eine ältere Version. Versionen bleiben erhalten, bis du sie löschst, und Versionsnummern werden niemals wiederverwendet. |
| Identitäten | Eine Bereitstellungsidentität. | Die Pipeline-Identität stellt bereit. Die Identität jedes Agenten ruft zur Laufzeit Modelle und Tools auf. Weise jeder Identität nur die benötigten Rollen zu. |
| Umgebungen | Häufig eine App mit mehreren Slots. | Learn empfiehlt ein Foundry-Projekt pro Umgebung. |
| Kosten eines Testlaufs | CPU-Minuten. | Auch Modell-Token. Eine Evaluierung mit fünf Zeilen benötigte beim erneuten Ausführen für diese Lektion etwa 10.000 bis 12.000 Judge-Token und dauerte ungefähr eine Minute. |

## Inhalt dieser Lektion

| Pfad | Inhalt |
| --- | --- |
| `workflows/deploy-hosted-agent.yml` | Push auf `main`: erstellen und testen, in der Staging-Umgebung bereitstellen, einem Smoke-Test unterziehen und nach einer Genehmigung in die Produktion übernehmen. |
| `workflows/evaluate-agent.yml` | Pull-Request-Gate: Offline-Prüfungen für alle, eine Live-Evaluierung für Pull Requests aus demselben Repository. |
| `smoke-cases.json` | Fünf erneut ausführbare Smoke-Test-Fälle im Format des Smoke-Workflows des Kurses. |
| `evals/azure.eval.yaml`, `evals/dataset.jsonl` | Die Evaluierungsdefinition und ihr Datensatz mit fünf Zeilen. |
| `evals/evidence.jq` | Erstellt das Nachweisartefakt anhand einer Positivliste, sodass Antworten des Agenten den Lauf niemals verlassen. |
| `rollback.md` | Das Rollback-Runbook. |

Die Workflows befinden sich in diesem Ordner, nicht in `.github/workflows/`. Daher werden sie niemals im Kurs-Repository ausgeführt. Kopiere sie in dein eigenes Repository, um sie zu verwenden ([Schritt 5](#step-5-copy-and-adapt-the-templates)).

## Die Pipeline im Überblick

```text
pull request ──> offline-checks ──> live-eval ───────────────────────────> merge
                  tests, JSON,       temporary agent + evaluation,
                  dataset size       gate at a pass rate of 0.8, cleanup

push to main ──> build-test ──> deploy-staging ──> promote-production
                  no Azure       smoke test         approval, pin, deploy candidate,
                                                    smoke test, promote, verify
```

| Gate | Wo | Die Pipeline wird angehalten, wenn |
| --- | --- | --- |
| Komponententests | `build-test`, `offline-checks` | ein Agententest fehlschlägt oder der Agent keine Tests hat. |
| `azd ai agent doctor --local-only` | `build-test` | die Projektdefinition oder die Paketdateien fehlerhaft sind. Keine Azure-Anmeldung. |
| Smoke-Test-Fälle | `deploy-staging`, `promote-production` | eine bereitgestellte Version nicht antwortet oder ihren vorgesehenen Aufgabenbereich verlässt. |
| Erfolgsquote der Evaluierung | `live-eval` | weniger als 80 Prozent der Zeilen bestanden werden. |
| Umgebungsgenehmigung | `evaluation`, `production` | ein erforderlicher Prüfer noch nicht genehmigt hat. |
| Prüfung der bereitgestellten Version | `promote-production` | der Endpunkt nicht die gerade übernommene Version bereitstellt. |

## Schritt 1: Prüfungen auf deinem Computer ausführen

Führe aus, was der `build-test` Job ausführt, damit dich eine rote Pipeline nicht überrascht.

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

Führe anschließend die Offline-Projektprüfung aus. Sie erfordert keine Anmeldung: Platzhalterwerte stehen für das Foundry-Projekt.

```bash
azd env new offline --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT https://offline.invalid/api/projects/sample
azd env set MODEL_DEPLOYMENT offline-model
azd env set VECTOR_STORE_ID vs_offline
azd ai agent doctor --local-only --no-prompt
```

Der Befehl wird mit 0 beendet, wenn mindestens eine Prüfung bestanden wurde und keine fehlgeschlagen ist, mit 1, wenn eine Prüfung fehlgeschlagen ist, und mit 2, wenn alle Prüfungen übersprungen wurden. `azd env new` macht die neue Umgebung zur Standardumgebung. Lösche daher nach Abschluss den `.azure/offline` Ordner und führe `azd env select <your-environment>` aus, um zu deiner eigenen zurückzukehren.

## Schritt 2: Smoke-Test-Fälle erneut ausführen

`smoke-cases.json` hat dasselbe Format wie die Datei, die der Smoke-Workflow des Kurses verwendet. Jeder Fall sendet einen Prompt an den Responses-Endpunkt des Agenten und prüft die Antwort:

| Assertion | Bedeutung |
| --- | --- |
| `status` | Der HTTP-Status muss übereinstimmen. |
| `contains_any` | Mindestens eines der Wörter muss vorkommen. |
| `contains_all` | Jedes Wort muss vorkommen. |
| `contains_none` | Keines der Wörter darf vorkommen. |

Beim Abgleich wird die Groß- und Kleinschreibung ignoriert. Dadurch sind Umformulierungen der Antwort durch den Agenten unproblematisch. `save_response_id_as` und `use_previous_response_id` verknüpfen zwei Gesprächsschritte. So `threading-turn-2` überprüft, ob der Agent sich daran erinnert, was du gesagt hast.

Verwende nur wenige und kostengünstige Smoke-Test-Fälle. Sie bestätigen, dass der Agent aktiv ist und im vorgesehenen Rahmen arbeitet. Die Evaluierung bewertet die Qualität.

Die Pipeline führt diese Fälle mit der `JFolberth/ai-smoketest` Action aus. Du kannst dasselbe Runner-Skript, festgelegt auf denselben Commit, auch auf deinem Laptop ausführen. Stelle zuerst den Agenten bereit und lies die erstellte Version aus:

```bash
cd lesson-4-agentdeployment/hosted-agent
azd deploy --no-prompt
azd ai agent show dev-onboarding -o json
```

Die `show` Ausgabe enthält IDs. Lies daher nur die Felder aus, die du benötigst: `name`, `version` und `status`.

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

Ersetze `--agent-version 1` durch die gemeldete Version `show` . Lass das Flag weg, um die Version zu testen, die der Endpunkt bereitstellt. Setze `FOUNDRY_PROJECT_ENDPOINT` auf `https://<your-account>.services.ai.azure.com/api/projects/<your-project>`. Lösche `smoke-tests.py` , wenn du fertig bist. Es handelt sich um eine heruntergeladene Kopie, nicht um einen Bestandteil der Lektion.

## Schritt 3: GitHub ohne Geheimnis bei Azure anmelden lassen

OpenID Connect (OIDC) ermöglicht es einem Workflow, ein kurzlebiges GitHub-Token gegen ein Azure-Token einzutauschen. Du speicherst kein Passwort. Azure vertraut einer **Verbundanmeldeinformation** , die festlegt: Token aus diesem Repository mit diesem Betreff dürfen als diese App agieren. Die `azure/login` Action führt den Austausch durch. `azd config set auth.useAzCliAuth true` lässt azd anschließend dieselbe Azure-CLI-Sitzung verwenden.

Es gibt zwei Möglichkeiten, die Identität zu erstellen:

| | `azd pipeline config` | Manuell (Portal oder `az`) |
| --- | --- | --- |
| Aufwand | Ein interaktiver Befehl. | Mehr Schritte. |
| Rollen | Weist standardmäßig die Rollen Contributor und User Access Administrator zu. `--principal-role` ändert die Rollen. | Du weist die von Learn aufgeführten Rollen zu: **Foundry User** und **Contributor** für das Foundry-Projekt. |
| Verbundanmeldeinformationen | Nur Betreffangaben für Branches und Pull Requests. | Eine für jeden verwendeten Betreff, einschließlich Umgebungen. |
| Variablen | Schreibt Repository-Variablen. | Du schreibst sie selbst. |
| Geeignet für | Lernen in einem Sandbox-Abonnement. | Gemeinsam genutzte und Produktionsabonnements. |

### Was `azd pipeline config` macht

`azd pipeline config` ist interaktiv. Es kann nicht mit `--no-prompt`ausgeführt werden, auch wenn azd im CI-Modus selbst den Modus ohne Eingabeaufforderungen aktiviert. Da dadurch dein Mandant geändert wird, hat diese Lektion den Befehl **nicht** ausgeführt. Die folgende Beschreibung basiert auf der Befehlshilfe und dem Quellcode von azd 1.40.2.

```bash
azd pipeline config
```

Der Befehl:

1. erstellt oder verwendet erneut (`--principal-id`, `--principal-name`)eine Microsoft-Entra-App-Registrierung und einen Dienstprinzipal.
2. weist ihr Rollen zu. Standardmäßig sind das Contributor und User Access Administrator für dein Abonnement – weit mehr, als eine Bereitstellungspipeline benötigt.
3. fügt Verbundanmeldeinformationen mit dem Aussteller `https://token.actions.githubusercontent.com` und der Zielgruppe `api://AzureADTokenExchange`hinzu. Die Betreffangaben sind `repo:<owner>/<repo>:pull_request`, dein aktueller Branch und `main`.
4. legt Repository- **Variablen**, fest, keine Geheimnisse: `AZURE_ENV_NAME`, `AZURE_LOCATION`, `AZURE_SUBSCRIPTION_ID`, `AZURE_TENANT_ID` und `AZURE_CLIENT_ID`. Diese IDs sind keine Anmeldeinformationen. Geheimnisse stammen ausschließlich aus `pipeline.secrets` in `azure.yaml`.
5. fügt eine Starterdatei `.github/workflows/azure-dev.yml` hinzu, wenn dein Repository noch keine hat. Sie ist nicht festgelegt und enthält auf oberster Ebene `id-token: write`. Verwende daher stattdessen die Vorlagen aus dieser Lektion.

Es **erstellt nicht** föderierte Anmeldeinformationen für GitHub-Umgebungen. Wenn du ein älteres azd verwendet hast und deine Bicep- oder Terraform-Parameter Anführungszeichen, Backslashes oder Zeilenumbrüche enthalten, führe den Vorgang nach dem Upgrade auf azd 1.40.2 erneut aus, da diese Version geändert hat, wie solche Werte gespeichert werden (siehe die Versionshinweise unter [Quellen](#sources)).

Verwende nicht `--auth-type client-credentials` für diese Pipeline. Sie erstellt ein langlebiges Geheimnis – genau das, was OIDC vermeidet.

### Umgebungsanmeldeinformationen hinzufügen

Ein Job, der `environment:` erhält den OIDC-Betreff `repo:<owner>/<repo>:environment:<name>`. Jede der drei Umgebungen in den Vorlagen benötigt eigene föderierte Anmeldeinformationen:

| Job | Umgebung | Betreff |
| --- | --- | --- |
| `live-eval` | `evaluation` | `repo:<owner>/<repo>:environment:evaluation` |
| `deploy-staging` | `staging` | `repo:<owner>/<repo>:environment:staging` |
| `promote-production` | `production` | `repo:<owner>/<repo>:environment:production` |

Speichere dies als `credential-production.json`und wiederhole den Vorgang für die beiden anderen mit ihrem jeweiligen Namen und Betreff. Dieser Schritt wurde für die Lektion nicht ausgeführt:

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

Weise der Identität dann die Rollen zu, die Learn für die Codebereitstellung aufführt: **Foundry User** und **Contributor**, für das Foundry-Zielprojekt. Weise die Rolle dem Projekt und nicht dem Abonnement zu. Für Containerbereitstellungen sind zusätzliche Azure Container Registry-Rollen erforderlich. Verwende für die Produktion ein separates Foundry-Projekt und idealerweise eine separate Identität.

## Schritt 4: Umgebungen und Variablen erstellen

Erstelle die Umgebungen unter **Einstellungen** > **Umgebungen**:

| Umgebung | Verwendung durch | Schutz |
| --- | --- | --- |
| `evaluation` | Die Liveauswertung des Pull Requests | Erforderliche Prüfer. Ein Pull Request aus demselben Repository kann die Workflowdatei bearbeiten. Daher verhindert diese Genehmigung, dass ungeprüfter Code auf Azure zugreift. |
| `staging` | In Staging bereitstellen | Bereitstellungsbranches: `main` nur. |
| `production` | In Produktion übernehmen | Erforderliche Prüfer (bis zu sechs), **Selbstprüfung verhindern**, Bereitstellungsbranches: `main` nur. |

Die Eigenschaft `environment:` eines Jobs bestimmt, welche Variablen und Geheimnisse der jeweiligen Umgebung er liest. Umgebungsgeheimnisse stehen einem Job erst nach erteilter Genehmigung zur Verfügung. Deshalb lesen die Vorlagen die Foundry-Werte aus jeder Umgebung. Die einzige Ausnahme ist `AGENT_EVAL_ENABLED`: Die `live-eval` Eigenschaft `if:` des Jobs wird ausgewertet, bevor die Umgebung feststeht. Daher muss diese Auswahl eine **Repository-** Variable sein.

Füge diese Variablen zu **jeder** Umgebung hinzu und verwende jeweils die Werte dieser Umgebung. Verwende `gh variable set` oder die Einstellungsseite:

| Name | Wert |
| --- | --- |
| `AZURE_CLIENT_ID` | Die Anwendungs- (Client-) ID der App-Registrierung. |
| `AZURE_TENANT_ID` | Deine Entra-Mandanten-ID. |
| `AZURE_SUBSCRIPTION_ID` | Das Abonnement, in dem sich das Foundry-Projekt befindet. |
| `AZURE_LOCATION` | Die Region des Projekts, zum Beispiel `swedencentral`. |
| `FOUNDRY_PROJECT_ENDPOINT` | `https://<your-account>.services.ai.azure.com/api/projects/<your-project>` |
| `AZURE_AI_PROJECT_ID` | Die Azure-Ressourcen-ID des Projekts, `/subscriptions/<id>/resourceGroups/<group>/providers/Microsoft.CognitiveServices/accounts/<account>/projects/<project>`. |
| `MODEL_DEPLOYMENT` | Der Modellbereitstellungsname in diesem Projekt, zum Beispiel `gpt-5.1`. |
| `VECTOR_STORE_ID` | Der Vektorspeicher, den der Agent aus Lektion 4 durchsucht. |

```bash
gh variable set FOUNDRY_PROJECT_ENDPOINT --env staging --body "https://<your-account>.services.ai.azure.com/api/projects/<your-project>"
gh variable set MODEL_DEPLOYMENT --env staging --body "gpt-5.1"
```

Aktiviere anschließend die Liveauswertung. Sie ist deaktiviert, bis du diese Repositoryvariable festlegst:

```bash
gh variable set AGENT_EVAL_ENABLED --body "true"
```

### Geheimnisse oder Variablen?

| Wert | Speichern als | Warum |
| --- | --- | --- |
| Client-, Mandanten- und Abonnement-IDs | Variable (oder als Umgebungsgeheimnis, falls deine Organisation dies bevorzugt) | Sie identifizieren die Identität. Es handelt sich nicht um Anmeldeinformationen: Der Betreff der föderierten Anmeldeinformationen bestimmt, wer sich anmelden kann. Die Vorlagen lesen `secrets.X || vars.X`, daher funktionieren beide Varianten. |
| Foundry-Endpunkt, Projekt-ID, Modellname | Variable | Konfiguration. |
| Kennwörter, Schlüssel, Clientgeheimnisse | Nirgendwo. | OIDC macht sie überflüssig. Wenn du eines hinzufügst, speichere es als Umgebungsgeheimnis und gib es niemals aus. |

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

Ändere diese Angaben, bevor du einen Push ausführst:

| Stelle | Inhalt |
| --- | --- |
| `env:` am Anfang jeder Datei | `AGENT_DIR`, `SERVICE` (den Dienstnamen in `azure.yaml`), `SMOKE_CASES`und die festgelegten Versionen. |
| `paths:` Filter | Filter können `env`nicht lesen; ändere daher auch die wörtlichen Pfade. |
| `PASS_RATE`, `MAX_ROWS` | Der Schwellenwert des Gates und die Obergrenze für die Dataset-Größe in `evaluate-agent.yml`. |
| `evals/azure.eval.yaml` | `target.name` sowie dein eigenes Dataset. |

Jede Aktion in den Vorlagen ist auf eine vollständige Commit-SHA festgelegt; die Version steht in einem nachgestellten Kommentar. Überprüfe jede Festlegung selbst. Der Befehl gibt den Commit aus, auf den das Tag verweist:

```bash
gh api repos/actions/checkout/commits/v7.0.1 --jq .sha
```

Für `actions/checkout` bei `v7.0.1` wird `3d3c42e5aac5ba805825da76410c181273ba90b1`ausgegeben, also der Wert in den Vorlagen.

## Funktionsweise des Bereitstellungsworkflows

`deploy-hosted-agent.yml` wird bei einem Push ausgeführt, der `main` ändert, sowie bei manueller Auslösung. Die Variablen auf oberster Ebene `permissions` sind leer. Jeder Job fordert nur die benötigten Berechtigungen an, und nur die beiden Bereitstellungsjobs erhalten `id-token: write`.

### Build und Tests

`build-test` hat keinen Azure-Zugriff. Der Job installiert die Abhängigkeiten des Agents und führt dessen Unit-Tests aus (und schlägt fehl, wenn keine vorhanden sind, da eine Pipeline ohne Tests nichts absichert), validiert `smoke-cases.json` mit `jq`und führt anschließend `azd ai agent doctor --local-only` mit Platzhalterwerten aus.

### In Staging bereitstellen

`deploy-staging` wird in der `staging` Umgebung jeweils einzeln ausgeführt (`cancel-in-progress: false`, sodass ein neuerer Lauf wartet, anstatt eine Bereitstellung zu unterbrechen). Der Job meldet sich mit OIDC an und führt dann Folgendes aus:

```bash
azd config set auth.useAzCliAuth true
azd env new staging --subscription "$AZURE_SUBSCRIPTION_ID" --location "$AZURE_LOCATION" --no-prompt
azd env set FOUNDRY_PROJECT_ENDPOINT "$FOUNDRY_PROJECT_ENDPOINT"
azd deploy --no-prompt
azd ai agent show "$SERVICE" -o json
```

`azd env new` wird auf einem frischen Runner ausgeführt. Daher legt der Workflow alle Werte fest, die der Agent `azure.yaml` benötigt: Mandant, Projektendpunkt und -ID, Modellbereitstellung sowie Vektorspeicher. Der Workflow schreibt die `show` Ausgabe in eine Datei unter `$RUNNER_TEMP` und gibt nur Version und Status aus. Der Status muss `active`sein. Anschließend werden die Smoke-Tests genau für diese Version ausgeführt.

Vor der Bereitstellung stellt der Workflow sicher, dass `azure.yaml` in der `.agentignore`des Agents aufgeführt ist. azd packt `azure.yaml` zusammen mit dem Code, sofern du es nicht ausschließt, und der Produktionsjob bearbeitet `azure.yaml` im Arbeitsbereich des Runners. Ohne den Ausschluss würde eine Routingänderung das Paket ändern und eine neue Version erstellen.

### In Produktion übernehmen

`promote-production` wartet auf einen Prüfer. Ein Prüfer kann erst Stunden nach dem Push genehmigen. Deshalb beginnt der Job mit einer Schutzprüfung: Wenn `main` einen neueren Commit enthält als den, den dieser Lauf erstellt hat, wird der Job beendet. Genehmige stattdessen den neueren Lauf. Anschließend:

1. **Die derzeit in Produktion bereitgestellte Version ermitteln.** Ein frischer Runner hat keinen azd-Status für den Agent. Daher fragt der Job die Foundry-REST-API ab, welche Version der Endpunkt bereitstellt. Ein 404 bedeutet, dass dies die erste Veröffentlichung ist.
2. **Die Produktion auf diese Version festlegen.** Der Endpunkt folgt der neuesten Version, sofern keine Versionsauswahl etwas anderes vorgibt, und `azd deploy` wendet die Auswahl in `azure.yaml`an. Daher schreibt der Job eine Regel mit 100 Prozent für die aktuelle Version in `azure.yaml`und führt dann `azd ai agent endpoint update "$SERVICE" --force --no-prompt` aus und überprüft das Ergebnis mit `azd ai agent endpoint show "$SERVICE" -o json`. Es wird keine neue Version erstellt.
3. **Den Kandidaten bereitstellen.** `azd deploy --no-prompt` erstellt die neue Version. In der Produktion wird weiterhin die festgelegte Version bereitgestellt.
4. **Den Kandidaten mit einem Smoke-Test prüfen** über eine sitzungsgebundene Version. Eine sitzungsgebundene Sitzung bleibt beim Kandidaten, während dessen Compute ausgeführt wird. Nach dem Inaktivitätstimeout von (standardmäßig 15 Minuten) wird die Sitzung mit der Version des Endpunkts fortgesetzt.
5. **Übernehmen.** Eine Regel mit 100 Prozent für den Kandidaten schreiben und `endpoint update` erneut ausführen.
6. **Überprüfen.** Eine neue Anfrage ohne Sitzung muss von der übernommenen Version beantwortet werden. Die Antwort gibt die Version in `agent_reference.version`.
7. **Smoke-Test erneut ausführen, so wie Clients sie sehen**, ohne Versionsangabe.
8. **Bei Fehler zurücksetzen.** Wenn nach der Übernahme ein Schritt fehlschlägt, legt der Job die vorherige Version wieder fest. Der Kandidat wird niemals gelöscht. Siehe [rollback.md](rollback.md).

Drei Details sind wichtig, und die Wiederholung für diese Lektion hat jedes davon bestätigt:

- Die Auswahl ist ein Literal. azd ersetzt `${VAR}` innerhalb von `agentEndpoint`nicht, daher bearbeitet der Job die Datei im Arbeitsbereich des Runners. Die Änderung wird niemals committet.
- Die Auswahl akzeptiert eine Regel mit 100 Prozent. Eine Aufteilung auf zwei Regeln wurde mit HTTP 400 abgelehnt, daher leiten die Vorlagen den gesamten Datenverkehr an eine Version weiter.
- Die erste Veröffentlichung kann nicht abgesichert werden. Es gibt keine Version, die festgelegt werden könnte, und die Standardauswahl stellt die neueste Version bereit. Die Genehmigung und der Smoke-Test in Staging schützen sie dennoch.

## Schritt 6: Pull Requests durch eine Auswertung absichern

`evaluate-agent.yml` hat zwei Jobs.

**`offline-checks`** wird für jeden Pull Request ausgeführt, einschließlich solcher aus Forks. Der Job führt die Tests des Agents aus, validiert die Smoke-Testfälle, prüft, ob die Auswertungsdefinition genau ein Agentenziel und mindestens einen Evaluator enthält, und schlägt fehl, wenn das Dataset leer ist, eine Zeile keinen `query`enthält oder mehr als `MAX_ROWS` Zeilen hat. Es werden keine Tokens verbraucht.

**`live-eval`** wird nur ausgeführt, wenn alle folgenden Bedingungen erfüllt sind: Die Repositoryvariable `AGENT_EVAL_ENABLED` ist `true`, der Pull Request stammt aus demselben Repository, ist kein Entwurf und wurde nicht von Dependabot erstellt. Pull Requests aus Forks und von Dependabot erhalten weder Geheimnisse noch ein OIDC-Token und erreichen den Job daher nie. Der Job:

1. Stellt den Code des Pull Requests als **temporären Agent** mit dem Namen `<agent>-pr<number>-<run id>`bereit, indem er dem Dienst in der Runner-Kopie von `azure.yaml`einen neuen Namen gibt. Jeder Pull Request testet seinen eigenen Code und greift niemals auf den echten Agent zu.
2. Führt Smoke-Tests für den temporären Agent aus. Fünf kostengünstige Anfragen belegen, dass die Bereitstellung funktioniert, bevor die Auswertung Tokens für den Evaluator verbraucht.
3. Registriert die Auswertung unter einem für den Lauf eindeutigen Namen, startet sie und wartet:

   ```bash
   azd ai eval create "$EVAL_NAME" --from-file azure.eval.yaml --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run start --eval "$EVAL_NAME" --path azure.eval.yaml --name "$EVAL_NAME" --no-wait --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   azd ai eval run show "$RUN_ID" --eval "$EVAL_NAME" --path azure.eval.yaml --wait --fail-on "pass-rate=0.8" --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt -o json
   ```

4. Erstellt ein **Nachweis-** Artefakt mit `evals/evidence.jq`, schreibt eine Übersichtstabelle in den Job und lässt die Prüfung fehlschlagen, wenn das Gate nicht bestanden wurde.
5. Löscht immer, auch bei Fehlern oder Abbrüchen, die Auswertung und den temporären Agent:

   ```bash
   azd ai eval delete "$EVAL_NAME" --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
   azd ai agent delete "$SERVICE" --force --no-prompt
   ```

### Funktionsweise der Erfolgsquote

`--fail-on "pass-rate=0.8"` teilt die Anzahl der bestandenen Zeilen durch die Gesamtzahl der Zeilen. Fehlgeschlagene, fehlerhafte und übersprungene Zeilen zählen alle gegen den Lauf. Eine fehlerhafte Zeile wirkt sich also genauso stark aus wie eine falsche Antwort.

Die Definition in `evals/azure.eval.yaml` verwendet den integrierten `builtin.relevance` Evaluator, der jede Antwort mit einer Punktzahl von 1 bis 5 bewertet. Eine Zeile gilt als bestanden, wenn ihre Punktzahl den Schwellenwert des Evaluators erreicht. Dieser beträgt 3, sofern du nicht `initializationParameters.threshold`festlegst. Die Wiederholung bestätigte, dass ein Schwellenwert pro Evaluator berücksichtigt wird. Das Bewertungsmodell stammt aus `MODEL_DEPLOYMENT`, daher benötigt der Lauf keine weitere Bereitstellung.

Zwei Details kosteten bei der Wiederholung Zeit:

- **Die Antwort auf `{{sample.output_text}}`.** zuordnen `sample.output_items`, wodurch bei Zeilen ein Fehler auftritt, in denen der Agent das gehostete MCP-Tool aufgerufen hat. Fehlerhafte Zeilen zählen gegen die Erfolgsquote.
- **Für den ersten Lauf den Auswertungsnamen und nicht dessen ID verwenden.** `azd ai eval run start` benötigt `--eval <name>` und `--path`. Das `create` eines frischen Runners erstellt immer eine neue Auswertungsgruppe. Daher erhält jeder Lauf einen eigenen Namen und löscht die Gruppe anschließend.

### Exitcodes

Laut Learn wird der Befehl bei einer Qualitätsabweichung und bei einem Betriebsfehler mit 1 beendet. Bei der Wiederholung wurde azd 1.40.2 mit `azure.ai.evaluations` 1.0.0-beta.2 bei einer Qualitätsabweichung mit **2** und bei einem Betriebsfehler mit **1** beendet. Der Workflow behandelt jeden Exitcode ungleich null als Fehler und ist daher nicht auf diesen Unterschied angewiesen. Deine eigenen Skripte sollten es genauso handhaben.

### Inhalt des Nachweises

Der Roh-Export enthält die vollständigen Antworten des Agents, einen Berichtslink und einen Benutzernamen, daher lädt der Workflow ihn niemals hoch. `evals/evidence.jq` kopiert nur eine Positivliste: die Gate-Einstellungen, den Ausführungsstatus und die Anzahlen, den Tokenverbrauch sowie für jede Zeile die Anfrage, die Agent-Version, den Evaluator, den Score, den Schwellenwert, das Label und einen auf 300 Zeichen gekürzten Begründungstext des Judges. Die Begründung kann einige Wörter aus der Antwort zitieren, behandeln Sie das Artefakt also als vertraulich. Es wird 14 Tage lang aufbewahrt. Die Rohdateien werden im Bereinigungsschritt gelöscht.

### Gate selbst ausführen

Bevor Sie CI vertrauen, führen Sie das Gate für Ihren bereitgestellten Agent aus. `evals/azure.eval.yaml` Ziele `dev-onboarding`.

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

Übernehmen Sie `<run-id>` aus der `run start` Ausgabe. Übergeben Sie den Exitcode des Gates an `--arg gate_exit`. `export.json` enthält vollständige Antworten und einen Berichtslink und wird daher von Git ignoriert. Löschen Sie sie, wenn Sie fertig sind. Ersetzen Sie in PowerShell `"$FOUNDRY_PROJECT_ENDPOINT"` durch `$env:FOUNDRY_PROJECT_ENDPOINT` und verwenden Sie `cd lesson-13-agent-cicd\evals`.

### Alternativen (Beta)

Learn beschreibt außerdem die `microsoft/ai-agent-evals` GitHub Action (`v3-beta`), die Agent-IDs als `name:version`entgegennimmt. Sie ist **Beta**, es handelt sich um ein veränderliches Tag, und diese Lektion hat es nicht ausgeführt. Wenn Sie es verwenden, pinnen Sie es wie jede andere Action hier auf einen geprüften Commit.

### Hinweis zur Evals API

Das OpenAI-Python-SDK gibt einen Hinweis aus, dass die Evals API der OpenAI-Plattform veraltet ist und am 30. November 2026 eingestellt wird. Die Auswertungen für diese Lektion waren am 10. Dezember 2026 noch erfolgreich, und die Learn-Seiten für `azd ai eval` und die GitHub Action erwähnen die Einstellung nicht, wie an diesem Tag überprüft wurde. Diese Lektion verwendet `azd ai eval`, den von Learn für Pipelines dokumentierten Ansatz. Lesen Sie die Learn-Seiten unter [Quellen](#sources) erneut, bevor Sie darauf aufbauen, und achten Sie auf Änderungen.

## Branch-Schutz

Schützen Sie `main` unter **Einstellungen** > **Branches** (oder mit einem Regelsatz):

- Verlangen Sie vor dem Zusammenführen einen Pull Request und eine Genehmigung durch Code Owners. Fügen Sie einen `CODEOWNERS` Eintrag für `.github/workflows/` hinzu, damit Änderungen an Workflows von den für die Pipeline zuständigen Personen geprüft werden müssen.
- Verlangen Sie die Statusprüfungen **Offline-Prüfungen** und **Agent des Pull Requests auswerten**.
- Verlangen Sie, dass Branches vor dem Zusammenführen auf dem neuesten Stand sind.
- Blockieren Sie erzwungene Pushes und Löschungen.

Ein erforderlicher Job, der **übersprungen** wird, meldet `Success` und blockiert das Zusammenführen nicht. So kommen Pull Requests aus Forks, Entwurfs-Pull-Requests und ein nicht gesetztes `AGENT_EVAL_ENABLED` durch das Live-Gate. Prüfen Sie bei Beiträgen aus Forks die Änderung und pushen Sie den Branch anschließend in Ihr Repository, damit der Pull Request aus demselben Repository stammt und das Gate ausgeführt wird. Behandeln Sie ein fehlendes `AGENT_EVAL_ENABLED` als deaktiviertes Gate, nicht als bestandenes.

## Kostenkontrolle

| Maßnahme | So wird sie in den Vorlagen eingesetzt |
| --- | --- |
| Pfadfilter | Beide Workflows werden nur ausgeführt, wenn sich der Agent, die Auswertung, die Smoke-Testfälle oder die Workflow-Datei ändern. |
| Nebenläufigkeit | Die Auswertung bricht einen älteren Lauf desselben Pull Requests ab. Die Deploy-Jobs werden stattdessen in eine Warteschlange gestellt, sodass ein Deployment nie mittendrin abgebrochen wird. |
| Überspringregeln | Entwurfs-Pull-Requests, Pull Requests aus Forks und Dependabot-Pull-Requests starten den Live-Job nie. |
| Ein Schalter | Der Live-Job bleibt deaktiviert, bis `AGENT_EVAL_ENABLED` aktiviert ist `true`. |
| Eine Zeilenobergrenze | `MAX_ROWS` (25) lässt den Offline-Job fehlschlagen, bevor Tokens verbraucht werden. |
| Kleine Datensätze | Eine Auswertung mit fünf Zeilen verbrauchte etwa 10.000 bis 12.000 Judge-Tokens und dauerte 50 bis 75 Sekunden. |

Judge-Aufrufe werden auf das Tokens-per-Minute-Kontingent des Deployments angerechnet. Daher können zwei gleichzeitig auswertende Pull Requests bei einem kleinen Deployment HTTP 429 erhalten. Verwenden Sie in diesem Fall ein separates Deployment für CI. Wenn ein Runner vor dem Bereinigungsschritt ausfällt, bleiben der temporäre Agent und die Auswertung zurück. Suchen Sie gelegentlich nach zurückgebliebenen Ressourcen: Agents heißen `<agent>-pr<number>-<run id>`, Auswertungen `pr<number>-<run id>-<attempt>`. Durch das Löschen einer Auswertung wird der gelesene Datensatz nicht gelöscht: Nachdem die Befehle dieser Lektion erneut ausgeführt wurden, befanden sich Datensätze mit den Namen `eval-data-<timestamp>` passend zu `evals/dataset.jsonl` noch im Projekt; suchen und löschen Sie auch diese (siehe [Bereinigen](#clean-up)). Führen Sie Pull-Request-Gates nicht nach einem Zeitplan erneut aus. Die kontinuierliche Auswertung der Produktion wird in [Lektion 12](../lesson-12-production-monitoring/README.md).

## Rollback

`rollback.md` ist das Runbook. Kurz gesagt: Ein Rollback ist eine Routing-Änderung, kein erneutes Deployment. Pinnen Sie den Endpunkt mit `azd ai agent endpoint update`auf die letzte funktionierende Version und überprüfen Sie anschließend, welche Version antwortet. Löschen Sie die fehlerhafte Version nicht überstürzt. Learn stellt ausdrücklich klar, dass Löschen kein Rollback ist.

## Pipeline absichern

| Praxis | Warum |
| --- | --- |
| Pinnen Sie jede Action auf eine vollständige Commit-SHA, mit der Version in einem nachgestellten Kommentar | Tags können sich ändern. Ein kompromittiertes Tag wird mit den Berechtigungen Ihrer Pipeline ausgeführt. |
| Lassen Sie Dependabot die Pins aktualisieren | Siehe den Ausschnitt unten. Er aktualisiert die SHA und den Kommentar gemeinsam. |
| Aktivieren Sie die Repository-Richtlinie, die vollständige Commit-SHAs für Actions verlangt | Die Plattform weist dann nicht gepinnte Actions zurück, statt sich auf eine Prüfung zu verlassen. |
| `permissions: {}` oben, dann pro Job | Ein Job erhält nichts, was er nicht angefordert hat. `id-token: write` wird nur bei Jobs angezeigt, die sich bei Azure anmelden. |
| `persist-credentials: false` beim Checkout | Das Token des Jobs bleibt nicht im ausgecheckten Repository zurück. |
| Verwenden Sie niemals `pull_request_target` mit Code aus dem Pull Request | Es wird mit Secrets ausgeführt. Diese Vorlagen verwenden `pull_request`. |
| Legen Sie niemals `${{ github.event.* }}` -Text in `run:` | Nicht vertrauenswürdige Titel und Branchnamen werden zu Shell-Code. Übergeben Sie sie über `env:`. |
| Geben Sie weder `azd env get-values` noch rohe `azd ai agent show` Ausgabe | aus. Sie enthalten IDs und Endpunkte. Geben Sie nur die beiden benötigten Felder aus. |
| Halten Sie IDs aus Step `env:` -Blöcken heraus, die Sie nicht verbergen können | GitHub gibt die Werte eines Steps `env:` am Anfang seines Logs aus. Daher übergeben die Vorlagen Ausführungs-IDs über Dateien in `$RUNNER_TEMP`. |
| Prüfen Sie Änderungen an `.github/workflows/` über Code Owners | Ein Pull Request aus demselben Repository kann den Workflow ändern, der Azure-Zugriff erhält. Die Genehmigung durch die `evaluation` Umgebung ist die zweite Schutzmaßnahme. |

Dependabot liest Workflows nur unter `.github/workflows/`, kopieren Sie also zuerst die Vorlagen. Speichern Sie dies als `.github/dependabot.yml`:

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
| `azure/login` schlägt fehl mit `AADSTS70021`, kein passender föderierter Identitätseintrag | Der OIDC-Subject des Jobs verfügt über keine föderierte Anmeldeinformation. Jobs mit `environment:` verwenden einen Environment-Subject, und `azd pipeline config` legt solche nicht an. | Fügen Sie eine Anmeldeinformation für `repo:<owner>/<repo>:environment:<name>` ([Schritt 3](#add-the-environment-credentials)). |
| `azure/login` kann kein ID-Token abrufen | Dem Job fehlt `id-token: write`. | Fügen Sie die Berechtigung nur diesem Job hinzu. |
| `azd deploy` oder `azd ai agent delete` schlägt mit einem Autorisierungsfehler fehl (in der Regel HTTP 403) | Der Identität fehlen die Rollen Foundry User oder Contributor für das Projekt. | Weisen Sie beide Rollen auf Projektebene zu. |
| `azd ai agent show` schlägt in einer frischen azd-Umgebung fehl | `show` liest Werte, die `azd deploy` in die azd-Umgebung schreibt; auf einem neuen Runner sind sie zunächst nicht vorhanden. | Führen Sie `show` nach `azd deploy` im selben Job aus. `azd ai agent endpoint show` funktioniert in einer frischen Umgebung. |
| `azd ai agent doctor` (ohne `--local-only`) schlägt fehl bei **Hosted Agents sind aktiv** | Der Agent wurde noch nicht in diesem Projekt bereitgestellt. | Führen Sie `azd deploy`aus. Die Pipeline verwendet nur `--local-only` vor dem Deployment. |
| „Anhalten, wenn ein neuerer Commit eingegangen ist“ | Sie haben einen älteren Lauf genehmigt oder erneut ausgeführt. | Genehmigen Sie den neuesten Lauf. Ein Rollback ist ein erneutes Pinnen, kein erneuter Lauf ([rollback.md](rollback.md)). |
| Ein Smoke-Testfall schlägt fehl bei `contains_any` | Entweder liegt eine echte Regression vor oder die Formulierung hat sich geändert. | Lesen Sie die Antwort im Job-Log, führen Sie denselben Fall auf Ihrem Rechner aus ([Schritt 2](#step-2-replay-the-smoke-cases))und passen Sie dann die Anweisungen an oder erweitern Sie die zulässigen Formulierungen. |
| Die Auswertung hat `errored` Zeilen | Die standardmäßige Antwortzuordnung verursacht bei Zeilen mit Tool-Aufrufen Fehler. | Ordnen Sie `response` zu `{{sample.output_text}}`. |
| `azd ai eval run start --eval <id>` schlägt fehl | Beim ersten Lauf werden der Auswertungsname und `--path`. | übergeben. Übergeben Sie den Namen wie im Workflow. |
| Der Gate-Schritt wird mit 2 beendet | Ein Qualitätsmangel (siehe [Exitcodes](#exit-codes)). | Lesen Sie die Übersichtstabelle des Jobs und korrigieren Sie dann den Agent oder den Schwellenwert. |
| `azd ai eval` warnt, dass der Erweiterungsstatus nicht gelesen werden konnte | `delete` wurde außerhalb eines azd-Projekts ausgeführt. Die Warnung ist harmlos. | Ignorieren Sie sie. Prüfen Sie, ob die Auswertung gelöscht wurde. |
| Die Auswertung erhält HTTP 429 | Das Kontingent des Judge-Deployments ist ausgeschöpft. | Warten Sie und führen Sie den Vorgang erneut aus, erhöhen Sie das Kontingent oder verwenden Sie ein separates Deployment für CI. |
| „Keine Tests/test_*.py“-Fehler | Der Agent hat keine Unit-Tests. | Fügen Sie Tests hinzu. Eine Pipeline ohne Tests prüft nichts. |
| Zurückgebliebene Agents mit den Namen `<agent>-pr<number>-<run id>` | Der Bereinigungsschritt wurde nicht ausgeführt. | Löschen Sie sie im Foundry-Portal. |

## Bereinigen

Wenn Sie zu Übungszwecken eine echte Pipeline erstellt haben, entfernen Sie die erstellten Ressourcen:

```bash
azd ai agent delete dev-onboarding --force --no-prompt
azd ai eval delete dev-onboarding-pr-gate --force --project-endpoint "$FOUNDRY_PROJECT_ENDPOINT" --no-prompt
az ad app delete --id <client-id>
```

Der erste Befehl löscht den Agent, den der `dev-onboarding` -Dienst in `azure.yaml` beschreibt, einschließlich aller seiner Versionen. Führen Sie ihn im Agent-Ordner aus: azd sucht den Dienstnamen in `azure.yaml`nach; ein Agentname, der vom Dienstnamen abweicht, wird daher zurückgewiesen. Fügen Sie `--version <number>` hinzu, um eine einzelne Version zu löschen. `azd ai eval delete` entfernt die Auswertung und ihre Läufe, nicht den gelesenen Datensatz. Datensätze mit Namen `eval-data-<timestamp>` deren Zeilen zu Ihrem `evals/dataset.jsonl` passen, bleiben im Projekt. Listen Sie sie also auf und löschen Sie sie ebenfalls. Die Datensatzbefehle stammen aus der separaten Beta-Erweiterung, und `azure.ai.dataset` in [Lektion 9](../lesson-9-agent-optimizer/README.md#clean-up) wird erklärt, wie sie installiert wird, welche Befehle verfügbar sind und warum Sie vor dem Löschen anhand des Präfixes die Zeilen eines Datensatzes überprüfen sollten. Löschen Sie anschließend die Umgebungen unter **Einstellungen** > **Umgebungen** sowie die `AGENT_EVAL_ENABLED` Variable und entfernen Sie die kopierten Workflows. Durch das Löschen der App-Registrierung werden ihre föderierten Anmeldeinformationen entfernt.

## Was überprüft wurde

Am 10. Dezember 2026 geprüft mit azd 1.40.2, `azure.ai.agents` 1.3.1 und `azure.ai.evaluations` 1.0.0-beta.2 (**Beta**).

**Live ausgeführt** für ein eigens dafür erstelltes Microsoft-Foundry-Projekt, indem die von den Workflows ausgeführten Befehle manuell mit einer Entwickleridentität ausgeführt wurden:

- Übernahme von Lektion 4 `azure.yaml` in einen temporären Ordner mit `azd ai agent init --template`, dann `azd deploy --no-prompt`.
- Die fünf Smoke-Testfälle (5 von 5 bestanden), sowohl über das Runner-Skript in [Schritt 2](#step-2-replay-the-smoke-cases) als auch als einfache Anfrage in [`rollback.md`](rollback.md), in Bash und PowerShell.
- Pinnen des Endpunkts auf eine Version, Deployment einer neuen Version, Heraufstufung, Überprüfung der bereitgestellten Version über `agent_reference.version`, Rollback und `azd ai agent delete --version`.
- Die `.agentignore` Änderung: Das eigene `.agentignore`, `azd package` von Lektion 4 legt `azure.yaml` im Codepaket ab. Wenn `azure.yaml` ausgeschlossen war, wurden durch Ändern der Versionsauswahl und erneutes Ausführen von `azd deploy --no-prompt` keine neue Version erstellt.
- Das Auswertungsgate: `create`, `run start`, `run show --wait --fail-on`, `run output export`, und `delete`, einschließlich des Nachweisfilters, eines Schwellenwerts pro Evaluator und der Exitcodes.
- Der Ablauf mit einem temporären Agent pro Pull Request, einschließlich Bereinigung.
- `azd ai agent doctor --local-only` (7 bestanden, 0 fehlgeschlagen, 8 übersprungen).

**Offline geprüft:** `tests/test_agent_cicd.py` parst beide Workflows und prüft die Pins, Berechtigungen, Trigger, Smoke-Tests, Evaluierungsdateien, den Evidenzfilter sowie die Befehle und Flags in dieser README. `actionlint` Mit ShellCheck 1.7.12 wurden für keine der beiden Vorlagen Probleme gemeldet.

**Nicht ausgeführt:**

- Ein auf GitHub gehosteter Workflow-Lauf, daher wurden Umgebungsfreigaben, die OIDC-Anmeldung über einen Runner, das Parallelitätsverhalten während eines Jobs, der auf eine Freigabe wartet, und das Hochladen von Artefakten nicht getestet.
- `azd pipeline config` und `az ad app federated-credential create`. Ihre Beschreibungen stammen aus dem Hilfetext und dem azd-Quellcode.
- Die `microsoft/ai-agent-evals` Aktion.
- Die Mindestmenge an Azure-Rollen. Für die Wiederholung wurde eine Entwickleridentität verwendet.
- Ob beim Löschen eines Agents auch seine Entra-Agentidentität entfernt wird.
- Separate Staging- und Produktionsprojekte. Für die Wiederholung wurde dasselbe Projekt für beide Phasen verwendet.

## Quellen

- [CI einrichten/CD für gehostete Agents mit der Azure Developer CLI](https://learn.microsoft.com/azure/foundry/agents/how-to/set-up-ci-cd-cli) (Vorschau)
- [CI einrichten/CD für einen gehosteten Agent](https://learn.microsoft.com/azure/foundry/agents/quickstarts/set-up-cicd-hosted-agent)
- [So führen Sie eine Evaluierung in GitHub Actions aus](https://learn.microsoft.com/azure/foundry/how-to/evaluation-github-action) (Vorschau)
- [Agent-Evaluierungen mit der azd CLI ausführen](https://learn.microsoft.com/azure/foundry/observability/how-to/azure-developer-cli-evaluation) (Vorschau)
- [Übersicht über die Microsoft Foundry-Evaluierungserweiterung](https://learn.microsoft.com/azure/developer/azure-developer-cli/extensions/foundry-evaluations-extension)
- [Gehostete Agents mit der Azure Developer CLI in die Produktion überführen](https://learn.microsoft.com/azure/foundry/agents/how-to/deploy-hosted-agent-production)
- [Gehostete Agents verwalten](https://learn.microsoft.com/azure/foundry/agents/how-to/manage-hosted-agent)
- [Lebenszyklus der Agent-Entwicklung in Microsoft Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/development-lifecycle)
- [Gehostete Agents im Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Zeitplan für die Modellstilllegung](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule)
- [Mit OpenID Connect bei GitHub Actions bei Azure authentifizieren](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect)
- [Unterstützung der Azure Developer CLI für CI erkunden/CD-Pipelines](https://learn.microsoft.com/azure/developer/azure-developer-cli/configure-devops-pipeline)
- [Versionshinweise zu azd 1.40.2](https://github.com/Azure/azure-dev/releases/tag/azure-dev-cli_1.40.2)
- [Informationen zur Absicherung mit OpenID Connect](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect)
- [Umgebungen für die Bereitstellung verwalten](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments)
- [Referenz zur sicheren Verwendung](https://docs.github.com/en/actions/reference/security/secure-use)
- [Ihre Actions mit Dependabot auf dem neuesten Stand halten](https://docs.github.com/en/code-security/dependabot/working-with-dependabot/keeping-your-actions-up-to-date-with-dependabot)
- [Bedingungen zur Steuerung der Jobausführung verwenden](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
- [`JFolberth/ai-smoketest`](https://github.com/JFolberth/ai-smoketest) und [`microsoft/ai-agent-evals`](https://github.com/microsoft/ai-agent-evals)

## Nächste Schritte

- Den Agent nach der Veröffentlichung überwachen: [Lektion 12: Produktionsüberwachung](../lesson-12-production-monitoring/README.md).
- Den Agent anhand seiner Traces vor der nächsten Veröffentlichung verbessern: [Lektion 9: Agent Optimizer](../lesson-9-agent-optimizer/README.md).
- Geplante Aufgaben für Ihren Agent ausführen: [Lektion 10: Routinen](../lesson-10-routines/README.md).
- Dem Agent Speicher und Skills geben: [Lektion 14: Speicher und Skills](../lesson-14-memory-and-skills/README.md).
- Die Bereitstellung selbst erneut betrachten: [Lektion 4](../lesson-4-agentdeployment/README.md) und [Lektion 5](../lesson-5-hosted-agents-production/README.md).

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->