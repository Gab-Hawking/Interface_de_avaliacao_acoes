@echo off
title Rodando Streamlit - Interface de Avaliacao de Acoes
echo Iniciando o servidor Streamlit...

:: Navega ate a unidade E:
E:

:: Entra na pasta do seu projeto
cd "E:\Claude\ProjetosClaudeCode\Interface_de_avaliacao_acoes"

:: Executa o comando
streamlit run app.py

pause