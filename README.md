# 🛡️ ISO 27001 Audit Checker

Ferramenta web para condução e gestão de auditorias internas baseadas na **ISO/IEC 27001:2022**, desenvolvida como para ser uma ferramenta de auxílio no GRC (Governança, Risco e Conformidade).

---

## 📋 Sobre o Projeto

O **ISO 27001 Audit Checker** é uma aplicação web que permite conduzir auditorias de conformidade com a ISO/IEC 27001:2022, cobrindo todos os **93 controles** distribuídos nas 4 categorias da norma:

- 🏢 **A5** — Controles Organizacionais (37 controles)
- 👥 **A6** — Controles de Pessoas (8 controles)
- 🔒 **A7** — Controles Físicos (14 controles)
- 💻 **A8** — Controles Tecnológicos (34 controles)

---

## ✨ Funcionalidades

- ✅ Avaliação de todos os 93 controles da ISO 27001:2022
- 💾 Salvamento automático via AJAX — sem perda de progresso
- 📊 Dashboard de conformidade por categoria com barras de progresso
- 📁 Múltiplas auditorias simultâneas por empresa
- 📄 Exportação de relatório em **PDF profissional**
- 📊 Exportação de relatório em **Excel** com dashboard e abas de não conformidades
- 🔴 Identificação automática de não conformidades críticas
- 📈 Cálculo automático de percentual de conformidade geral e por categoria

---

## 🛠️ Tecnologias

| Tecnologia | Uso |
|---|---|
| Python 3 | Backend |
| Flask | Framework web |
| SQLite | Banco de dados |
| openpyxl | Geração de relatório Excel |
| fpdf2 | Geração de relatório PDF |
| HTML/CSS/JavaScript | Frontend |

---

## 🚀 Como executar

```bash
# Clone o repositório
git clone https://github.com/henriquexv/ISO-27001-audit-checker.git
cd iso-27001-audit-checker

# Instale as dependências
pip install -r requirements.txt

# Execute a aplicação
python app.py

# Acesse no navegador
http://localhost:5000
```

---

## 📁 Estrutura do Projeto

```
iso27001-audit-checker/
├── app.py                  # Aplicação Flask principal
├── database.py             # Módulo SQLite — CRUD de auditorias
├── report_generator.py     # Gerador de PDF e Excel
├── requirements.txt        # Dependências Python
├── data/
│   └── controls.json       # Base completa de controles ISO 27001:2022
├── templates/
│   ├── base.html           # Layout base
│   ├── index.html          # Dashboard de auditorias
│   ├── new_audit.html      # Formulário de nova auditoria
│   ├── checklist.html      # Interface de avaliação de controles
│   └── summary.html        # Resumo executivo e exportações
└── reports/                # Relatórios gerados (PDF e Excel)
```

---

## 📊 Fluxo de uso

```
1. Criar auditoria → informar empresa, auditor e escopo
2. Avaliar controles → Conforme / Parcialmente conforme / Não conforme / N/A
3. Registrar evidências e observações por controle
4. Visualizar resumo → conformidade geral e por categoria
5. Exportar relatório → PDF executivo ou Excel com dashboard
```

---

## 🎯 Contexto acadêmico

Projeto desenvolvido como parte do portfólio de estudos em **Segurança da Informação e GRC**, aplicando na prática os conceitos da ISO/IEC 27001:2022, gestão de auditorias e conformidade regulatória.

**Frameworks e normas utilizados:**
- ISO/IEC 27001:2022 — Sistema de Gestão de Segurança da Informação
- ISO 19011 — Diretrizes para auditoria de sistemas de gestão

---

## 👤 Autor

**João Henrique**
Especialização em GRC e Segurança da Informação

[![LinkedIn](https://img.shields.io/badge/LinkedIn-João%20Henrique-blue)](https://www.linkedin.com/in/joaohenrique-dias/)

---
