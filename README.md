# Associação Mãos Unidas — MVP de Controle de Cestas e Estoque (PEPS)

Protótipo funcional (MVP) desenvolvido em Python e Flask para apoiar o atendimento de famílias beneficiárias, o controle de entregas por ciclo e a gestão de lotes de cestas básicas com prioridade PEPS (Primeiro que Entra, Primeiro que Sai).

## Principais funcionalidades
- Identificação e cadastro de beneficiários por CPF.
- Prevenção e alerta de possível entrega duplicada no mesmo ciclo de referência.
- Gestão de lotes em ordem PEPS (validade mais próxima primeiro) e baixa de estoque.
- Interface web com fluxo de 3 telas (*Menu*, *Entrega (CPF + PEPS)* e *Alertas / Resultado*).

## Como executar localmente (Windows / PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\pip.exe install -r requirements.txt
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe run.py## Revisao Tecnica 
- Regra PEPS: lotes ordenados pela data de validade mais proxima.
- Rotas Flask: /menu, /atendimento e /resultado com validacao de CPF.
