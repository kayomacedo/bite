"""
Script para executar todos os testes da aplicação
"""
import sys
import os
import unittest

def run_all_tests():
    """Executa todos os testes"""
    # Adicionar diretório atual ao path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    # Descobrir e executar todos os testes
    loader = unittest.TestLoader()
    start_dir = os.path.join(os.path.dirname(__file__), 'tests')
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    # Executar testes
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Retornar código de saída
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    print("=" * 70)
    print("EXECUTANDO TODOS OS TESTES - TODO LIST APP")
    print("=" * 70)
    print()
    
    exit_code = run_all_tests()
    sys.exit(exit_code)
