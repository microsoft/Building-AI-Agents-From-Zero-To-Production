# Lektion 8: Gehostete Agents auf Ihrem eigenen AKS-Cluster (Vorschau)

In [Lektion 4](../lesson-4-agentdeployment/README.md) haben Sie einen gehosteten Agent bereitgestellt, und Microsoft
Foundry hat ihn für Sie ausgeführt. In [Lektion 5](../lesson-5-hosted-agents-production/README.md) haben Sie
gelernt, wie Sie ihn verwalten. Für viele Teams ist das der richtige Punkt, um aufzuhören.

Manche Organisationen haben eine weitere Anforderung: **Agent-Workloads müssen innerhalb der
Kubernetes-Umgebung ausgeführt werden, die sie bereits betreiben,**, mit eigenem Netzwerk, eigenen Richtlinien, Überwachung und
Kapazitätsplanung. Foundrys Funktion **Gehosteter Agent auf Ihrem eigenen AKS-Cluster** auch bezeichnet als
**Bring Your Own AKS (BYO AKS)**, ist für diesen Fall gedacht. Ihr Agent wird auf einem Azure
Kubernetes Service- (AKS-) Cluster ausgeführt, der Ihnen gehört, und **Foundry Agent Service bleibt der Ort, an dem
Sie ihn bereitstellen, versionieren und aufrufen**.

> **Vorschau.** Gehosteter Agent auf Ihrem eigenen AKS-Cluster befindet sich in der **öffentlichen Vorschau**. Es gelten die
> [zusätzlichen Nutzungsbedingungen für Microsoft Azure-Vorschauen](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; der Funktionsumfang kann sich ändern, und Microsofts eigenes Beispiel wird als *keine* für den
> Produktiveinsatz geeignete Vorlage beschrieben. Außerdem benötigen Sie ein für die Vorschau freigeschaltetes
> Abonnement und eine freigeschaltete Region. Für AKS-Knoten, die Modelbereitstellung, die Containerregistrierung, den Speicher und die Telemetrie
> **fallen Azure-Gebühren an**.

> **Was in diesem Repository validiert wird.** Das Preflight-Tool, der Beispiel-Agent, das
> Manifest und die Tests in dieser Lektion werden durch Offline-CI-Prüfungen ohne Azure-Konto abgedeckt.
> Das Container-Image wurde lokal erstellt: `/readiness` gab HTTP 200 zurück und die Docker-Health-
> Prüfung war erfolgreich. Der von GitHub gehostete Workflow wurde noch nicht ausgeführt. Die
> Bereitstellungs-, Deployment- und Clusterüberprüfungsschritte folgen Microsoft Learn und dem
> offiziellen Beispiel, aber dieser Kurs hat sie **nicht durchgehend ausgeführt**: sie benötigen ein für die Vorschau freigeschaltetes
> Abonnement und kostenpflichtige AKS-Knoten. Insbesondere ist das `gpt-5.1` Deployment mit
> `FoundryChatClient` die Wahl dieses Kurses; das offizielle Beispiel verwendet `gpt-oss-120b`. Prüfen Sie den
> [Artikel zur Verfügbarkeit des Features](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> auf den aktuellen Status, bevor Sie Ihre Planung auf ein Feature stützen.

## Lernziele

Am Ende dieser Lektion können Sie:

- entscheiden, wann ein Agent auf **Ihrem eigenen AKS-Cluster** statt auf Foundry-verwalteter Infrastruktur gehostet werden sollte.
- erläutern, **wer was betreibt** ((Foundry, Sie und Azure)) und welche **Identitäten** beteiligt sind.
- die Vorschau- **Einschränkungen** auflisten, die sich auf Ihren Entwurf auswirken, bevor Sie mit dem Erstellen beginnen.
- **einen AKS-Cluster** mithilfe eines ausführbaren Preflight-Tools anhand der dokumentierten Anforderungen überprüfen.
- ein `azure.yaml` lesen, das ein Foundry-Projekt mit einem Cluster verbindet und einen **Container-**
  Agent bereitstellt.
- den Agent bereitstellen, aufrufen und überwachen und wissen, welche Teile Sie selbst überwachen müssen.

---

## Voraussetzungen

1. Sie haben [Lektion 4](../lesson-4-agentdeployment/README.md) (abgeschlossen und wissen, was ein gehosteter Agent ist,)
   und [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Ein Azure-Abonnement und eine Region, **die für die BYO-AKS-Vorschau freigeschaltet sind**. Damit Foundry
   die unterstützenden Identitäten und Rollenzuweisungen erstellen kann, benötigt Ihr Konto **Besitzer**, oder
   **Mitwirkender** sowie **Administrator der rollenbasierten Zugriffssteuerung**, für das Abonnement.
   Ein Administrator kann diese Ressourcen vorab bereitstellen; siehe
   [manuelles Vorbereiten von Ressourcen](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources).
3. Kontingent für eine `gpt-5.1` Global-Standard-Bereitstellung und für den AKS-Agent-Knotenpool.
4. Lokale Tools: Azure CLI, **Azure Developer CLI (`azd`) 1.27.1 oder höher**, Python 3.13,
   `kubectl` und Azure `kubelogin`.
5. Die von der Vorschau verwendeten Erweiterungen:

   ```bash
   az extension add --name aks-preview --upgrade
   az extension add --name application-insights --upgrade
   azd extension install microsoft.foundry --source azd
   ```

Für die Offline-Abschnitte dieser Lektion (das Preflight-Tool und die Tests) benötigen Sie lediglich die Kurs-
Abhängigkeiten aus dem Stammverzeichnis des Repositorys (`python -m pip install -r requirements.txt`).

---

## 1. Warum Agents auf Ihrem eigenen AKS-Cluster hosten?

Betrachten Sie es als Entscheidung darüber, **wo die Rechenleistung ausgeführt wird**. Der Agent-Code, das Responses-Protokoll und
die Art, wie Sie den Agent aufrufen, bleiben unverändert. Nur der Eigentümer der zugrunde liegenden Maschinen ändert sich.

| Wählen Sie ... | Wann |
|---|---|
| **Foundry-verwaltetes Hosting** (Lektionen 4 und 5) | Sie möchten möglichst wenig Betriebsaufwand. Microsoft betreibt die Hosting-Infrastruktur. Dies ist die Standardoption und bietet die meisten Funktionen. |
| **Ihr eigener AKS-Cluster** (diese Lektion) | Richtlinien verlangen, dass Workloads innerhalb Ihrer Kubernetes-Umgebung ausgeführt werden; Sie verfügen bereits über AKS-Governance, Netzwerk, Überwachung und Kapazitätsverfahren; oder Sie benötigen kundenseitig verwaltetes Netzwerk, Identitäten, Speicher und eine Containerregistrierung für die Agent-Rechenleistung. |

Die Verantwortung ist **geteilt**:

| Microsoft verwaltet | Sie verwalten |
|---|---|
| Foundry Agent Service und seine APIs | Den AKS-Cluster, Knotenpools, Kubernetes-Versionen und Knoten-Images |
| Die Bereitstellung und Aktualisierung der in Ihrem Cluster installierten Foundry-Komponenten | Virtuelle Netzwerke, DNS, Routen, Firewalls und private Endpunkte |
| Agent-Orchestrierung und authentifiziertes Aufruf-Routing | Verwaltete Identitäten, Rollenzuweisungen, Speicher und Azure Container Registry |
| Den Zustand des Foundry-Diensts | Agent-Code, Container-Images, Clusterkapazität und Ihre eigene Überwachung |

> **Wichtiger Hinweis:** Mit BYO AKS geht der **Betrieb** auf Sie über. Wenn niemand in Ihrem Team Knoten-
> Images patchen und die Größe von Knotenpools anpassen möchte, bleiben Sie beim Foundry-verwalteten Hosting.

---

## 2. Funktionsweise

Foundry bleibt der **Einstiegspunkt des Diensts**. Der Agent wird als Kubernetes-Workload in einem
dedizierten, isolierten Knotenpool in Ihrem Cluster ausgeführt. Die von Foundry installierten Komponenten, (eine AKS-Erweiterung,)
wandeln Agent-Bereitstellungen in Kubernetes-Ressourcen um und leiten Anfragen an diese weiter.

```mermaid
flowchart LR
    Client[Your app or azd] -->|invoke| FAS[Foundry Agent Service]
    subgraph YOURS["Your Azure subscription"]
        subgraph AKS["Your AKS cluster"]
            Router[foundry-router]
            Pool["Agent node pool<br/>(Kata sandbox)"]
        end
        ACR[(Container Registry)]
        Store[(Session snapshot storage)]
        Model[(Model deployment)]
    end
    FAS -->|authenticated request| Router --> Pool
    Pool -->|workload identity| Model
    Pool --> Store
    ACR -->|kubelet pulls image| Pool
```

Fünf Identitäten sorgen für eine klare Trennung der Zuständigkeiten. Wenn Sie wissen, welche welche ist, sparen Sie Stunden bei der
Fehlersuche:

| Identität | Zweck |
|---|---|
| **Sie (die betreibende Person)** | Erstellt die Hosting-Konfiguration und stellt Agents bereit. Wird nicht vom ausgeführten Agent verwendet. |
| **Verwaltete Hosting-Identität** | Foundry verwendet sie, um die Foundry-Komponenten in Ihrem Cluster zu installieren und zu verwalten. |
| **Verwaltete Workload-Identität** | Wird von Agent-Workloads verwendet, um auf den Speicher für Sitzungs-Snapshots zuzugreifen. |
| **AKS-Kubelet-Identität** | Authentifiziert den Knoten, wenn er Ihr Agent-Image aus Azure Container Registry abruft. Der Agent-Container ruft sein eigenes Image nicht ab. |
| **Agent-Instanzidentität** | Die Identität des bereitgestellten Agents selbst. Sie benötigt Zugriff auf Ihr **Modell**. |

Agent-Sitzungen werden angehalten und fortgesetzt, indem das Home-Verzeichnis jeder Sitzung in ein
Speicherkonto **archiviert wird, das Ihnen gehört**. Microsoft verwaltet dessen Inhalte, die geändert oder gelöscht werden können,
ohne Vorankündigung. Behandeln Sie sie als Plattformstatus und nicht als Speicherort für Ihre eigenen Daten.

Lesen Sie den vollständigen [Architekturartikel](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
zu Netzwerkflüssen, internem TLS und der Zertifikatsverwaltung.

---

## 3. Prüfen Sie die Einschränkungen, bevor Sie mit dem Erstellen beginnen

Viele Funktionen gehosteter Agents funktionieren bei beiden Hostingoptionen gleich, aber nicht alle. Planen Sie
angesichts dieser Unterschiede ((Stand der Vorschau im Dezember 2026); prüfen Sie stets erneut den
[Artikel zur Verfügbarkeit des Features](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**In der Vorschau nicht unterstützt:**

- **Bereitstellung aus Quellcode.** In Lektion 4 `azure.yaml` wird `codeConfiguration`verwendet. Auf AKS
  müssen Sie stattdessen ein **Container-Image** bereitstellen. Deshalb hat diese Lektion ein eigenes
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direkte Veröffentlichung in Microsoft 365 Copilot und Teams.
- Sitzungsrechenbefehle und freigegebene Sitzungsports.
- Azure-Policy-Governance für ausgehenden Datenverkehr, Speicher-Snapshots beim Start und den privaten Skill-Katalog.
- Der **Microsoft-Copilot-Harness**. ist eine Laufzeitumgebung für Prompt-Agents (siehe
  [Lektion 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  und gilt daher hier nicht.

**Verfügbar, mit Unterschieden:**

- Die Anzahl gleichzeitiger Sitzungen hängt von **der Kapazität Ihres Knotenpools**, und nicht von einer festen Plattformgrenze ab.
- Richtlinien für ausgehenden Netzwerkverkehr sind verfügbar, mit Ausnahme von headern, die durch Geheimnisse gespeist werden.
- Terraform funktioniert als **eigenständiges** Terraform, aber nicht über `azd`.
- Drittanbieter-Registrierungen (JFrog, Harbor) funktionieren über einen Kubernetes-Anbieter für Anmeldeinformationen, den Sie
  auf den Knoten installieren.

**Bekanntes Problem:** In Japan West, Poland Central, Switzerland West, UK West und West Central US
wird der Datenverkehr von Foundry zu Ihrem Cluster über das **öffentliche** Netzwerk geleitet, selbst bei einem benutzerdefinierten virtuellen
Netzwerk.

---

## 4. Schritt 1: Überprüfen Sie Ihren Cluster

Ein Cluster, der fast richtig konfiguriert ist, verursacht spät und schrittweise Fehler. Für die Vorschau sind bestimmte Einstellungen erforderlich. Prüfen Sie sie daher
zuerst. Diese Lektion enthält [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), ein kleines Tool, das
die Ausgabe von `az aks show` ausliest und jede dokumentierte Anforderung als **BESTANDEN**, **FEHLGESCHLAGEN**
oder **WARNUNG**.

| Bereich | Anforderung |
|---|---|
| Cluster | AKS **Standard** (nicht Automatic), Kubernetes **1.31 oder höher**, verwaltete Identität (kein Dienstprinzipal) |
| Netzwerk | **Azure CNI Overlay** oder **Azure CNI Pod Subnet**, mit aktivierter **Netzwerkrichtlinie** aktiviert (kubenet und Azure CNI Node Subnet werden nicht unterstützt) |
| Identität | **OIDC-Aussteller** und **Workload Identity** aktiviert |
| Agent-Pool | Ein dedizierter **Benutzer-** Pool auf **Azure Linux** mit **`KataVmIsolation`**, mindestens einem Knoten, Knoten-Image `AKSAzureLinux-V3katagen2-202608.14.0` oder höher und der Bezeichnung `agents.ai.azure.com/sandbox-node=true` |
| Zustand | Der Cluster **und** der Agent-Pool melden beide `Succeeded` |
| Region | Der Cluster befindet sich in derselben **Region** wie das Foundry-Konto und im selben Abonnement |

Führen Sie es für Ihren Cluster aus (schreibgeschützt; es ruft nur `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Oder führen Sie es mit gespeicherter Ausgabe aus, ganz ohne Azure-Zugriff:

```bash
az aks show --resource-group <aks-resource-group> --name <aks-name> --output json > cluster.json
python lesson-8-hosted-agents-on-aks/aks_preflight.py --cluster-json cluster.json
```

So sieht ein Cluster mit einigen Fehlern aus (dies ist ein synthetisches Beispiel):

```text
AKS preflight for cluster 'aks-demo'
[PASS] Kubernetes version: 1.36.3 meets the 1.31 minimum
[PASS] AKS Standard: SKU Base is supported
[FAIL] Network plugin: kubenet isn't supported; use Azure CNI Overlay or Azure CNI Pod Subnet (kubenet and Azure CNI Node Subnet fail)
[FAIL] Network policy: Network policy is not enabled on the cluster
[PASS] Cluster identity: Managed identity (SystemAssigned)
[FAIL] OIDC issuer: Enable the OIDC issuer (--enable-oidc-issuer)
[PASS] Workload Identity: Enabled
[PASS] Cluster provisioning: Succeeded
[PASS] Agent pool 'sandbox': mode: User mode
[PASS] Agent pool 'sandbox': OS: Azure Linux
[PASS] Agent pool 'sandbox': Kata isolation: workloadRuntime KataVmIsolation
[PASS] Agent pool 'sandbox': nodes: 1 node(s)
[FAIL] Agent pool 'sandbox': node image: AKSAzureLinux-V3katagen2-202607.30.1 is older than AKSAzureLinux-V3katagen2-202608.14.0; upgrade the node image
[PASS] Agent pool 'sandbox': provisioning: Succeeded
[PASS] Region match: Cluster and Foundry account are both in westus2
11 passed, 4 failed, 0 warning(s)
```

Der Exitcode ist `0` wenn nichts fehlschlägt, `1` wenn eine Anforderung fehlschlägt und `2` wenn der Cluster
nicht gelesen werden kann, sodass Sie es in einer Pipeline verwenden können. Das Tool gibt niemals Abonnement- oder Ressourcen-IDs aus.

> **Ein erfolgreiches Ergebnis ist notwendig, aber nicht hinreichend.** Das Tool überprüft weder Netzwerk- noch
> Firewallregeln, Berechtigungen, Kontingent oder Freischaltung der Vorschau.

Sie haben keinen kompatiblen Cluster? Das offizielle Beispielrepository
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
enthält ein `provision_aks` Skript, das einen Cluster erstellt (Azure CNI Overlay, OIDC, Workload Identity
und einen Kata-Sandbox-Pool). Führen Sie es zunächst ohne `-Apply` aus, um den Plan zu überprüfen, und führen Sie dann
das Preflight-Tool für das Ergebnis aus.

---

## 5. Schritt 2: Planen Sie Netzwerk und Berechtigungen

Foundry muss Ihren Cluster erreichen können, und Ihre Agents müssen ihre Abhängigkeiten erreichen können. Gehen Sie die
[Netzwerk- und Firewallregeln](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**durch,** bevor

- **Sie die Bereitstellung vornehmen. Besonders wichtig sind häufig folgende Punkte:.** Eingehend `foundry-router` Foundry erreicht den
  Dienst im Cluster. Bei privatem (Netzwerk erlauben Sie TCP 443 vom delegierten Foundry-Subnetz aus `/27` mit einem
  oder größeren Subnetz, `Microsoft.App/environments`) das an
  für den internen Load Balancer delegiert ist. Wenn Ihr Foundry- (Konto keine private Einbindung virtueller Netzwerke verwendet),
  und in den unten aufgeführten Regionen mit bekannten Problemen **verwendet Foundry stattdessen einen** öffentlichen
  `AzureMachineLearning` Load Balancer: Erlauben Sie TCP 443 zu dessen IP-Adresse vom (`AzureCloud` Diensttag aus,)in East US 2 und Sweden Central
  und platzieren Sie keinen Proxy oder keine Web Application Firewall davor, die TLS beendet.
- **Ausgehend.** Erlauben Sie den Zugriff auf die AKS-Erweiterung, Microsoft Container Registry, Microsoft Entra ID,
  Ihre Registrierung, den Sitzungssnapshot-Speicher, die Telemetrie und Ihre Foundry-Endpunkte. Wenden Sie keine
  TLS-Überprüfung auf die AKS-Steuerungsebene, Microsoft Container Registry oder die Entra-Anmeldung an.
- **Das Blockieren dieser Endpunkte kann dazu führen, dass die Bereitstellung oder Aktualisierung der Erweiterung eine Zeitüberschreitung verursacht,**, daher ist ein
  hängengebliebenes `azd provision` oft auf ein Firewallproblem zurückzuführen.

---

## 6. Schritt 3: Agent und Manifest lesen

Das Beispiel ist absichtlich klein gehalten, damit das **Hosting** im Mittelpunkt der Lektion steht, nicht der Agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ist ein gewöhnlicher Agent des Microsoft Agent Framework, der über
`ResponsesHostServer`bereitgestellt wird – genau wie in Lektion 4. Die einzige Ergänzung ist ein Tool,
`describe_runtime`das Fakten über den Prozess meldet, der (den Hostnamen und die Python-Version zurückgibt
und angibt, ob Kubernetes-Dienstvariablen vorhanden sind). Die Anweisungen weisen das Modell an, diese zu melden
nur das zurück, was das Tool zurückgibt, sodass der Agent niemals *behauptet* ohne Nachweis auf AKS zu laufen.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** erstellt das Image. Ein Image eines gehosteten Agents muss auf Port
auf **8088** lauschen und `/readiness`antworten, wie es in Lektion 4 der Fall ist.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** kommt BYO AKS ins Spiel. Drei Teile sind wichtig:

```yaml
services:
  ai-project:
    host: azure.ai.project
    agentHosting:
      clusterResourceId: ${AKS_RESOURCE_ID}   # connects the Foundry project to your cluster
    deployments:
      - name: gpt-5.1                         # azd creates the model deployment
        ...
  aks-agent:
    host: azure.ai.agent
    kind: hosted
    project: agent
    docker:
      path: Dockerfile
      remoteBuild: true                       # build the image in ACR, not on your machine
```

- `agentHosting.clusterResourceId` gibt an `azd` mit welchem Cluster das Foundry-Projekt verbunden werden soll.
  Ohne diese Angabe `azd` wird diese Verbindung nicht hergestellt. (Wenn Sie die Foundry-Ressource im
  Azure-Portal erstellen und **Connected AKS cluster**, auswählen, stellt das Portal die Verbindung her, und Sie
  entfernen diesen Block.)
- `docker` mit `remoteBuild: true` wird ein **Container**. Es gibt kein `codeConfiguration`,
  da die Bereitstellung aus Quellcode auf AKS nicht unterstützt wird.
- Die Modellbereitstellung ist `gpt-5.1`, der Kursstandard. Das offizielle Microsoft-Beispiel verwendet
  `gpt-oss-120b` und wechselt dafür die Clientbibliotheken; dieses Beispiel verwendet weiterhin dasselbe
  `FoundryChatClient` wie der Rest des Kurses.

> **Hinweis.** Das Foundry-Konto und der AKS-Cluster müssen sich in derselben **Region** und im selben
> Abonnement befinden. Setzen Sie `AZURE_LOCATION` auf die Region des Clusters.

---

## 7. Schritt 4: Ressourcen einrichten und deployen

Führen Sie diese Befehle in `lesson-8-hosted-agents-on-aks`.
Platzhalter durch Ihre eigenen Werte und **committen Sie diese niemals**; `azd` speichert Umgebungswerte in einem
von Git ignorierten `.azure/` Ordner.

**1. Aktivieren Sie die Vorschau in der Shell, in der `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**2. Erstellen Sie eine Umgebung und verweisen Sie auf Ihren Cluster:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**3. Stellen Sie Foundry bereit (Konto, Projekt, Modell und AKS-Verbindung)und deployen Sie anschließend den Agenten:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Fahren Sie fort, wenn das JSON `instance_identity.principal_id`enthält. Das ist die **Agent-Instanz
Identität** aus Schritt 2.

**4. Gewähren Sie dem Agenten Zugriff auf das Modell.** Die Erweiterung weist Ihnen diese Rolle nicht zu. Verwenden Sie den
der **Agent-Instanz** als Prinzipal, nicht die Hosting- oder Workload-Identität, und legen Sie als Bereich das
Foundry-Konto fest, in dem die Modellbereitstellung gehostet wird:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Prüfen Sie die Bereitschaft und sprechen Sie mit dem Agenten:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Die zweite Antwort sollte `ORCHID`enthalten. Das zeigt, dass die Foundry-Sitzung die
Unterhaltung beibehalten hat. `azd ai agent doctor` testet keine Modellaufrufe; der Aufruf ist also der eigentliche Test.
Rollenzuweisungen können einige Minuten benötigen, bis sie wirksam werden. Falls der erste Aufruf mit einem
Autorisierungsfehler fehlschlägt, warten Sie und versuchen Sie es erneut.

---

## 8. Schritt 5: Überprüfen und betreiben

Verwenden Sie **schreibgeschützte** Befehle, um zu sehen, wie Foundry Ihren Agenten bereitgestellt hat. Foundry verwaltet diese
Ressourcen. Sehen Sie sie sich also an, aber ändern Sie nichts.

Die drei Kubernetes-Tools (`az aks get-credentials`, `kubelogin` und `kubectl`) müssen alle dieselbe
Datei für **kubeconfig verwenden.**. Diese Lektion verwendet eine dedizierte Datei, damit die Befehle Ihre
anderen Clusterkontexte nicht ändern können. Außerdem wird `KUBECONFIG` gesetzt, damit jedes Tool sie findet. Eine Umgebungsvariable
gilt nur für die aktuelle Shell. Führen Sie daher alle diese Befehle in einer Sitzung aus.

```powershell
New-Item -ItemType Directory -Path .azure -Force | Out-Null
$env:KUBECONFIG = Join-Path $PWD.Path '.azure/lesson-kubeconfig'
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file $env:KUBECONFIG
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

```bash
mkdir -p .azure
export KUBECONFIG="$PWD/.azure/lesson-kubeconfig"
az aks get-credentials --subscription "<subscription-id>" --resource-group "<aks-resource-group>" --name "<aks-name>" --file "$KUBECONFIG"
kubelogin convert-kubeconfig -l azurecli
kubectl get namespaces
kubectl -n foundry-system get svc foundry-router
kubectl -n foundry-system get pods -l app.kubernetes.io/component=router
```

Suchen Sie in der Namespace-Liste nach `foundry-system` und dem Namespace Ihres Projekts. Der
`foundry-router` Dienst sollte eine Load-Balancer-IP-Adresse haben (und keine `<pending>`) und sein Pod sollte
den Status `Ready`haben. Der `.azure/` Ordner wird von Git ignoriert, sodass die kubeconfig niemals in einem Commit landet.

Lesen Sie die eigenen Protokolle des Agents über Foundry aus. Verwenden Sie dazu die Sitzungs-ID, die `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Unter AKS gibt es zwei Ebenen der Beobachtbarkeit. Foundry zeichnet **aufrufbezogene Traces auf Dienstebene** in der mit Ihrem Projekt verbundenen
Application-Insights-Ressource auf. **Sie** sind für den Zustand von Knoten,
Kubernetes, Netzwerk, Registry und Speicher sowie für jeden von Ihnen betriebenen OpenTelemetry-Collector verantwortlich.

**Problembehandlung**

| Symptom | Prüfen |
|---|---|
| `azd provision` oder die Installation der Erweiterung läuft in ein Timeout | Ausgehende Regeln für die AKS-Erweiterung und die Endpunkte der Microsoft Container Registry |
| `azd provision` schlägt mit einem Berechtigungsfehler fehl | Sie benötigen die Rolle „Owner“ oder „Contributor“ zusammen mit „Role Based Access Control Administrator“. Bitten Sie andernfalls einen Administrator, [die Ressourcen manuell vorzubereiten](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Der Aufruf schlägt mit einem Modellautorisierungsfehler fehl | Die Rolle gilt für den **Prinzipal der** Agent-Instanz und ist auf das **Konto, das das Modell hostet, beschränkt**; Warten Sie, bis die Zuweisung wirksam wird |
| Noch keine `instance_identity.principal_id` vorhanden | Die Bereitstellung ist noch nicht abgeschlossen. Warten Sie und führen Sie dann erneut `azd ai agent show --output json` aus und `azd ai agent doctor` |
| Foundry kann den Cluster nicht erreichen | `foundry-router` hat eine Load-Balancer-IP-Adresse, die eingehende Regel stimmt damit überein und die Region steht nicht auf der Liste bekannter Probleme |
| Die AKS-Einstellung wird von `azd` | nicht erkannt. Sie haben `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` in **dieser** Shell festgelegt, und Ihre `microsoft.foundry` Erweiterung unterstützt BYO AKS ((im offiziellen Beispiel wird darauf hingewiesen, dass das Standardpaket eine Vorschaufunktion möglicherweise noch nicht enthält)) |
| `kubectl` zeigt den falschen Cluster an oder fordert Sie zur Anmeldung auf | `KUBECONFIG` verweist in dieser Shell auf die Datei der Lektion **in dieser Shell**. Führen Sie `kubectl config current-context`aus und führen Sie dann `kubelogin convert-kubeconfig -l azurecli` erneut aus |

Weitere Diagnosen finden Sie im offiziellen
[Leitfaden zur Problembehandlung](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
.

Informationen zu Bewertungsschranken für Pull Requests, Smoke-Tests und der schrittweisen Einführung von Agent-Versionen finden Sie unter
[Lektion 13: CI/CD für Agents](../lesson-13-agent-cicd/README.md).

Informationen zu Bewertungsschranken für Pull Requests, Smoke-Tests und der schrittweisen Einführung von Agent-Versionen finden Sie unter
[Lektion 13: CI/CD für Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Bereinigen

AKS-Knoten, Registry, Speicher und Modellbereitstellung verursachen weiterhin Kosten, bis Sie
sie löschen. Wenn Sie fertig sind, befolgen Sie den genehmigten Prozess Ihrer Organisation, zum Beispiel indem Sie die
Ressourcengruppe löschen, die die Foundry-Ressourcen enthält:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Löschen Sie den AKS-Cluster separat, wenn Sie ihn für diese Lektion erstellt haben, und entfernen Sie die lokale
kubeconfig, damit keine Clusteranmeldeinformationen zurückbleiben. Löschen Sie keine Ressourcen, die Ihnen nicht gehören.

```powershell
Remove-Item .azure/lesson-kubeconfig -ErrorAction SilentlyContinue
Remove-Item Env:KUBECONFIG -ErrorAction SilentlyContinue
```

```bash
rm -f .azure/lesson-kubeconfig
unset KUBECONFIG
```

---

## Offline-Teile testen

Führen Sie im Stammverzeichnis des Repositorys Folgendes aus:

```bash
python -m unittest -v tests.test_aks_hosting
```

Die Tests prüfen jede Vorabbedingung (und ob jede einzelne fehlschlagen kann), sowohl die Azure-CLI- als auch die
ARM-REST-Eigenschaftsnamen, dass der Bericht niemals Ressourcen-IDs ausgibt, die Invarianten des Manifests
(die Verbindung zu AKS herstellen, einen Container deployen, kein `codeConfiguration`)verwenden und dass der Agent startet und
`/readiness` im Prozess antwortet. CI führt außerdem `azd ai agent doctor --local-only` für das Manifest aus.

---

## Praktische Übungen

1. **Fehler finden.** Speichern Sie die Ausgabe von `az aks show` für einen Testcluster und führen Sie die Vorabprüfung aus.
   Beheben Sie jeden fehlgeschlagenen Check oder erklären Sie, warum Sie ihn bei einem bestehenden Cluster nicht ändern können.
2. **Einen Host auswählen.** Entscheiden Sie für (a) eine Hackathon-Demo, (b) eine Bank, deren Richtlinien vorschreiben, dass die gesamte Rechenleistung innerhalb
   des Kubernetes-Clusters ihres eigenen Abonnements ausgeführt wird, und (c) ein Team ohne Kubernetes-Kenntnisse, ob Foundry-verwaltetes Hosting oder ein eigener AKS-Cluster besser geeignet ist, und begründen Sie Ihre Wahl.
   Vergleichen Sie Foundry-verwaltetes Hosting mit einem eigenen AKS-Cluster und begründen Sie Ihre Wahl.
3. **Das Manifest lesen.** Suchen Sie in `azure.yaml`die Zeile, die festlegt, wo der Agent ausgeführt wird. Was
   passiert mit demselben `azure.yaml` wenn Sie sie löschen?
4. **Identitäten zuordnen.** Nennen Sie für jeden Schritt ((Image-Pull, Sitzungssnapshot, Modellaufruf und Installation der
   Foundry-Erweiterung)) die Identität, die ihn ausführt.
5. **Einen Agenten aus Lektion 4 umstellen.** Was müssen Sie in `azure.yaml` aus Lektion 4 ändern, um
   den Agenten auf AKS zu deployen, und auf welche Funktionen aus Lektion 4 müssten Sie verzichten?

---

## Ressourcen

- [Gehosteter Agent auf Ihrem eigenen AKS-Cluster (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Schnellstart: Einen gehosteten Agenten auf AKS deployen (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Voraussetzungen und AKS-Anforderungen (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektur und Ressourcen (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Verfügbarkeit von Funktionen und Einschränkungen (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Netzwerk- und Firewallregeln für BYO-AKS konfigurieren (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ressourcen für gehostete Agents auf Ihrem AKS-Cluster manuell vorbereiten](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Problembehandlung für gehostete Agents auf Ihrem eigenen AKS-Cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Offizielles Beispiel: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Gehostete Agents in Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentation zu Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->