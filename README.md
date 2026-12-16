# Hub de Controladoria Jurídica (Legal Ops)

Protótipo funcional desenvolvido em **Python, Flet e SQLite** para demonstrar rotinas reais de **Controladoria Jurídica, Gestão de Prazos Fatais e Auditoria de Fluxo Processual**.

## Objetivo do Projeto

Em escritórios de advocacia e departamentos jurídicos, a Controladoria atua como o núcleo de inteligência operacional, mitigação de riscos (perda de prazo) e padronização de dados. Este projeto aplica conceitos de **Qualidade, SLA e Legal Operations** em um painel leve e auditável.

## Funcionalidades

- **Dashboard de Indicadores (KPIs):** Monitoramento em tempo real de processos ativos, prazos em aberto, compromissos de alta/crítica prioridade, alertas de auditoria e valor total da carteira.
- **Controle de Prazos Fatais:** Fila ordenada cronologicamente por data limite, com filtros por status (*Pendente, Em Elaboração, Em Revisão, Protocolado*), área do Direito e busca por número CNJ ou cliente.
- **Baixa Auditável de Protocolo:** Registro automático de comprovante de protocolo e gravação imediata na trilha de auditoria.
- **Trilha de Auditoria & Qualidade:** Acompanhamento das etapas internas (*Triagem de Publicação, Cadastro, Distribuição, Conferência Documental, Revisão Pré-Protocolo e Arquivamento*) com sinalização de pendências documentais e alertas de SLA.

## Estrutura do Repositório

- `database.py`: Modelagem relacional em SQLite com integridade referencial (`FOREIGN KEY`), restrições de domínio (`CHECK`) e consultas analíticas.
- `seed_demo.py`: Gerador de base fictícia realista com processos no padrão CNJ (TJMS, TRF3 e TRT24) e prazos relativos à data atual.
- `app.py`: Interface gráfica interativa construída com Flet.

## Como Executar Localmente

```bash
# 1. Instalar a dependência de interface
pip install -r requirements.txt

# 2. (Opcional) Gerar ou resetar os dados fictícios
python seed_demo.py

# 3. Iniciar o painel
python app.py
