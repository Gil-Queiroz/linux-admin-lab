import unittest
from fastapi.testclient import TestClient

from .app import app
from .engine import CASOS, analisar, diagnosticar


class Operacao(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.rows = CASOS[0]["amostras"]

    def test_cenarios(self):
        for caso, alvo in zip(CASOS, ["parado", "ocioso", "acumulo", "indefinido", "ativo"]):
            with self.subTest(caso=caso["nome"]):
                self.assertEqual(diagnosticar(caso["amostras"]), alvo)

    def test_tempo_insuficiente(self):
        self.assertEqual(diagnosticar(self.rows[:5]), "indefinido")

    def test_lacuna(self):
        self.assertEqual(diagnosticar(self.rows[:2]+self.rows[3:]), "indefinido")

    def test_inativo(self):
        self.assertEqual(diagnosticar([[0, 9, 10, 0]]), "offline")

    def test_texto_nao_muda_diagnostico(self):
        result = analisar("conta bloqueada", self.rows)
        self.assertEqual(result["codigo"], "parado")
        self.assertEqual(result["triagem"]["fila"], "acesso")

    def test_painel(self):
        html = self.client.get("/").text
        self.assertIn("Integração", html)
        self.assertNotIn("__CASOS__", html)

    def test_post(self):
        res = self.client.post("/analisar", json={"texto": "fila de integração", "amostras": self.rows})
        self.assertEqual(res.json()["codigo"], "parado")

    def test_dados_invalidos(self):
        for rows in ([], [[0, 1]], [[0,-1,0,1]], [[0,1,2,3]], [[0,1,2,True]], self.rows*2):
            with self.subTest(rows=rows):
                r = self.client.post("/analisar", json={"texto":"", "amostras":rows})
                self.assertEqual(r.status_code, 422)
