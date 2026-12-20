# Criando agentes de IA do zero à produção

![Criando agentes de IA do zero à produção](../../translated_images/pt-BR/repo-thumbnail.083b24afed61b6dd.webp)

### 🌐 Suporte a vários idiomas

#### Traduções mantidas com o [Co-op Translator](https://github.com/Azure/co-op-translator)

<!-- CO-OP TRANSLATOR LANGUAGES TABLE START -->
[Árabe](../ar/README.md) | [Bengali](../bn/README.md) | [Búlgaro](../bg/README.md) | [Birmanês (Mianmar)](../my/README.md) | [Chinês (Simplificado)](../zh-CN/README.md) | [Chinês (Tradicional, Hong Kong)](../zh-HK/README.md) | [Chinês (Tradicional, Macau)](../zh-MO/README.md) | [Chinês (Tradicional, Taiwan)](../zh-TW/README.md) | [Croata](../hr/README.md) | [Tcheco](../cs/README.md) | [Dinamarquês](../da/README.md) | [Holandês](../nl/README.md) | [Estoniano](../et/README.md) | [Finlandês](../fi/README.md) | [Francês](../fr/README.md) | [Alemão](../de/README.md) | [Grego](../el/README.md) | [Hebraico](../he/README.md) | [Hindi](../hi/README.md) | [Húngaro](../hu/README.md) | [Indonésio](../id/README.md) | [Italiano](../it/README.md) | [Japonês](../ja/README.md) | [Canarês](../kn/README.md) | [Khmer](../km/README.md) | [Coreano](../ko/README.md) | [Lituano](../lt/README.md) | [Malaio](../ms/README.md) | [Malaiala](../ml/README.md) | [Marata](../mr/README.md) | [Nepalês](../ne/README.md) | [Pidgin nigeriano](../pcm/README.md) | [Norueguês](../no/README.md) | [Persa (Farsi)](../fa/README.md) | [Polonês](../pl/README.md) | [Português (Brasil)](./README.md) | [Português (Portugal)](../pt-PT/README.md) | [Punjabi (Gurmukhi)](../pa/README.md) | [Romeno](../ro/README.md) | [Russo](../ru/README.md) | [Sérvio (Cirílico)](../sr/README.md) | [Eslovaco](../sk/README.md) | [Esloveno](../sl/README.md) | [Espanhol](../es/README.md) | [Suaíli](../sw/README.md) | [Sueco](../sv/README.md) | [Tagalo (Filipino)](../tl/README.md) | [Tâmil](../ta/README.md) | [Telugu](../te/README.md) | [Tailandês](../th/README.md) | [Turco](../tr/README.md) | [Ucraniano](../uk/README.md) | [Urdu](../ur/README.md) | [Vietnamita](../vi/README.md)

> **Prefere clonar localmente?**
>
> Este repositório inclui traduções para mais de 50 idiomas, o que aumenta significativamente o tamanho do download. Para clonar sem as traduções, use o sparse checkout:
>
> **Bash / macOS / Linux:**
> ```bash
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone '/*' '!translations' '!translated_images'
> ```
>
> **CMD (Windows):**
> ```cmd
> git clone --filter=blob:none --sparse https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production.git
> cd Building-AI-Agents-From-Zero-To-Production
> git sparse-checkout set --no-cone "/*" "!translations" "!translated_images"
> ```
>
> Isso fornece tudo o que você precisa para concluir o curso com um download muito mais rápido.
<!-- CO-OP TRANSLATOR LANGUAGES TABLE END -->

## Um curso que ensina os fundamentos do ciclo de vida de desenvolvimento de agentes de IA

[![Licença do GitHub](https://img.shields.io/github/license/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](./LICENSE)
[![Contribuidores do GitHub](https://img.shields.io/github/contributors/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/graphs/contributors/?WT.mc_id=academic-105485-koreyst)
[![Problemas do GitHub](https://img.shields.io/github/issues/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/issues/?WT.mc_id=academic-105485-koreyst)
[![Pull requests do GitHub](https://img.shields.io/github/issues-pr/microsoft/Building-AI-Agents-From-Zero-To-Production.svg)](https://GitHub.com/microsoft/Building-AI-Agents-From-Zero-To-Production/pulls/?WT.mc_id=academic-105485-koreyst)
[![Contribuições são bem-vindas](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=flat-square)](http://makeapullrequest.com?WT.mc_id=academic-105485-koreyst)

[Discord do Microsoft Foundry](https://discord.gg/Kuaw3ktsu6)

## 🌱 Primeiros passos

Este curso contém lições sobre os fundamentos da criação e implantação de agentes de IA.

Cada lição se baseia na anterior, por isso recomendamos começar do início e avançar até o final.

Se quiser explorar mais tópicos sobre agentes de IA, confira o [Curso de agentes de IA para iniciantes](https://aka.ms/ai-agents-beginners).

### Conheça outros alunos e tire suas dúvidas

Se você tiver alguma dificuldade ou dúvida sobre como criar agentes de IA, participe do nosso canal dedicado no Discord, no [Discord do Microsoft Foundry](https://discord.gg/Kuaw3ktsu6).

### O que você precisa

As lições 1 e 5 se concentram em decisões de design e produção. As outras lições incluem exemplos executáveis. Você pode [fazer um fork deste repositório](https://github.com/microsoft/Building-AI-Agents-From-Zero-To-Production/fork) para criar sua própria cópia.

Atualmente, este curso usa:

- [Microsoft Agent Framework (MAF)](https://learn.microsoft.com/agent-framework/overview/)
- [Microsoft Foundry](https://azure.microsoft.com/en-us/products/ai-foundry) — um projeto com um **da série GPT-5** modelo implantado (por exemplo `gpt-5.1`). **Não** use os modelos GPT-4o descontinuados / ou GPT-4.1.
- [CLI do Azure](https://learn.microsoft.com/cli/azure/authenticate-azure-cli?view=azure-cli-latest) — entre com `az login` antes de executar qualquer exemplo
- **Python 3.12 ou posterior**

Verifique se você tem acesso a esses serviços antes de começar.

**Ciclo de vida dos modelos:** Os modelos do Foundry são descontinuados conforme um cronograma publicado. Em 10 de dezembro de 2026, o Microsoft Learn informa que `gpt-5-codex` (o modelo do agente de codificação) será descontinuado em **17 de março de 2027** e `gpt-5.1` em **13 de julho de 2027**; os modelos GPT-5 e GPT-6 mais recentes estão disponíveis de forma geral. A maioria dos exemplos de agentes de texto lê o nome da implantação de uma variável de ambiente, como `FOUNDRY_MODEL`, `FOUNDRY_CODING_MODEL` ou `MODEL_DEPLOYMENT`; alguns exigem essa variável, enquanto outros fornecem um valor padrão. Para migrar para um modelo mais recente, implante-o e altere a variável do exemplo ou a configuração salva do agente. Alguns manifestos definem um modelo diretamente, incluindo o da Lição 8, `azure.yaml`. Consulte o [cronograma de descontinuação de modelos](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule) antes de começar. Uma verificação semanal de CI avisa quando um modelo mencionado neste curso está próximo da descontinuação.

### Desenvolva em um contêiner

A [configuração do devcontainer](../../.devcontainer/devcontainer.json) usa a imagem pública
`mcr.microsoft.com/devcontainers/python:3-3.12-bookworm` e fornece Python 3.12,
Node.js 22, Azure CLI, Azure Developer CLI (`azd`), Docker CLI e extensões de Python e Bicep
para o VS Code. Também funciona no GitHub Codespaces. O prefixo `3-` fixa a versão principal da
imagem; `3.12` fixa o Python na versão usada pela CI do curso.
A configuração do contêiner não exige registro privado nem entrar no Azure.

1. Para desenvolvimento local, instale o Docker Desktop (ou outro ambiente de execução compatível com Docker) e a extensão do VS Code **Dev Containers** , depois inicie o Docker.
2. Abra este repositório no VS Code e execute **Dev Containers: Reopen in Container** na Paleta de Comandos, ou crie um Codespace para o repositório.
3. Aguarde a instalação dos requisitos de Python da raiz em `/home/vscode/.venvs/course`, selecionado automaticamente para Python e novos terminais. Não ative um ambiente virtual criado no sistema operacional do host.
4. Crie um arquivo `.env` na raiz a partir de [`.env.example`](../../.env.example), preservando os valores existentes, e preencha as configurações do projeto do Microsoft Foundry e do modelo.
5. No terminal do contêiner, entre com `az login --use-device-code`. Para as lições de implantação, execute também `azd auth login --use-device-code`.

Siga as instruções da lição para executar os exemplos. As portas do DevUI **8090-8096**, e do
servidor A2A **9000**, e as portas do ChatKit **3000** e **8001** são encaminhadas automaticamente.
Nenhum agente é iniciado e nenhum recurso do Azure é provisionado durante a configuração do contêiner.

A Lição 4 tem dependências adicionais de back-end, agente hospedado e front-end. Siga as
[instruções de configuração](./lesson-4-agentdeployment/README.md), usando ambientes
virtuais separados para os componentes Python, para que cada um use seus próprios requisitos.
Instale os pacotes do front-end com `npm ci`
no diretório do front-end.

O Python 3.12 do contêiner de desenvolvimento pode executar os exemplos do curso e o ChatKit. Para o
próprio ambiente de execução hospedado, use o Dockerfile com Python 3.13 ou o `azd` código-fonte de implantação
da lição; ambos selecionam o ambiente de execução independentemente do contêiner de desenvolvimento.

Ao usar o GitHub Codespaces no navegador, inicie o front-end nesse diretório
com o nome do host encaminhado explicitamente permitido, executando
`__VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS="${CODESPACE_NAME}-3000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}" npm run dev`.

O contêiner pode acessar o daemon do Docker do host para compilar imagens da Lição 4. Abra apenas
repositórios confiáveis nele, pois o acesso ao Docker concede controle sobre o daemon do host.
As credenciais do Azure não são montadas a partir do host; entre novamente no contêiner
após recompilá-lo. Arquivos existentes `.env` nunca são sobrescritos pela configuração do contêiner.

> **💰 Custos e limpeza.** As lições práticas criam recursos reais do Azure — um projeto do Microsoft Foundry,
> uma implantação de modelo, um armazenamento vetorial e, (nas lições 4 a 6,) agentes hospedados e caixas de ferramentas.
> Eles podem gerar custos enquanto existirem. Ao terminar uma lição — ou o curso — exclua os
> recursos de que não precisa mais. A maneira mais simples é colocar tudo em um grupo de recursos
> dedicado e excluir o grupo inteiro quando terminar:
>
> ```bash
> az group delete --name <your-resource-group> --yes --no-wait
> ```
>
> Você também pode excluir agentes, armazenamentos vetoriais e caixas de ferramentas individualmente no portal do Foundry.

> **Observação sobre os modelos.** Este curso disponibiliza todos os modelos por meio do **Microsoft Foundry**. Ele **não**
> usa o *GitHub Models*, que foi descontinuado em **30 de julho de 2026** — o Microsoft Foundry é o
> caminho oficial de migração. Se você tiver código antigo que chama o GitHub Models, direcione-o para uma implantação de
> modelo do Foundry.

Comece por [Escolher um tipo de agente](./lesson-1-agent-design/README.md#choosing-an-agent-type)
para comparar agentes de prompt e agentes hospedados do Foundry, o harness do Microsoft Copilot **(em versão prévia)** no
Foundry e os agentes do Microsoft 365 Copilot. O curso mantém a lógica do Developer Onboarding Agent
no seu código, enquanto o Foundry gerencia a hospedagem em produção.

Para ver a diferença no código, execute o [laboratório de agente de prompt salvo e harness gerenciado](./lesson-2-agent-development/saved-agents/README.md). O agente de prompt padrão retorna uma lista de verificação de integração. O exemplo com harness salva essa lista em um espaço de trabalho de conversa e a recupera na próxima interação. Use [a Lição 4](./lesson-4-agentdeployment/README.md) quando precisar que o Foundry execute seu próprio processo Python. Consulte a [tabela de disponibilidade do Foundry](https://learn.microsoft.com/azure/foundry/agents/concepts/limits-quotas-regions) antes de escolher um modelo, uma ferramenta ou um ambiente de execução em versão prévia.

## 🗃️ Lições

| **Lição**         | **Descrição**                                                                                  |
|--------------------|--------------------------------------------------------------------------------------------------|
| [Design de agentes](./lesson-1-agent-design/README.md)       | Uma introdução ao nosso caso de uso do agente "Integração de desenvolvedores" e a como criar agentes eficazes  |
| [Desenvolvimento de agentes](./lesson-2-agent-development/README.md)  | Usando o Microsoft Agent Framework (MAF), crie um conjunto de agentes especializados para ajudar novos desenvolvedores durante a integração.       |
| [Avaliações de agentes](./lesson-3-agent-evals/README.md)  | Usando o Microsoft Foundry, descubra o desempenho dos nossos agentes de IA e como melhorá-lo. |
| [Implantação de agentes](./lesson-4-agentdeployment/README.md)   | Usando agentes hospedados do Microsoft Foundry e o OpenAI ChatKit, veja como implantar um agente de IA em produção.       |
| [Agentes hospedados em produção](./lesson-5-hosted-agents-production/README.md)   | Leve um agente hospedado à produção empresarial: agentes hospedados versus hosts de recursos, armazenamento próprio, memória e governança.       |
| [Microsoft Toolbox](./lesson-6-toolbox/README.md)   | Defina ferramentas uma vez e gerencie-as centralmente: crie uma caixa de ferramentas, use-a em um agente por meio de um único endpoint MCP e versione as ferramentas com segurança.       |
| [Multiagente e A2A](./lesson-7-multi-agent-a2a/README.md)   | Combine agentes como serviços em rede: exponha um agente pelo protocolo aberto Agent-to-Agent (A2A) e use um agente remoto como par.       |
| [Agentes hospedados no seu próprio AKS (Prévia)](./lesson-8-hosted-agents-on-aks/README.md)   | Execute um agente hospedado em um cluster Kubernetes que você opera: use seu próprio AKS, o modelo operacional compartilhado, uma verificação prévia do cluster e um passo a passo da implantação.       |
| [Otimizador de agentes (Prévia)](./lesson-9-agent-optimizer/README.md)   | Aprimore um agente com um ciclo orientado por avaliações: avalie uma linha de base, deixe o Agent Optimizer propor candidatos e, em seguida, revise e aplique o vencedor.       |
| [Rotinas (Prévia)](./lesson-10-routines/README.md)   | Execute um agente em um horário programado ou em resposta a um evento, consulte o histórico de execuções e exclua rotinas para que elas parem de consumir tokens.       |
| [Agentes de voz](./lesson-11-voice-agents/README.md)   | Dê voz a um agente: crie um agente de voz gerenciado, converse com ele em Python sem microfone e aborde o fluxo de eventos, a latência e a segurança.       |
| [Monitoramento de produção](./lesson-12-production-monitoring/README.md)   | Opere um agente após o lançamento: envie rastreamentos para o Application Insights, consulte-os com KQL e avalie o tráfego em tempo real com avaliação contínua (prévia).       |
| [CI/CD para agentes](./lesson-13-agent-cicd/README.md)   | Evite regressões nos agentes: execute avaliações e testes de fumaça no GitHub Actions e promova uma versão testada para produção.       |
| [Memória e habilidades (Prévia)](./lesson-14-memory-and-skills/README.md)   | Dê a um agente memória de longo prazo entre conversas e empacote habilidades reutilizáveis e versionadas para anexar aos agentes.       |


## Validar os exemplos

O [fluxo de trabalho de validação do curso](../../.github/workflows/smoke-test-hosted-agent.yml) é executado em solicitações de pull, envios para `main`e semanalmente. A execução semanal detecta alterações fora deste repositório, incluindo dependências, novas versões do azd ou das extensões do Foundry e mudanças na documentação. Esses trabalhos precisam de acesso à rede para instalar pacotes, mas **não precisam de uma conta do Azure, implantação de modelo, PAT nem `.env`**.

| Verificação | Reproduzir localmente |
| --- | --- |
| Comportamento dos exemplos em Python e compatibilidade do SDK | Use um **ambiente virtual separado** na raiz do repositório (Python 3.12), `lesson-4-agentdeployment/hosted-agent` (3.13, de acordo com o runtime)e `lesson-4-agentdeployment/chatkit-server` (3.12). Em cada um, execute `python -m pip install -r requirements.txt`, `python -m pip check`e, em seguida, `python -m unittest discover -v -s tests`. |
| Contêiner de desenvolvimento | O CI cria toda a `.devcontainer` configuração, incluindo seus recursos e `postCreateCommand`, e depois executa `python -m pip check` e o conjunto de testes da raiz como `vscode` no ambiente virtual do curso. Para reproduzir, recrie o contêiner de desenvolvimento no VS Code ou no Codespaces e execute essas verificações no terminal dele. Os testes de contrato do repositório também exigem que a versão do Python corresponda à matriz de CI do curso. |
| Contratos do repositório | Parte do conjunto de testes da raiz (`tests/test_repository_contracts.py`). Ele falha quando uma definição do azd aponta para um ponto de entrada, Dockerfile ou pasta de projeto inexistente, lê uma variável não documentada ou tem um conjunto de testes que o CI não executa. Também verifica os fontes em busca de modelos descontinuados, clientes legados e identificadores ou segredos ativos. |
| Frontend do ChatKit | Em `lesson-4-agentdeployment/chatkit-server/frontend`, execute `npm ci` e `npm run build` com Node.js 22. |
| Empacotamento da implantação | O CI compila o Bicep opcional do registro, cria as imagens Docker do agente hospedado da Lição 4 e do agente AKS da Lição 8 usando os requisitos fixados e verifica `/readiness` em cada um. Ele executa `azd ai agent doctor --local-only` com um endpoint de teste não roteável em cada `azure.yaml` no curso (hospedado, harness gerenciado e [hospedado no AKS](./lesson-8-hosted-agents-on-aks/README.md) atualmente). As solicitações de pull usam versões fixadas do azd e das extensões (`.github/azd-extensions.txt`); a execução semanal também instala as versões mais recentes com `azd ext install microsoft.foundry`. Nenhum agente é implantado. |
| Sintaxe do fluxo de trabalho | O CI executa o actionlint no fluxo de trabalho do curso e nos modelos de implantação e avaliação da Lição 13. Localmente, execute `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/*.yml lesson-13-agent-cicd/workflows/*.yml`. |
| Comandos do azd documentados | `python .github/scripts/check_azd_docs.py` verifica exemplos Markdown e blocos do GitHub Actions `run:` , falhando quando um `azd` comando, subcomando ou sinalizador não existe na CLI instalada. Execute-o depois de instalar as extensões listadas em `.github/azd-extensions.txt`; não é necessário entrar. |
| Ciclo de vida do modelo | Na execução semanal, `python .github/scripts/check_model_lifecycle.py` compara cada modelo mencionado pelos fontes com [o cronograma de descontinuação do Learn](https://learn.microsoft.com/azure/foundry/openai/concepts/model-retirement-schedule). Ele avisa 180 dias antes da descontinuação e falha 60 dias antes. |
| Documentação e sintaxe | O CI compila os arquivos Python monitorados e verifica caminhos locais, âncoras e links públicos no Markdown de origem. As traduções geradas não são editadas. |

**O que exige o Azure:** as verificações locais não podem confirmar se um modelo está disponível na sua região, se uma identidade pode ler seus dados ou se um agente dá uma resposta útil. Para fazer um teste de fumaça de uma implantação **existente** , execute **Validação do curso do Foundry → Executar fluxo de trabalho** em `main`. Escolha `hosted`, `prompt`ou `harness` e informe o nome do agente correspondente. O teste do/harness verifica o runtime salvo, envia um prompt pelo endpoint Responses com escopo do agente, exige um texto concluído e não vazio e limpa a conversa. A verificação do agente hospedado usa os [casos de teste de fumaça da Lição 4](../../lesson-4-agentdeployment/hosted-agent/tests/smoke-tests.json). Nenhum dos trabalhos implanta um agente.

Configure a variável do repositório `FOUNDRY_PROJECT_ENDPOINT`e os segredos `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` e `AZURE_SUBSCRIPTION_ID` para uma identidade do GitHub federada por OIDC [com](https://learn.microsoft.com/azure/developer/github/connect-from-azure-openid-connect) acesso de Usuário do Foundry **ao projeto de teste. Chamadas a modelos e ferramentas podem gerar custos. Use** a Lição 3 [para avaliação de qualidade; um teste de fumaça bem-sucedido não é uma avaliação de qualidade.](./lesson-3-agent-evals/README.md) 🎒 Outros cursos

## Nossa equipe produz outros cursos

Confira:! LangChain

<!-- CO-OP TRANSLATOR OTHER COURSES START -->
### LangChain4j para iniciantes
[![LangChain.js para iniciantes](https://img.shields.io/badge/LangChain4j%20for%20Beginners-22C55E?style=for-the-badge&&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchain4j-for-beginners)
[![LangChain para iniciantes](https://img.shields.io/badge/LangChain.js%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://aka.ms/langchainjs-for-beginners?WT.mc_id=m365-94501-dwahlin)
[![Azure](https://img.shields.io/badge/LangChain%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=0553D6)](https://github.com/microsoft/langchain-for-beginners?WT.mc_id=m365-94501-dwahlin)
---

### Edge / MCP / Agentes / AZD para iniciantes
[![IA de borda para iniciantes](https://img.shields.io/badge/AZD%20for%20Beginners-0078D4?style=for-the-badge&labelColor=E5E7EB&color=0078D4)](https://github.com/microsoft/AZD-for-beginners?WT.mc_id=academic-105485-koreyst)
[![MCP para iniciantes](https://img.shields.io/badge/Edge%20AI%20for%20Beginners-00B8E4?style=for-the-badge&labelColor=E5E7EB&color=00B8E4)](https://github.com/microsoft/edgeai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Agentes de IA para iniciantes](https://img.shields.io/badge/MCP%20for%20Beginners-009688?style=for-the-badge&labelColor=E5E7EB&color=009688)](https://github.com/microsoft/mcp-for-beginners?WT.mc_id=academic-105485-koreyst)
[![Série de IA generativa](https://img.shields.io/badge/AI%20Agents%20for%20Beginners-00C49A?style=for-the-badge&labelColor=E5E7EB&color=00C49A)](https://github.com/microsoft/ai-agents-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### IA generativa para iniciantes
[![IA generativa](https://img.shields.io/badge/Generative%20AI%20for%20Beginners-8B5CF6?style=for-the-badge&labelColor=E5E7EB&color=8B5CF6)](https://github.com/microsoft/generative-ai-for-beginners?WT.mc_id=academic-105485-koreyst)
[![.NET (IA generativa)](https://img.shields.io/badge/Generative%20AI%20(.NET)-9333EA?style=for-the-badge&labelColor=E5E7EB&color=9333EA)](https://github.com/microsoft/Generative-AI-for-beginners-dotnet?WT.mc_id=academic-105485-koreyst)
[![Java (IA generativa)](https://img.shields.io/badge/Generative%20AI%20(Java)-C084FC?style=for-the-badge&labelColor=E5E7EB&color=C084FC)](https://github.com/microsoft/generative-ai-for-beginners-java?WT.mc_id=academic-105485-koreyst)
[![JavaScript (Aprendizado fundamental)](https://img.shields.io/badge/Generative%20AI%20(JavaScript)-E879F9?style=for-the-badge&labelColor=E5E7EB&color=E879F9)](https://github.com/microsoft/generative-ai-with-javascript?WT.mc_id=academic-105485-koreyst)

---
 
### Aprendizado de máquina para iniciantes
[![Ciência de dados para iniciantes](https://img.shields.io/badge/ML%20for%20Beginners-22C55E?style=for-the-badge&labelColor=E5E7EB&color=22C55E)](https://aka.ms/ml-beginners?WT.mc_id=academic-105485-koreyst)
[![IA para iniciantes](https://img.shields.io/badge/Data%20Science%20for%20Beginners-84CC16?style=for-the-badge&labelColor=E5E7EB&color=84CC16)](https://aka.ms/datascience-beginners?WT.mc_id=academic-105485-koreyst)
[![Cibersegurança para iniciantes](https://img.shields.io/badge/AI%20for%20Beginners-A3E635?style=for-the-badge&labelColor=E5E7EB&color=A3E635)](https://aka.ms/ai-beginners?WT.mc_id=academic-105485-koreyst)
[![Desenvolvimento web para iniciantes](https://img.shields.io/badge/Cybersecurity%20for%20Beginners-F97316?style=for-the-badge&labelColor=E5E7EB&color=F97316)](https://github.com/microsoft/Security-101?WT.mc_id=academic-96948-sayoung)
[![IoT para iniciantes](https://img.shields.io/badge/Web%20Dev%20for%20Beginners-EC4899?style=for-the-badge&labelColor=E5E7EB&color=EC4899)](https://aka.ms/webdev-beginners?WT.mc_id=academic-105485-koreyst)
[![Desenvolvimento de XR para iniciantes](https://img.shields.io/badge/IoT%20for%20Beginners-14B8A6?style=for-the-badge&labelColor=E5E7EB&color=14B8A6)](https://aka.ms/iot-beginners?WT.mc_id=academic-105485-koreyst)
[![Série Copilot](https://img.shields.io/badge/XR%20Development%20for%20Beginners-38BDF8?style=for-the-badge&labelColor=E5E7EB&color=38BDF8)](https://github.com/microsoft/xr-development-for-beginners?WT.mc_id=academic-105485-koreyst)

---
 
### Copilot para programação em parceria com IA
[![Copilot para C](https://img.shields.io/badge/Copilot%20for%20AI%20Paired%20Programming-FACC15?style=for-the-badge&labelColor=E5E7EB&color=FACC15)](https://aka.ms/GitHubCopilotAI?WT.mc_id=academic-105485-koreyst)
[![.NET#/Aventura com o Copilot](https://img.shields.io/badge/Copilot%20for%20C%23/.NET-FBBF24?style=for-the-badge&labelColor=E5E7EB&color=FBBF24)](https://github.com/microsoft/mastering-github-copilot-for-dotnet-csharp-developers?WT.mc_id=academic-105485-koreyst)
[![Como contribuir](https://img.shields.io/badge/Copilot%20Adventure-FDE68A?style=for-the-badge&labelColor=E5E7EB&color=FDE68A)](https://github.com/microsoft/CopilotAdventures?WT.mc_id=academic-105485-koreyst)
<!-- CO-OP TRANSLATOR OTHER COURSES END -->

## Este projeto aceita contribuições e sugestões. A maioria das contribuições exige que você concorde com um

Contrato de Licença de Contribuidor
CLA (declarando que você tem o direito de conceder, e de fato concede, a nós) os direitos de usar sua contribuição. Para saber mais, visite
Ao enviar uma solicitação de pull, um bot do CLA determinará automaticamente se você precisa fornecer <https://cla.opensource.microsoft.com>.

um CLA e atualizará a solicitação de pull conforme necessário
por exemplo, com uma verificação de status ou um comentário (. Basta seguir as instruções)fornecidas pelo bot. Você só precisará fazer isso uma vez em todos os repositórios que usam nosso CLA.
Este projeto adotou o

Código de Conduta de Código Aberto da Microsoft [Para mais informações, consulte as](https://opensource.microsoft.com/codeofconduct/).
Perguntas frequentes sobre o Código de Conduta [ou](https://opensource.microsoft.com/codeofconduct/faq/) entre em contato com
opencode@microsoft.com [se tiver outras dúvidas ou comentários.](mailto:opencode@microsoft.com) Marcas registradas

## Este projeto pode conter marcas registradas ou logotipos de projetos, produtos ou serviços. O uso autorizado de marcas registradas ou logotipos da Microsoft

está sujeito às
Diretrizes de marca e marcas registradas da Microsoft
[. O uso de marcas registradas ou logotipos da Microsoft em versões modificadas deste projeto não deve causar confusão nem sugerir o patrocínio da Microsoft.](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general).
Qualquer uso de marcas registradas ou logotipos de terceiros está sujeito às políticas desses terceiros.
Como obter ajuda

## Se você estiver com dificuldades ou tiver dúvidas sobre como criar aplicativos de IA, participe:

Discord do Microsoft Foundry

[Se tiver comentários sobre o produto ou encontrar erros durante o desenvolvimento, visite:](https://discord.gg/Kuaw3ktsu6)

Fórum de desenvolvedores do Microsoft Foundry

[![Fórum de desenvolvedores do Microsoft Foundry](https://img.shields.io/badge/GitHub-Microsoft_Foundry_Developer_Forum-blue?style=for-the-badge&logo=github&color=000000&logoColor=fff)](https://aka.ms/foundry/forum)

---

<!-- CO-OP TRANSLATOR DISCLAIMER START -->
**Aviso Legal**:
Este documento foi traduzido usando o serviço de tradução por IA [Co-op Translator](https://github.com/Azure/co-op-translator). Embora nos esforcemos pela precisão, por favor, esteja ciente de que traduções automatizadas podem conter erros ou imprecisões. O documento original em seu idioma nativo deve ser considerado a fonte autorizada. Para informações críticas, recomenda-se tradução profissional humana. Não nos responsabilizamos por quaisquer mal-entendidos ou interpretações incorretas decorrentes do uso desta tradução.
<!-- CO-OP TRANSLATOR DISCLAIMER END -->