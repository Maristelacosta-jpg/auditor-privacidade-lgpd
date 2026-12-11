# 🛡️ Auditor de Privacidade & LGPD em Tempo Real

Aplicação interativa desenvolvida em **Python** e **Streamlit** para identificar automaticamente **Dados Pessoais e Dados Pessoais Sensíveis** (nos termos da **Lei nº 13.709/2018 — LGPD**) em ficheiros CSV e Excel, calcular um **Score de Risco LGPD** e gerar uma base anonimizada pronta para exportação.

🔗 **Aplicação online:** [Acessar no Streamlit Cloud](https://qw5rl3beaq78qxlgxse6oq.streamlit.app/)

---

## 🎯 Problema de Negócio

Equipas de dados, atendimento e operações recebem diariamente planilhas contendo identificadores diretos, dados de contacto, informações financeiras ou dados sensíveis de saúde. Partilhar ou carregar esses ficheiros em ferramentas de análise sem triagem prévia aumenta o risco de exposição indevida e de não conformidade com a LGPD.

Esta ferramenta automatiza a primeira etapa de governança e privacidade diretamente no navegador, permitindo validar o risco de uma base e aplicar técnicas de proteção antes do uso ou partilha.

---

## ✨ Funcionalidades Principais

* **Carregamento Flexível:** Permite testar imediatamente com um dataset fictício de demonstração ou fazer upload de ficheiros `.csv` e `.xlsx`.
* **Deteção Automatizada de Dados (Regex + Análise Semântica):** Identifica padrões como CPF, e-mail, telefone, cartão de crédito e CEP, bem como colunas associadas a dados sensíveis (ex.: saúde), dados de contacto, identificadores diretos e remuneração.
* **Score de Risco LGPD (0 a 100):** Classifica o nível de exposição em *Baixo*, *Moderado* ou *Crítico*, acompanhado por indicadores numéricos e gráficos interativos com **Plotly**.
* **Anonimização e Exportação:** Permite selecionar as colunas a proteger e aplicar **Mascaramento Parcial** ou **Hash SHA-256 (Pseudonimização)**, com descarregamento imediato da base tratada em `.csv`.
* **Inspeção da Base Original:** Inclui uma aba dedicada à prévia dos dados brutos carregados.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python
* **Interface Web:** [Streamlit](https://streamlit.io/)
* **Manipulação de Dados:** [Pandas](https://pandas.pydata.org/) e `openpyxl`
* **Visualização de Dados:** [Plotly](https://plotly.com/python/)
* **Segurança e Privacidade:** Expressões regulares (`re`) e hashing (`hashlib` / SHA-256)

---

## 📂 Estrutura do Projeto

```text
auditor-privacidade-lgpd/
├── app.py              # Código principal da aplicação Streamlit
├── requirements.txt    # Dependências do projeto
└── README.md           # Documentação do repositório
