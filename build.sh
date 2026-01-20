#!/bin/bash

echo "========================================"
echo "Build do bite com cx_Freeze"
echo "========================================"
echo ""

# Verificar se cx_Freeze está instalado
if ! python -c "import cx_Freeze" 2>/dev/null; then
    echo "[ERRO] cx_Freeze não está instalado!"
    echo "Instalando cx_Freeze..."
    pip install cx_Freeze
    if [ $? -ne 0 ]; then
        echo "[ERRO] Falha ao instalar cx_Freeze"
        exit 1
    fi
fi

echo ""
echo "Limpando builds anteriores..."
rm -rf build dist

echo ""
echo "Iniciando build..."
python setup.py build

if [ $? -ne 0 ]; then
    echo ""
    echo "[ERRO] Build falhou!"
    exit 1
fi

echo ""
echo "========================================"
echo "Build concluído com sucesso!"
echo "========================================"
echo ""
echo "O executável está em: dist/bite"
echo ""
