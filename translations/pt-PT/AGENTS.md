# AGENTS.md

Orientações para agentes de codificação de IA (e colaboradores humanos) que trabalham neste repositório. Se és um
agente automatizado a fazer alterações aqui, lê este ficheiro primeiro e segue-o.

## What this repository is

**Building AI Agents from Zero to Production** é um curso de aprendizagem da Microsoft. Ensina os programadores
a conceber, desenvolver, avaliar, implantar e operar agentes de IA na **Microsoft Foundry** usando o
**Microsoft Agent Framework (MAF)**. O conteúdo está organizado como uma sequência de lições, cada uma com um
`README.md` e exemplos Python executáveis.

```
lesson-1-agent-design/            Use case + how to design effective agents
lesson-2-agent-development/       Build specialised agents with MAF (multiple runnable samples)
lesson-3-agent-evals/             Evaluations and observability
lesson-4-agentdeployment/         Deploy a hosted agent + OpenAI ChatKit front end
lesson-5-hosted-agents-production/ Hosted Agents vs Capability Hosts, BYO storage, governance
lesson-6-toolbox/                 Microsoft Toolbox: define + govern tools centrally
lesson-7-multi-agent-a2a/         Multi-agent orchestration over the A2A protocol
lesson-8-hosted-agents-on-aks/    Hosted agents on your own AKS cluster (preview) + AKS preflight check
lesson-9-agent-optimizer/         Improve an agent with the Agent Optimizer (preview)
lesson-10-routines/               Run agents on a schedule or an event with routines (preview)
lesson-11-voice-agents/           Voice agents: a managed voice agent and a no-microphone client
lesson-12-production-monitoring/  Tracing, KQL and continuous evaluation in production
lesson-13-agent-cicd/             Evaluation and smoke-test gates for agents in GitHub Actions
lesson-14-memory-and-skills/      Long-term memory and reusable skills (preview)
```

Root docs: `README.md` (start here), `MIGRATION-GUIDE.md` (SDK migration detail), `CHANGELOG.md`.

## Golden rules

1. **Nunca faça commit de segredos.** Apenas `*.env.example` ficheiros são controlados pelo Git; os ficheiros reais `.env` são
   ignorados pelo Git. Não codifique pontos de acesso, chaves, tokens ou cadeias de ligação em exemplos ou documentação.
2. **Não altere `translations/` nem `translated_images/`.** São gerados automaticamente por uma
   Não os edite manualmente; faça alterações à origem nos ficheiros de lição de nível superior
   apenas.
3. **Não utilize modelos descontinuados.** Utilize **`gpt-5.1`** para chat/avaliação e **`gpt-5-codex`** para programação.
   Não **introduza** modelos `gpt-4o`, `gpt-4.1`, nem qualquer modelo descontinuado, e não utilize *GitHub Models*
   (descontinuado em 30 de julho de 2026) — todos os modelos são disponibilizados através do Microsoft Foundry. Os modelos são descontinuados de acordo com o
   [calendário publicado do Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   à data de 10 de dezembro de 2026, `gpt-5-codex` será descontinuado em 17 de março de 2027 e `gpt-5.1` em 13 de julho de 2027. A execução semanal
   `check_model_lifecycle.py` emite um aviso 180 dias antes e falha 60 dias antes. Nesse caso, implemente a
   substituição, altere as predefinições, `.env.example` os ficheiros `azure.yaml` e a documentação em conjunto, e repita as
   verificações em execução das lições antes de integrar as alterações.
4. **Utilize a interface atual do SDK.** Os exemplos destinam-se aos pacotes de componentes do Agent Framework fixados em `requirements.txt`
   com `FoundryChatClient` e a **Responses API**. Não reintroduza os padrões
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` anteriores.
5. **Mantenha a terminologia atualizada**: *Microsoft Foundry* (e não «Azure AI Foundry»), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agente alojado no seu próprio cluster AKS (BYO AKS, versão preliminar)*.

## Setup

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # os exemplos autenticam-se com a sua identidade de desenvolvedor
cp .env.example .env         # depois preencha o endpoint e o modelo do seu projeto Foundry
```

Requirements: **Python 3.12+**, the **Azure CLI**, and access to a **Microsoft Foundry** project
with a deployed GPT-5-series model. Each lesson README lists its own prerequisites and the env vars
it needs (see the lesson-level `.env.example` where present).

## Running samples

Most lesson-2 samples launch a local **DevUI** on a dedicated port (for example 8090–8096); the A2A
server in lesson 7 listens on port 9000. Check each sample's docstring/README for the exact command
and port. Because samples call live Foundry endpoints, they need a valid `.env` and `az login`.

## Validating changes

Utilize os [comandos de validação no README](./README.md#validate-the-samples).
Execute cada conjunto de testes de contrato Python no ambiente próprio do respetivo `requirements.txt`.

- **Verificação estática (tem de passar antes da consolidação):** compilar em bytecode todos os exemplos.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  No Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Ligações Markdown:** A CI verifica todo o Markdown de origem com o lychee. Verifique offline as âncoras locais
  e as ligações públicas com `.github/lychee.toml`.
- **Testes de contrato offline:** `tests/test_repository_contracts.py` falha a compilação quando um azd
  `azure.yaml` aponta para um projeto, ponto de entrada ou Dockerfile inexistente, lê uma variável que nenhum README ou
  `.env.example` documenta, ou quando falta uma suite de testes na matriz da CI. Também procura nos ficheiros de origem
  modelos descontinuados, clientes antigos, pontos finais do GitHub Models e identificadores ou segredos ativos. As respetivas
  mensagens indicam o ficheiro e a regra, nunca o valor correspondente.
- **Definições azd e comandos documentados:** o `manifests` trabalho da CI instala as extensões azd listadas
  em `.github/azd-extensions.txt`, executa `azd ai agent doctor --local-only` em cada `azure.yaml` que
  encontra e executa `python .github/scripts/check_azd_docs.py`, que verifica exemplos Markdown e
  GitHub Actions `run:` bloqueia a execução de `azd` comandos, subcomandos e opções em falta na
  CLI. Os pedidos de integração usam as versões fixadas de azd e das
  extensões; a execução semanal também usa a versão mais recente (`azd ext install
  microsoft.foundry`), para que uma alteração a montante seja detetada antes de chegar aos formandos. Coloque
  `docs-check: skip` na linha anterior a um bloco de código para excluir um exemplo intencional de um comando descontinuado.
  Localmente, instale as mesmas extensões e execute o script a partir da raiz do repositório.
- **Ciclo de vida dos modelos:** na execução semanal e nas execuções manuais (não nos pedidos de integração, porque lê o
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` e encontra todos os nomes de modelos utilizados nos
  ficheiros de origem e compara-os com o calendário de descontinuação do Learn. Emite um aviso 180 dias antes da descontinuação e falha
  60 dias antes, ou assim que um modelo é descontinuado. Os modelos proibidos pelo curso são ignorados.
- **Teste de fumo:** `.github/workflows/smoke-test-hosted-agent.yml` pode invocar uma implementação existente alojada,
  um pedido predefinido ou uma implementação gerida do harness (`workflow_dispatch` em `main`, OIDC).
  As verificações de PR não requerem credenciais nem implementações do Azure. A lição sobre alojamento no AKS
  (Lição 8) é abrangida apenas offline: testes unitários e `azd ai agent doctor --local-only`.

A CI deteta automaticamente `.py` ficheiros e `azure.yaml` definições, pelo que os novos exemplos são abrangidos sem editar
o fluxo de trabalho. Uma nova suite de testes (uma `tests/` pasta junto de um `requirements.txt`) precisa de uma entrada na
`python-samples` matriz; o teste do contrato falha até ser adicionada. Não submeta código que falhe
`py_compile`.

## Commit conventions

- Write focused commits with clear, imperative messages.
- Include the co-author trailer on agent-assisted commits:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Do not commit generated caches, virtual environments, or `.env` files (all git-ignored).

## Where to make specific changes

| Alteração | Localização |
|--------|----------|
| Narrativa do curso / texto da aula | `lesson-*/README.md` (apenas no código-fonte — nunca `translations/`) |
| Código executável | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependências | `requirements.txt` ficheiros (manter as versões fixas). O Dependabot abre atualizações semanais agrupadas; integre-as apenas quando o fluxo de trabalho de validação do curso for aprovado |
| Documentação das variáveis de ambiente | `.env.example`, ao nível da lição `.env.example` |
| CI / barreira estática | `.github/workflows/` |
| Competências do curso para assistentes de IA | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido utilizando o serviço de tradução automática [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, esteja ciente de que traduções automáticas podem conter erros ou imprecisões. O documento original na sua língua nativa deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas resultantes da utilização desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->