import unittest
from triagem.modelo import EXEMPLOS, treinar


class Triagem(unittest.TestCase):
    def setUp(self):
        self.prever = treinar(EXEMPLOS)

    def test_acento(self):
        self.assertEqual(self.prever("MEMORIA SERVIDOR"), self.prever("memória servidor"))

    def test_vazio(self):
        self.assertEqual(self.prever("")["fila"], "revisao")

    def test_empate(self):
        self.assertEqual(self.prever("disco cheio conta bloqueada")["fila"], "revisao")

    def test_fila_erp(self):
        self.assertEqual(self.prever("fila de integração")["fila"], "erp")

    def test_sem_termos(self):
        self.assertEqual(self.prever("cadeira quebrada")["fila"], "revisao")
