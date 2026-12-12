# AGENTS.md

Orientações para agentes de codificação de IA (e colaboradores humanos) que trabalham neste repositório. Se você é um
agente automatizado fazendo alterações aqui, leia este arquivo primeiro e siga-o.

## O que é este repositório

**Building AI Agents from Zero to Production** é um curso de aprendizado da Microsoft. Ele ensina desenvolvedores
a projetar, construir, avaliar, implantar e operar agentes de IA no **Microsoft Foundry** usando o
**Microsoft Agent Framework (MAF)**. O conteúdo está organizado como uma sequência de lições, cada uma com um
`README.md` e exemplos executáveis em Python.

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

Documentação principal: `README.md` (comece aqui), `MIGRATION-GUIDE.md` (detalhes da migração do SDK), `CHANGELOG.md`.

## Regras de ouro

1. **Nunca faça commit de segredos.** Somente `*.env.example` arquivos são rastreados; os arquivos reais `.env` são
   ignorados pelo Git. Não codifique endpoints, chaves, tokens ou strings de conexão diretamente em exemplos ou documentação.
2. **Não mexa em `translations/` ou `translated_images/`.** Eles são gerados automaticamente por uma
   Action do GitHub de tradução. Nunca os edite manualmente; faça alterações na origem apenas nos arquivos da lição de nível superior
   .
3. **Sem modelos obsoletos.** Use **`gpt-5.1`** para chat/avaliação e **`gpt-5-codex`** para programação.
   Não **faça** a introdução de `gpt-4o`, `gpt-4.1`, nem qualquer modelo descontinuado, e não use *GitHub Models*
   (descontinuado em 30 de julho de 2026) — todos os modelos são disponibilizados por meio do Microsoft Foundry. Os modelos são descontinuados conforme
   [o cronograma publicado do Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule):
   em 10 de dezembro de 2026, `gpt-5-codex` será descontinuado em 17 de março de 2027 e `gpt-5.1` em 13 de julho de 2027. A execução semanal
   `check_model_lifecycle.py` avisa com 180 dias de antecedência e falha com 60 dias de antecedência. Quando isso acontecer, implante a
   substituição, altere os valores padrão, `.env.example` arquivos, `azure.yaml` e a documentação em conjunto, e repita as
   verificações ao vivo das lições antes de integrar.
4. **Use a superfície atual do SDK.** Os exemplos têm como alvo os pacotes de componentes do Agent Framework fixados em `requirements.txt`
   com `FoundryChatClient` e a **Responses API**. Não reintroduza os padrões
   `AzureAIClient` / `AzureAIAgentClient` / `AzureOpenAIChatClient` antigos.
5. **Mantenha a terminologia atualizada**: *Microsoft Foundry* (não “Azure AI Foundry”), *Microsoft Agent
   Framework*, *Hosted Agents*, *Capability Hosts*, *Microsoft Toolbox*, *MCP / Hosted MCP*, *A2A*,
   *agente hospedado no seu próprio cluster AKS (BYO AKS, versão prévia)*.

## Configuração

```bash
python -m venv .venv
# Windows:  .venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

az login                     # os exemplos se autenticam com sua identidade de desenvolvedor
cp .env.example .env         # então preencha o endpoint do seu projeto Foundry + modelo
```

Requisitos: **Python 3.12+**, o **Azure CLI**, e acesso a um projeto **Microsoft Foundry**
com um modelo da série GPT-5 implantado. Cada README da lição lista seus próprios pré-requisitos e as variáveis de ambiente
que precisa (veja o `.env.example` no nível da lição quando presente).

## Executando exemplos

A maioria dos exemplos da lição 2 inicia uma **DevUI** local em uma porta dedicada (por exemplo 8090–8096); o servidor A2A
na lição 7 escuta na porta 9000. Verifique o docstring/README de cada exemplo para o comando exato
e a porta. Como os exemplos chamam endpoints do Foundry ao vivo, eles precisam de um `.env` válido e `az login`.

## Validando alterações

Use os [comandos de validação no README](./README.md#validate-the-samples).
Execute cada suíte de testes de contrato do Python no ambiente próprio de cada `requirements.txt`.

- **Verificação estática (deve passar antes do commit):** compila em bytecode todas as amostras.
  ```bash
  python -m py_compile $(git ls-files '*.py')
  ```
  No Windows PowerShell:
  ```powershell
  git ls-files '*.py' | ForEach-Object { python -m py_compile $_ }
  ```
- **Links do Markdown:** A CI verifica todo o Markdown de origem usando lychee. Verifica âncoras locais offline
  e links públicos com `.github/lychee.toml`.
- **Testes de contrato offline:** `tests/test_repository_contracts.py` faz a compilação falhar quando um azd
  `azure.yaml` aponta para um projeto, ponto de entrada ou Dockerfile inexistente, lê uma variável que nenhum README ou
  `.env.example` documentação documenta, ou quando uma suíte de testes está ausente da matriz de CI. Também verifica os arquivos de origem em busca de
  modelos descontinuados, clientes legados, endpoints do GitHub Models e identificadores ou segredos ativos. Suas
  mensagens informam o arquivo e a regra, nunca o valor encontrado.
- **Definições do azd e comandos documentados:** o `manifests` job de CI instala as extensões do azd listadas
  em `.github/azd-extensions.txt`, executa `azd ai agent doctor --local-only` em cada `azure.yaml` que
  encontra e executa `python .github/scripts/check_azd_docs.py`, que verifica exemplos de Markdown e blocos do
  GitHub Actions `run:` em busca de `azd` comandos, subcomandos e sinalizadores ausentes da
  CLI. Pull requests usam as versões fixadas do azd e das
  extensões; a execução semanal também usa a versão mais recente (`azd ext install
  microsoft.foundry`), para que uma mudança upstream apareça ali antes de chegar aos alunos. Coloque
  `docs-check: skip` na linha anterior a um bloco de código para isentar um exemplo deliberado de um comando descontinuado.
  Localmente, instale as mesmas extensões e execute o script a partir da raiz do repositório.
- **Ciclo de vida dos modelos:** na execução semanal e nas execuções manuais (não em pull requests, pois lê o
  Microsoft Learn), `python .github/scripts/check_model_lifecycle.py` encontra todos os nomes de modelos usados nos arquivos de origem e os compara com o cronograma de descontinuação do Learn. Ele emite um aviso 180 dias antes da descontinuação e falha
  60 dias antes ou assim que um modelo é descontinuado. Os modelos proibidos pelo curso são ignorados.
  Modelos proibidos pelo curso são ignorados.
- **Teste de fumaça:** `.github/workflows/smoke-test-hosted-agent.yml` pode invocar um existente hospedado,
  prompt padrão ou implantação gerenciada do harness (`workflow_dispatch` em `main`, OIDC).
  As verificações de PR não exigem credenciais nem implantações do Azure. A aula sobre hospedagem no AKS
  (Aula 8) é coberta apenas offline: testes unitários e `azd ai agent doctor --local-only`.

O CI descobre automaticamente `.py` arquivos e `azure.yaml` definições, então novos exemplos são cobertos sem editar
o workflow. Um novo conjunto de testes (uma `tests/` pasta ao lado de um `requirements.txt`) precisa de uma entrada na
`python-samples` matriz; o teste de contrato falha até que ela seja adicionada. Não faça commit de código que falha
`py_compile`.

## Convenções de commit

- Escreva commits focados com mensagens claras e no imperativo.
- Inclua o trailer de co-autor em commits assistidos por agente:
  ```
  Co-authored-by: Copilot App <223556219+Copilot@users.noreply.github.com>
  ```
- Não comite caches gerados, ambientes virtuais ou arquivos `.env` (todos git-ignored).

## Onde fazer alterações específicas

| Alteração | Localização |
|--------|----------|
| Narrativa do curso / texto da lição | `lesson-*/README.md` (apenas código-fonte — nunca `translations/`) |
| Código executável | `lesson-*/**.py`, `setup_vector_store.py` |
| Dependências | `requirements.txt` arquivos (mantenha as versões fixadas). O Dependabot abre atualizações semanais agrupadas; mescle-as somente quando o fluxo de validação do curso passar |
| Documentação de variáveis de ambiente | `.env.example`, no nível da lição `.env.example` |
| CI / gate estático | `.github/workflows/` |
| Habilidades do curso para assistentes de IA | `.github/skills/` |

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->