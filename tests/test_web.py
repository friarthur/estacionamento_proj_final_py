import unittest
from datetime import datetime, timedelta
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app import criar_app


class TestInterfaceWeb(unittest.TestCase):

    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = pasta.name
        self.app = criar_app(self.pasta)
        self.app.testing = True
        self.navegador = self.app.test_client()
        self.controller = self.app.config["CONTROLLER"]

    def cadastrar(self, nome, cpf, tipo):
        return self.navegador.post(
            "/clientes", data={"nome": nome, "cpf": cpf, "tipo": tipo},
            follow_redirects=True
        )

    def entrar(self, cpf, placa, tipo="1"):
        return self.navegador.post(
            "/entrada", data={"cpf": cpf, "placa": placa, "modelo": "Modelo", "tipo": tipo},
            follow_redirects=True
        )

    def consultar_saida(self, placa):
        sucesso, dados = self.controller.simular_saida(placa)
        self.assertTrue(sucesso)
        saida = dados["registro"].data_hora_entrada + timedelta(hours=3)
        with patch("controllers.estacionamento_controller.datetime", wraps=datetime) as relogio:
            relogio.now.return_value = saida
            resposta = self.navegador.get("/saida", query_string={"placa": placa})
        with self.navegador.session_transaction() as sessao:
            codigo = sessao["saida"]["codigo"]
        return resposta.get_data(as_text=True), codigo

    def test_paginas_e_recursos_estaticos(self):
        for caminho in ("/", "/clientes", "/entrada", "/saida", "/estacionados",
                        "/pagamentos", "/relatorio", "/static/css/style.css", "/static/js/script.js"):
            with self.subTest(caminho=caminho):
                with self.navegador.get(caminho) as resposta:
                    self.assertEqual(resposta.status_code, 200)

    def test_cadastro_busca_e_placa_duplicada(self):
        self.assertEqual(self.cadastrar("Ana", "123.456.789-00", "1").status_code, 200)
        resposta = self.cadastrar("Outro", "12345678900", "2")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("CPF já cadastrado", resposta.get_data(as_text=True))
        self.assertIn("Ana", self.navegador.get("/clientes?cpf=12345678900").get_data(as_text=True))
        self.assertEqual(self.entrar("12345678900", "abc1234", "2").status_code, 200)
        resposta = self.entrar("12345678900", "ABC1234")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("Veículo já estacionado", resposta.get_data(as_text=True))

    def test_fluxo_tarifas_pagamentos_relatorio_e_reinicio(self):
        for tipo, nome, forma, desconto, final in (
            ("1", "Ana", "1", "0,00", "30,00"),
            ("2", "Bia", "3", "15,00", "15,00"),
            ("3", "Caio", "ISENTO", "30,00", "0,00")
        ):
            placa = "ABC123" + tipo
            self.assertEqual(self.cadastrar(nome, tipo, tipo).status_code, 200)
            self.assertEqual(self.entrar(tipo, placa).status_code, 200)
            resumo, codigo = self.consultar_saida(placa)
            self.assertIn(f'<dt>Valor original</dt><dd>R$ 30,00</dd>', resumo)
            self.assertIn(f"<dt>Desconto</dt><dd>R$ {desconto}</dd>", resumo)
            self.assertIn(f'class="valor-final">R$ {final}', resumo)
            dados = {"codigo": codigo, "forma": forma, "acao": "confirmar", "valor_final": "999"}
            resposta = self.navegador.post("/saida", data=dados, follow_redirects=True)
            self.assertIn("Pagamento realizado", resposta.get_data(as_text=True))
            duplicado = self.navegador.post("/saida", data=dados, follow_redirects=True)
            self.assertIn("Resumo expirado", duplicado.get_data(as_text=True))

        novo_app = criar_app(self.pasta)
        navegador = novo_app.test_client()
        historico = navegador.get("/pagamentos").get_data(as_text=True)
        for texto in ("Ana", "Bia", "Caio", "PIX", "Cartão", "Isenção Mensalista"):
            self.assertIn(texto, historico)
        relatorio = navegador.get("/relatorio").get_data(as_text=True)
        for total in ("R$ 90,00", "R$ 45,00", "Mensalista", "Por forma de pagamento"):
            self.assertIn(total, relatorio)
        self.assertIn("Pátio vazio", navegador.get("/").get_data(as_text=True))
        dados = novo_app.config["CONTROLLER"].gerar_relatorio_financeiro()
        self.assertEqual(dados["total_operacoes"], 3)
        self.assertEqual(dados["total_descontos"], 45)
        self.assertEqual(dados["total_arrecadado"], 45)

    def test_cancelamento_mantem_veiculo_apos_reinicio(self):
        self.cadastrar("Ana", "001", "3")
        self.entrar("001", "ABC1234")
        resumo, codigo = self.consultar_saida("ABC1234")
        self.assertIn("Isenção Mensalista", resumo)
        resposta = self.navegador.post(
            "/saida", data={"codigo": codigo, "acao": "cancelar"}, follow_redirects=True
        )
        self.assertIn("Operação cancelada", resposta.get_data(as_text=True))
        novo_app = criar_app(self.pasta)
        navegador = novo_app.test_client()
        self.assertIn("ABC1234", navegador.get("/estacionados").get_data(as_text=True))
        self.assertIn("Nenhum pagamento registrado", navegador.get("/pagamentos").get_data(as_text=True))

    def test_resumos_em_duas_sessoes_geram_um_pagamento(self):
        self.cadastrar("Ana", "001", "2")
        self.entrar("001", "ABC1234")
        outro_navegador = self.app.test_client()
        outro_navegador.get("/saida?placa=ABC1234")
        with outro_navegador.session_transaction() as sessao:
            outro_codigo = sessao["saida"]["codigo"]

        _, codigo = self.consultar_saida("ABC1234")
        self.navegador.post(
            "/saida", data={"codigo": codigo, "acao": "confirmar", "forma": "2"}
        )
        resposta = outro_navegador.post(
            "/saida", data={"codigo": outro_codigo, "acao": "confirmar", "forma": "2"},
            follow_redirects=True
        )
        self.assertIn("Veículo não encontrado", resposta.get_data(as_text=True))
        self.assertEqual(len(self.controller.consultar_pagamentos()), 1)
