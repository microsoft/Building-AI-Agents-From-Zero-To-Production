# Lektion 8: Gehostete Agents auf Ihrem eigenen AKS-Cluster (Vorschau)

In [Lektion 4](../lesson-4-agentdeployment/README.md) haben Sie einen gehosteten Agent bereitgestellt, und Microsoft
Foundry hat ihn für Sie ausgeführt. In [Lektion 5](../lesson-5-hosted-agents-production/README.md) haben Sie
gelernt, wie Sie ihn verwalten. Für viele Teams ist das der richtige Punkt, um aufzuhören.

Einige Organisationen haben eine weitere Anforderung: **Agent-Workloads müssen innerhalb der
Kubernetes-Umgebung ausgeführt werden, die sie bereits betreiben**, mit eigenem Netzwerk, eigenen Richtlinien, eigener Überwachung und
Kapazitätsplanung. Die Foundry-Funktion **Gehosteter Agent auf Ihrem eigenen AKS-Cluster** auch bekannt als
**Bring Your Own AKS (BYO AKS)**, ist für diesen Anwendungsfall gedacht. Ihr Agent läuft auf einem Azure
Kubernetes Service- (AKS-) Cluster, der Ihnen gehört, und **Foundry Agent Service bleibt der Ort, an dem
Sie ihn bereitstellen, versionieren und aufrufen**.

> **Vorschau.** Gehosteter Agent auf Ihrem eigenen AKS-Cluster befindet sich in der **öffentlichen Vorschau**. Es gelten die
> [Zusätzlichen Nutzungsbedingungen für Microsoft Azure-Vorschauen](https://azure.microsoft.com/support/legal/preview-supplemental-terms/)
> ; der Funktionsumfang kann sich ändern, und das eigene Beispiel von Microsoft wird als *keine* für die
> Produktion geeignete Vorlage beschrieben. Außerdem ist ein Abonnement und eine Region erforderlich, die für die
> Vorschau aktiviert sind. AKS-Knoten, die Modellbereitstellung, die Containerregistrierung, Speicher und Telemetrie verursachen
> **Azure-Kosten**.

> **Was in diesem Repository überprüft wurde.** Das Vorabprüfungs-Tool, der Beispiel-Agent, das
> Manifest und die Tests in dieser Lektion werden durch Offline-CI-Prüfungen ohne Azure-Konto abgedeckt.
> Das Containerimage wurde lokal erstellt: `/readiness` gab HTTP 200 zurück, und die Docker-Health-
> Prüfung war erfolgreich. Der auf GitHub gehostete Workflow wurde noch nicht ausgeführt. Die
> Bereitstellungs-, Deployment- und Clusterüberprüfungsschritte folgen Microsoft Learn und dem
> offiziellen Beispiel, wurden in diesem Kurs jedoch **nicht vollständig von Anfang bis Ende ausgeführt**: sie erfordern ein für die Vorschau aktiviertes
> Abonnement und kostenpflichtige AKS-Knoten. Insbesondere ist die `gpt-5.1` Bereitstellung mit
> `FoundryChatClient` die Wahl dieses Kurses; das offizielle Beispiel verwendet `gpt-oss-120b`. Prüfen Sie den Artikel zur
> [Verfügbarkeit der Funktion](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
> auf den aktuellen Status, bevor Sie Ihre Planung auf eine Funktion stützen.

## Lernziele

Am Ende dieser Lektion können Sie:

- Entscheiden, wann Sie einen Agent auf **Ihrem eigenen AKS-Cluster** statt auf von Foundry verwaltetem Hosting hosten sollten.
- Erklären, **wer was betreibt** (Foundry, Sie und Azure) und welche **Identitäten** beteiligt sind.
- Die Einschränkungen der Vorschau **auflisten** , die Ihre Planung vor dem Erstellen beeinflussen.
- **Einen AKS-Cluster** mithilfe eines ausführbaren Vorabprüfungs-Tools anhand der dokumentierten Anforderungen überprüfen.
- Ein `azure.yaml` lesen, das ein Foundry-Projekt mit einem Cluster verbindet und einen **Container-**
  Agent bereitstellt.
- Den Agent bereitstellen, aufrufen und überwachen und wissen, welche Teile Sie selbst überwachen müssen.

---

## Voraussetzungen

1. Sie haben [Lektion 4](../lesson-4-agentdeployment/README.md) (abgeschlossen und wissen, was ein gehosteter Agent ist)
   und [Lektion 5](../lesson-5-hosted-agents-production/README.md).
2. Ein Azure-Abonnement und eine Region, **die für die BYO-AKS-Vorschau aktiviert sind**. Damit Foundry die unterstützenden Identitäten und Rollenzuweisungen erstellen kann,
   benötigt Ihr Konto **Besitzer**, oder
   **Mitwirkender** sowie **Administrator für rollenbasierte Zugriffssteuerung**, für das Abonnement.
   Ein Administrator kann diese stattdessen vorab bereitstellen; siehe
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

Für die Offline-Teile dieser Lektion (das Vorabprüfungs-Tool und die Tests) benötigen Sie nur die Kurs-
Abhängigkeiten aus dem Stammverzeichnis des Repositorys (`python -m pip install -r requirements.txt`).

---

## 1. Warum Agents auf Ihrem eigenen AKS-Cluster hosten?

Betrachten Sie es als Entscheidung darüber, **wo sich die Rechenleistung befindet**. Der Agent-Code, das Responses-Protokoll und
die Art, wie Sie den Agent aufrufen, bleiben gleich. Nur die zugrunde liegenden Rechner wechseln den Besitzer.

| Auswahl … | Wann |
|---|---|
| **Von Foundry verwaltetes Hosting** (Lektion 4 und 5) | Sie möchten möglichst wenig Betriebsaufwand. Microsoft betreibt die Hosting-Infrastruktur. Dies ist die Standardoption und bietet die meisten Funktionen. |
| **Ihr eigener AKS-Cluster** (diese Lektion) | Richtlinien verlangen, dass Workloads innerhalb Ihrer Kubernetes-Umgebung ausgeführt werden; Sie verfügen bereits über AKS-Governance sowie Verfahren für Netzwerk, Überwachung und Kapazität; oder Sie benötigen kundenseitig verwaltetes Netzwerk, Identitäten, Speicher und Registrierung für die Agent-Rechenleistung. |

Die Verantwortung ist **geteilt**:

| Microsoft verwaltet | Sie verwalten |
|---|---|
| Foundry Agent Service und seine APIs | Den AKS-Cluster, Knotenpools, Kubernetes-Versionen und Knotenimages |
| Die in Ihrem Cluster installierten Foundry-Komponenten bereitstellen und aktualisieren | Virtuelle Netzwerke, DNS, Routen, Firewalls und private Endpunkte |
| Agent-Orchestrierung und authentifiziertes Aufruf-Routing | Verwaltete Identitäten, Rollenzuweisungen, Speicher und Azure Container Registry |
| Den Zustand des Foundry-Diensts | Agent-Code, Containerimages, Clusterkapazität und Ihre eigene Überwachung |

> **Wichtiger Punkt:** BYO AKS überträgt den **Betrieb** auf Sie. Wenn niemand in Ihrem Team Knoten-
> Images patchen und Knotenpools dimensionieren möchte, bleiben Sie beim von Foundry verwalteten Hosting.

---

## 2. Funktionsweise

Foundry bleibt der **Einstiegspunkt des Diensts**. Der Agent läuft als Kubernetes-Workload in einem
dedizierten, isolierten Knotenpool in Ihrem Cluster. Von Foundry installierte Komponenten (eine AKS-Erweiterung)
setzen Agent-Bereitstellungen in Kubernetes-Ressourcen um und leiten Anfragen an sie weiter.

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

Fünf Identitäten halten die Zuständigkeiten getrennt. Wenn Sie wissen, welche welche ist, sparen Sie Stunden bei der
Fehlerbehebung:

| Identität | Zweck |
|---|---|
| **Sie (der Betreiber)** | Erstellt die Hosting-Konfiguration und stellt Agents bereit. Wird vom laufenden Agent nicht verwendet. |
| **Verwaltete Hosting-Identität** | Foundry verwendet sie, um die Foundry-Komponenten in Ihrem Cluster zu installieren und zu verwalten. |
| **Verwaltete Workload-Identität** | Wird von Agent-Workloads verwendet, um auf den Sitzungssnapshot-Speicher zuzugreifen. |
| **AKS-Kubelet-Identität** | Authentifiziert den Knoten beim Abrufen Ihres Agent-Images aus Azure Container Registry. Der Agent-Container ruft sein eigenes Image nicht ab. |
| **Agent-Instanzidentität** | Die Identität des bereitgestellten Agents selbst. Sie benötigt Zugriff auf Ihr **Modell**. |

Agent-Sitzungen werden angehalten und fortgesetzt, indem das Home-Verzeichnis jeder Sitzung in ein
Speicherkonto **archiviert wird, das Ihnen gehört**. Microsoft verwaltet dessen Inhalte, die sich ändern oder gelöscht werden können
ohne Vorankündigung. Betrachten Sie es als Plattformstatus und nicht als Speicherort für Ihre eigenen Daten.

Lesen Sie den vollständigen [Architekturartikel](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
zu Netzwerkflüssen, internem TLS und der Zertifikatsverwaltung.

---

## 3. Prüfen Sie die Einschränkungen, bevor Sie beginnen

Viele Funktionen gehosteter Agents funktionieren bei beiden Hosting-Optionen gleich, aber nicht alle. Planen Sie anhand
dieser Unterschiede ((Stand: Vorschau vom Dezember 2026); prüfen Sie stets erneut den Artikel zur
[Verfügbarkeit der Funktion](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)).

**In der Vorschau nicht unterstützt:**

- **Bereitstellung aus Quellcode.** In Lektion 4 wird `azure.yaml` verwendet `codeConfiguration`. Auf AKS
  müssen Sie stattdessen ein **Containerimage** bereitstellen. Deshalb hat diese Lektion ein eigenes
  [`Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile).
- Direkte Veröffentlichung in Microsoft 365 Copilot und Teams.
- Sitzungs-Rechenbefehle und freigegebene Sitzungsports.
- Azure-Policy-Governance für ausgehenden Datenverkehr, Start-Speicherabbilder und den privaten Skillkatalog.
- Die **Microsoft Copilot-Harness**. ist eine Laufzeitumgebung für Prompt-Agents (siehe
  [Lektion 5](../lesson-5-hosted-agents-production/README.md#2-hosted-agent-prompt-agent-or-copilot-harness)),
  und ist daher hier nicht relevant.

**Verfügbar, mit Abweichungen:**

- Die Anzahl gleichzeitiger Sitzungen hängt von **der Kapazität Ihres Knotenpools**, ab, nicht von einer festen Plattformgrenze.
- Richtlinien für ausgehenden Netzwerkverkehr sind verfügbar, außer für Header, die durch Geheimnisse gespeist werden.
- Terraform funktioniert als **eigenständiges** Terraform, jedoch nicht über `azd`.
- Registrierungen von Drittanbietern (JFrog, Harbor) funktionieren über einen Kubernetes-Anmeldeinformationsanbieter, den Sie
  auf den Knoten installieren.

**Bekanntes Problem:** In Japan West, Poland Central, Switzerland West, UK West und West Central US wird der
Datenverkehr von Foundry zu Ihrem Cluster über das **öffentliche** Netzwerk geleitet, selbst bei einem benutzerdefinierten virtuellen
Netzwerk.

---

## 4. Schritt 1: Überprüfen Sie Ihren Cluster

Ein Cluster, der beinahe richtig konfiguriert ist, scheitert spät und langsam. Die Vorschau erfordert bestimmte Einstellungen. Deshalb
prüfen Sie diese zuerst. Diese Lektion enthält [`aks_preflight.py`](../../../lesson-8-hosted-agents-on-aks/aks_preflight.py), ein kleines Tool, das
die Ausgabe von `az aks show` liest und jede dokumentierte Anforderung als **PASS**, **FAIL**
oder **WARN**.

| Bereich | Anforderung |
|---|---|
| Cluster | AKS **Standard** (nicht Automatic), Kubernetes **1.31 oder höher**, verwaltete Identität (kein Dienstprinzipal) |
| Netzwerk | **Azure CNI Overlay** oder **Azure CNI Pod Subnet**, mit aktivierter **Netzwerkrichtlinie** aktiviert (kubenet und Azure CNI Node Subnet sind nicht geeignet) |
| Identität | **OIDC-Aussteller** und **Workload Identity** aktiviert |
| Agent-Pool | Ein dedizierter **Benutzer-** Pool mit **Azure Linux** mit **`KataVmIsolation`**, mindestens einem Knoten, Knotenimage `AKSAzureLinux-V3katagen2-202608.14.0` oder höher und der Bezeichnung `agents.ai.azure.com/sandbox-node=true` |
| Status | Der Cluster **und** der Agent-Pool melden beide `Succeeded` |
| Region | Der Cluster befindet sich in derselben **Region** wie das Foundry-Konto und im selben Abonnement |

Führen Sie es für Ihren Cluster aus (schreibgeschützt; es ruft lediglich `az aks show`):

```bash
python lesson-8-hosted-agents-on-aks/aks_preflight.py \
  --resource-group <aks-resource-group> --name <aks-name> --foundry-location <region>
```

Oder führen Sie es anhand gespeicherter Ausgabe aus, ganz ohne Azure-Zugriff:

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
nicht gelesen werden kann. So können Sie es in einer Pipeline verwenden. Das Tool gibt niemals Abonnement- oder Ressourcen-IDs aus.

> **Ein erfolgreiches Ergebnis ist notwendig, aber nicht ausreichend.** Das Tool prüft weder Netzwerk- und
> Firewallregeln noch Berechtigungen, Kontingent oder die Aktivierung der Vorschau.

Sie haben keinen kompatiblen Cluster? Das offizielle Beispielrepository
[`Azure-Samples/foundry-hosted-agents-on-your-aks`](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks),
enthält ein `provision_aks` Skript, das einen erstellt (Azure CNI Overlay, OIDC, Workload Identity
und einen Kata-Sandbox-Pool). Führen Sie es zunächst ohne `-Apply` aus, um den Plan zu überprüfen, und führen Sie anschließend
die Vorabprüfung für das Ergebnis aus.

---

## 5. Schritt 2: Netzwerk und Berechtigungen planen

Foundry muss Ihren Cluster erreichen können, und Ihre Agents müssen auf ihre Abhängigkeiten zugreifen können. Gehen Sie die
[Netzwerk- und Firewallregeln](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
**durch,** bevor Sie die Bereitstellung vornehmen. Besonders häufig sind folgende Punkte wichtig:

- **Eingehend.** Foundry greift auf den `foundry-router` Dienst im Cluster zu. Bei privatem
  Netzwerkzugriff erlauben Sie TCP 443 aus dem delegierten Foundry-Subnetz (ein `/27` oder größeres Subnetz
  für `Microsoft.App/environments`) dessen internen Load Balancer. Wenn Ihr Foundry-
  Konto keine private Einspeisung in ein virtuelles Netzwerk verwendet (und in den unten genannten Regionen mit bekanntem Problem),
  verwendet Foundry stattdessen einen **öffentlichen** Load Balancer: Erlauben Sie TCP 443 zu dessen IP-Adresse über das
  `AzureMachineLearning` Diensttag (`AzureCloud` in East US 2 und Sweden Central)und setzen Sie keinen
  Proxy oder keine Web Application Firewall davor, die TLS beendet.
- **Ausgehend.** Erlauben Sie die AKS-Erweiterung, Microsoft Container Registry, Microsoft Entra ID,
  Ihre Registrierung, den Sitzungssnapshot-Speicher, Telemetrie und Ihre Foundry-Endpunkte. Wenden Sie keine
  TLS-Inspektion auf die AKS-Steuerungsebene, Microsoft Container Registry oder die Entra-Anmeldung an.
- **Das Blockieren dieser Endpunkte kann dazu führen, dass die Bereitstellung oder Erweiterungsaktualisierungen mit einer Zeitüberschreitung fehlschlagen**, sodass ein
  hängendes `azd provision` oft auf ein Firewallproblem hindeutet.

---

## 6. Schritt 3: Agent und Manifest lesen

Das Beispiel ist bewusst klein gehalten, damit **das Hosting** das Thema der Lektion ist und nicht der Agent.

**[`agent/main.py`](../../../lesson-8-hosted-agents-on-aks/agent/main.py)** ist ein gewöhnlicher Microsoft Agent Framework-Agent, der über
`ResponsesHostServer`bereitgestellt wird, genau wie in Lektion 4. Die einzige Ergänzung ist ein Tool,
`describe_runtime`das Fakten über den Prozess meldet, der (Hostnamen und Python-Version zurückgibt
und angibt, ob Kubernetes-Dienstvariablen vorhanden sind). Die Anweisungen weisen das Modell an, dies zu melden
nur das, was das Tool zurückgibt, sodass der Agent niemals *behauptet* ohne Belege auf AKS zu laufen.

**[`agent/Dockerfile`](../../../lesson-8-hosted-agents-on-aks/agent/Dockerfile)** erstellt das Image. Ein Image für einen gehosteten Agenten muss
auf Port **8088** lauschen und `/readiness`antworten, wie das in Lektion 4.

**[`azure.yaml`](../../../lesson-8-hosted-agents-on-aks/azure.yaml)** Hier kommt BYO AKS ins Spiel. Drei Aspekte sind wichtig:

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
  Ohne diese Angabe `azd` stellt keine Verbindung her. (Wenn Sie die Foundry-Ressource im
  Azure-Portal erstellen und **Connected AKS cluster**, auswählen, stellt das Portal die Verbindung her und Sie
  entfernen diesen Block.)
- `docker` mit `remoteBuild: true` stellt einen **Container**. Es gibt kein `codeConfiguration`,
  da die Bereitstellung aus Quellcode auf AKS nicht unterstützt wird.
- Die Modellbereitstellung ist `gpt-5.1`der Kursstandard. Das offizielle Microsoft-Beispiel verwendet
  `gpt-oss-120b` und wechselt dafür die Clientbibliotheken; dieses Beispiel verwendet weiterhin dieselbe
  `FoundryChatClient` wie der Rest des Kurses.

> **Hinweis.** Das Foundry-Konto und der AKS-Cluster müssen sich in **derselben Region** und demselben
> Abonnement befinden. Legen Sie `AZURE_LOCATION` auf die Region des Clusters fest.

---

## 7. Schritt 4: Bereitstellen und deployen

Führen Sie diese Befehle aus `lesson-8-hosted-agents-on-aks`. Sie erstellen kostenpflichtige Ressourcen. Ersetzen Sie die
Platzhalter durch Ihre eigenen Werte und **committen Sie sie niemals**; `azd` speichert Umgebungswerte in
einem von Git ignorierten `.azure/` Ordner.

**1. Aktivieren Sie die Vorschau in der Shell, in der `azd provision`:**

```powershell
$env:AZD_ALPHA_ENABLE_AGENTS_BYO_AKS = "true"
```

```bash
export AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true
```

**ausgeführt wird:**

```bash
azd env new <environment-name> --subscription "<subscription-id>" --location "<aks-region>"
azd env set AKS_RESOURCE_ID "<aks-resource-id>"
azd env set AZURE_RESOURCE_GROUP "<foundry-resource-group-name>"
```

**2. Erstellen Sie eine Umgebung und verweisen Sie damit auf Ihren Cluster (3. Stellen Sie Foundry bereit)(Konto, Projekt, Modell und AKS-Verbindung) und deployen Sie dann den Agenten:**

```bash
azd provision
azd deploy
azd ai agent show --output json
```

Fahren Sie fort, wenn das JSON `instance_identity.principal_id`enthält. Das ist die **Agent-Instanz
Identität** aus Schritt 2.

**4. Gewähren Sie dem Agenten Zugriff auf das Modell.** Die Erweiterung weist Ihnen diese Rolle nicht zu. Verwenden Sie
den **Agent-Instanz** Prinzipal, nicht die Hosting- oder Workload-Identität, und legen Sie als Bereich das
Foundry-Konto fest, in dem die Modellbereitstellung gehostet wird:

```bash
az role assignment create \
  --assignee-object-id "<agent-instance-principal-id>" \
  --assignee-principal-type ServicePrincipal \
  --role "Cognitive Services OpenAI User" \
  --scope "<model-hosting-foundry-account-resource-id>"
```

**5. Überprüfen Sie die Bereitschaft und sprechen Sie mit dem Agenten:**

```bash
azd ai agent doctor
azd ai agent invoke --new-session "Remember the test word ORCHID. Reply with a brief acknowledgment."
azd ai agent invoke "What test word did I ask you to remember?"
azd ai agent invoke "Where are you running?"
```

Die zweite Antwort sollte `ORCHID`enthalten, was zeigt, dass die Foundry-Sitzung die
Unterhaltung beibehalten hat. `azd ai agent doctor` testet keine Modellaufrufe, daher ist der Invoke der eigentliche Test.
Die Rollenzuweisungen können einige Minuten brauchen, bis sie übernommen werden. Wenn der erste Aufruf mit einem
Autorisierungsfehler fehlschlägt, warten Sie und versuchen Sie es erneut.

---

## 8. Schritt 5: Überprüfen und betreiben

Verwenden Sie **schreibgeschützte** Befehle, um zu sehen, wie Foundry Ihren Agenten platziert hat. Foundry verwaltet diese
Ressourcen; sehen Sie sie sich also nur an und ändern Sie nichts.

Die drei Kubernetes-Tools (`az aks get-credentials`, `kubelogin` und `kubectl`) müssen alle dieselbe
verwenden **kubeconfig-Datei**. In dieser Lektion wird eine dedizierte Datei verwendet, damit die Befehle Ihre
anderen Clusterkontexte nicht ändern können, und es wird `KUBECONFIG` festgelegt,
damit jedes Tool sie findet. Eine Umgebungsvariable gilt nur für die aktuelle Shell. Führen Sie daher alle diese Befehle in einer Sitzung aus.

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
`foundry-router` Dienst sollte eine Load-Balancer-IP haben (nicht `<pending>`) und sein Pod sollte
sein `Ready`. Der `.azure/` Ordner wird von Git ignoriert, sodass die kubeconfig niemals in einem Commit landet.

Lesen Sie die eigenen Protokolle des Agents über Foundry mithilfe der Sitzungs-ID, die von `invoke`:

```bash
azd ai agent monitor --session-id "<session-id>" --type system --tail 100
azd ai agent monitor --session-id "<session-id>" --type console --tail 100
```

Unter AKS umfasst die Beobachtbarkeit zwei Ebenen. Foundry erfasst **dienstseitige Aufrufspuren** in der mit Ihrem Projekt verbundenen
Application-Insights-Ressource. **Sie** sind für den Zustand von Knoten,
Kubernetes, Netzwerk, Registry und Speicher sowie für alle von Ihnen betriebenen OpenTelemetry-Collector verantwortlich.

**Fehlerbehebung**

| Symptom | Überprüfen |
|---|---|
| `azd provision` oder die Installation der Erweiterung läuft in einen Timeout | Ausgehende Regeln für die AKS-Erweiterung und Microsoft-Container-Registry-Endpunkte |
| `azd provision` schlägt mit einem Berechtigungsfehler fehl | Sie benötigen Owner oder Contributor plus Role Based Access Control Administrator. Andernfalls lassen Sie die Ressourcen von einem Administrator [manuell vorbereiten](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources) |
| Invoke schlägt mit einem Modellautorisierungsfehler fehl | Die Rolle ist dem **Prinzipal der** Agent-Instanz zugewiesen und auf das **Konto, das das Modell hostet,**; beschränkt; warten Sie, bis die Zuweisung übernommen wurde |
| Noch keine `instance_identity.principal_id` vorhanden | Die Bereitstellung ist noch nicht abgeschlossen. Warten Sie und führen Sie dann `azd ai agent show --output json` sowie `azd ai agent doctor` |
| Foundry kann den Cluster nicht erreichen | `foundry-router` verfügt über eine Load-Balancer-IP, die eingehende Regel stimmt mit ihr überein und die Region steht nicht auf der Liste bekannter Probleme |
| Die AKS-Einstellung wird von `azd` | Sie haben `AZD_ALPHA_ENABLE_AGENTS_BYO_AKS=true` in **dieser** Shell gesetzt, und Ihre `microsoft.foundry` Erweiterung unterstützt BYO AKS (in den Hinweisen des offiziellen Beispiels steht, dass das Standardpaket die Vorschaufunktion möglicherweise noch nicht enthält) |
| `kubectl` zeigt den falschen Cluster an oder fordert Sie zur Anmeldung auf | `KUBECONFIG` zeigt auf die Datei der Lektion **in dieser Shell**. Führen Sie `kubectl config current-context`aus und führen Sie dann `kubelogin convert-kubeconfig -l azurecli` erneut aus |

Im offiziellen
[Leitfaden zur Fehlerbehebung](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
finden Sie weiterführende Diagnosen.

Informationen zu Pull-Request-Evaluierungsgates, Smoke-Tests und gestaffelter Promotion von Agentversionen finden Sie unter
[Lektion 13: CI/CD für Agents](../lesson-13-agent-cicd/README.md).

Informationen zu Pull-Request-Evaluierungsgates, Smoke-Tests und gestaffelter Promotion von Agentversionen finden Sie unter
[Lektion 13: CI/CD für Agents](../lesson-13-agent-cicd/README.md).

---

## 9. Bereinigen

AKS-Knoten, Registry, Speicher und Modellbereitstellung verursachen weiterhin Kosten, bis Sie
sie löschen. Wenn Sie fertig sind, befolgen Sie den genehmigten Prozess Ihrer Organisation, zum Beispiel indem Sie die
Ressourcengruppe löschen, in der sich die Foundry-Ressourcen befinden:

```bash
az group delete --name <foundry-resource-group-name> --yes --no-wait
```

Löschen Sie den AKS-Cluster separat, wenn Sie ihn für diese Lektion erstellt haben, und entfernen Sie die lokale
kubeconfig, damit keine Clusteranmeldedaten zurückbleiben. Löschen Sie keine Ressourcen, die Ihnen nicht gehören.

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

Die Tests prüfen alle Vorabprüfungsanforderungen (und dass jede davon fehlschlagen kann)sowohl die Azure-CLI- als auch die
ARM-REST-Eigenschaftsnamen, dass der Bericht niemals Ressourcen-IDs ausgibt, die Manifestinvarianten
(Verbindung zu AKS, Bereitstellung eines Containers, kein `codeConfiguration`)sowie, dass der Agent gestartet wird und antwortet
`/readiness` im selben Prozess. CI führt außerdem `azd ai agent doctor --local-only` für das Manifest aus.

---

## Praktische Übungen

1. **Fehler finden.** Speichern Sie die Ausgabe von `az aks show` für einen Testcluster und führen Sie die Vorabprüfung aus.
   Beheben Sie jede fehlgeschlagene Prüfung oder erklären Sie, warum Sie sie bei einem vorhandenen Cluster nicht ändern können.
2. **Einen Host auswählen.** Entscheiden Sie für (a) eine Hackathon-Demo, (b) eine Bank, deren Richtlinien alle Compute-Ressourcen innerhalb
   des Kubernetes-Clusters ihres eigenen Abonnements erfordern, und (c) ein Team ohne Kubernetes-Kenntnisse zwischen
   von Foundry verwaltetem Hosting und einem eigenen AKS-Cluster und begründen Sie die Entscheidung.
3. **Das Manifest lesen.** Suchen Sie in `azure.yaml`die Zeile, die bestimmt, wo der Agent ausgeführt wird. Was
   geschieht mit demselben `azure.yaml` wenn Sie sie löschen?
4. **Identitäten zuordnen.** Nennen Sie für jeden Schritt ((Image-Pull, Sitzungssnapshot, Modellaufruf, Installation der
   Foundry-Erweiterung)die Identität, die ihn ausführt.
5. **Einen Agenten aus Lektion 4 konvertieren.** Was müssen Sie in `azure.yaml` aus Lektion 4 ändern, um
   dessen Agent auf AKS bereitzustellen, und welche Funktionen aus Lektion 4 würden Sie verlieren?

---

## Ressourcen

- [Gehosteter Agent auf Ihrem eigenen AKS-Cluster (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks)
- [Schnellstart: Gehosteten Agenten auf AKS bereitstellen (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/quickstarts/quickstart-hosted-agent-own-aks)
- [Voraussetzungen und AKS-Anforderungen (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/how-to/hosted-agent-own-aks-prerequisites)
- [Architektur und Ressourcen (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-architecture-resources)
- [Funktionsverfügbarkeit und Einschränkungen (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agent-own-aks-feature-availability)
- [Netzwerk- und Firewallregeln für BYO-AKS konfigurieren (Vorschau)](https://learn.microsoft.com/azure/foundry/agents/how-to/byo-aks-network-and-firewall-rules)
- [Ressourcen für gehostete Agents auf Ihrem AKS-Cluster manuell vorbereiten](https://learn.microsoft.com/azure/foundry/agents/how-to/manually-prepare-hosted-agent-own-aks-resources)
- [Fehlerbehebung bei gehosteten Agents auf Ihrem eigenen AKS-Cluster](https://learn.microsoft.com/azure/foundry/agents/how-to/troubleshoot-hosted-agent-own-aks)
- [Offizielles Beispiel: foundry-hosted-agents-on-your-aks](https://github.com/Azure-Samples/foundry-hosted-agents-on-your-aks)
- [Gehostete Agents im Foundry Agent Service](https://learn.microsoft.com/azure/foundry/agents/concepts/hosted-agents)
- [Dokumentation zu Azure Kubernetes Service](https://learn.microsoft.com/azure/aks/)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Haftungsausschluss**:
Dieses Dokument wurde mit dem KI-Übersetzungsdienst [Co-op Translator](https://github.com/Azure/co-op-translator) übersetzt. Obwohl wir uns um Genauigkeit bemühen, beachten Sie bitte, dass automatisierte Übersetzungen Fehler oder Ungenauigkeiten enthalten können. Das Originaldokument in seiner Ursprungssprache gilt als maßgebliche Quelle. Bei kritischen Informationen wird eine professionelle menschliche Übersetzung empfohlen. Wir übernehmen keine Haftung für Missverständnisse oder Fehlinterpretationen, die aus der Verwendung dieser Übersetzung entstehen.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->