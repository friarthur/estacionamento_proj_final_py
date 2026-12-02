import unittest
import tempfile
import os
import shutil
from datetime import datetime, timedelta
from unittest.mock import patch

from models.cliente import ClienteComum, ClienteVip, ClienteMensalista
from models.veiculo import Carro, Moto
from repositories.cliente_repository import ClienteRepository
from repositories.estacionamento_repository import EstacionamentoRepository
from repositories.pagamento_repository import PagamentoRepository
from controllers.estacionamento_controller import EstacionamentoController


class TestSistemaEstacionamento(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.arq_clientes = os.path.join(self.temp_dir, "clientes.json")
        self.arq_estacionados = os.path.join(self.temp_dir, "estacionados.json")
        self.arq_pagamentos = os.path.join(self.temp_dir, "pagamentos.json")

        self.cliente_repo = ClienteRepository(self.arq_clientes)
        self.estacionamento_repo = EstacionamentoRepository(self.arq_estacionados)
        self.pagamento_repo = PagamentoRepository(self.arq_pagamentos)

        self.controller = EstacionamentoController(
            self.cliente_repo,
            self.estacionamento_repo,
            self.pagamento_repo
        )

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_regras_tarifas_clientes_e_veiculos(self):
        carro = Carro("ABC1234", "Sedan")
        moto = Moto("XYZ9999", "Scooter")

        tarifa_carro_3h = carro.calcular_valor_permanencia(3)
        tarifa_moto_3h = moto.calcular_valor_permanencia(3)

        self.assertEqual(tarifa_carro_3h, 30.0)
        self.assertEqual(tarifa_moto_3h, 15.0)

        comum = ClienteComum(1, "Carlos", "111")
        vip = ClienteVip(2, "Mariana", "222")
        mensalista = ClienteMensalista(3, "Roberto", "333")

        self.assertEqual(comum.calcular_tarifa(tarifa_carro_3h), 30.0)
        self.assertEqual(vip.calcular_tarifa(tarifa_carro_3h), 15.0)
        self.assertEqual(mensalista.calcular_tarifa(tarifa_carro_3h), 0.0)

    def test_cadastro_cliente_e_validacao_cpf_duplicado(self):
        sucesso, _ = self.controller.cadastrar_cliente("Arthur", "12345678900", "1")
        self.assertTrue(sucesso)

        sucesso_dup, msg = self.controller.cadastrar_cliente("Outro Arthur", "123.456.789-00", "2")
        self.assertFalse(sucesso_dup)
        self.assertIn("CPF já cadastrado", msg)

    def test_entrada_e_validacao_placa_duplicada(self):
        self.controller.cadastrar_cliente("Beatriz", "98765432100", "1")
        sucesso_ent, _ = self.controller.registrar_entrada("98765432100", "IXO1010", "Civic", "1")
        self.assertTrue(sucesso_ent)

        sucesso_dup, msg = self.controller.registrar_entrada("98765432100", "IXO1010", "Civic", "1")
        self.assertFalse(sucesso_dup)
        self.assertIn("já estacionado", msg)

    def test_ciclo_completo_saida_e_pagamento(self):
        self.controller.cadastrar_cliente("Juliana", "55555555555", "2")
        self.controller.registrar_entrada("55555555555", "VIP2026", "Corolla", "1")

        registro = self.estacionamento_repo.buscar_por_placa("VIP2026")
        saida_momento = registro.data_hora_entrada + timedelta(hours=3)
        sucesso_sim, dados = self.controller.simular_saida("VIP2026", saida_momento)
        self.assertTrue(sucesso_sim)
        self.assertEqual(dados["valor_original"], 30.0)
        self.assertEqual(dados["desconto"], 15.0)
        self.assertEqual(dados["valor_final"], 15.0)

        sucesso_pag, _ = self.controller.confirmar_saida_e_pagamento(dados, "1")
        self.assertTrue(sucesso_pag)

        self.assertIsNone(self.estacionamento_repo.buscar_por_placa("VIP2026"))
        pagamentos = self.pagamento_repo.obter_todos()
        self.assertEqual(len(pagamentos), 1)
        self.assertEqual(pagamentos[0].valor_final, 15.0)
        self.assertEqual(pagamentos[0].forma_pagamento, "PIX")
        self.assertFalse(self.controller.confirmar_saida_e_pagamento(dados, "1")[0])
        self.assertEqual(len(self.pagamento_repo.obter_todos()), 1)

    def test_relatorio_financeiro(self):
        self.controller.cadastrar_cliente("Cli 1", "001", "1")
        self.controller.cadastrar_cliente("Cli 2", "002", "3")

        self.controller.registrar_entrada("001", "AAA1111", "Gol", "1")
        self.controller.registrar_entrada("002", "BBB2222", "Biz", "2")

        entrada_1 = self.estacionamento_repo.buscar_por_placa("AAA1111").data_hora_entrada
        dados_1 = self.controller.simular_saida("AAA1111", entrada_1 + timedelta(hours=2))[1]
        self.controller.confirmar_saida_e_pagamento(dados_1, "2")

        entrada_2 = self.estacionamento_repo.buscar_por_placa("BBB2222").data_hora_entrada
        dados_2 = self.controller.simular_saida("BBB2222", entrada_2 + timedelta(hours=2))[1]
        self.controller.confirmar_saida_e_pagamento(dados_2, "ISENTO")

        rel = self.controller.gerar_relatorio_financeiro()
        self.assertEqual(rel["total_operacoes"], 2)
        self.assertEqual(rel["total_bruto"], 30.0)
        self.assertEqual(rel["total_descontos"], 10.0)
        self.assertEqual(rel["total_arrecadado"], 20.0)
        self.assertEqual(rel["atendimentos_por_tipo"]["Comum"], 1)
        self.assertEqual(rel["atendimentos_por_tipo"]["Mensalista"], 1)
        self.assertEqual(rel["arrecadacao_por_forma"]["Dinheiro"], 20.0)


    def test_campos_obrigatorios_e_recuperacao_das_classes(self):
        self.assertFalse(self.controller.cadastrar_cliente(" ", "001", "1")[0])
        self.assertFalse(self.controller.cadastrar_cliente("Ana", " ", "1")[0])
        self.assertFalse(self.controller.cadastrar_cliente("Ana", "001", "9")[0])
        for tipo, classe in (("1", ClienteComum), ("2", ClienteVip), ("3", ClienteMensalista)):
            self.assertTrue(self.controller.cadastrar_cliente("Ana", tipo, tipo)[0])
            cliente = ClienteRepository(self.arq_clientes).buscar_por_cpf(tipo)
            self.assertIsInstance(cliente, classe)
        self.assertTrue(self.controller.registrar_entrada("2", "MOT1234", "Biz", "2")[0])
        registro = EstacionamentoRepository(self.arq_estacionados).buscar_por_placa("mot1234")
        self.assertIsInstance(registro.cliente, ClienteVip)
        self.assertIsInstance(registro.veiculo, Moto)

    def test_arredondamento_das_horas(self):
        entrada = datetime(2026, 1, 1, 10)
        for minutos, horas in ((0, 1), (59, 1), (60, 1), (61, 2), (180, 3)):
            saida = entrada + timedelta(minutes=minutos)
            self.assertEqual(self.controller.calcular_permanencia_horas(entrada, saida), horas)

    def test_cancelamento_e_forma_invalida(self):
        self.controller.cadastrar_cliente("Ana", "001", "3")
        self.controller.registrar_entrada("001", "MEN1234", "Gol", "1")
        sucesso, dados = self.controller.simular_saida("MEN1234")
        self.assertTrue(sucesso)
        self.assertFalse(self.controller.confirmar_saida_e_pagamento(dados, "0")[0])
        self.assertFalse(self.controller.confirmar_saida_e_pagamento(dados, "1")[0])
        self.assertIsNotNone(self.estacionamento_repo.buscar_por_placa("MEN1234"))
        self.assertEqual(self.pagamento_repo.obter_todos(), [])

    def test_recuperacao_apos_falha_ao_liberar(self):
        self.controller.cadastrar_cliente("Ana", "001", "1")
        self.controller.registrar_entrada("001", "ABC1234", "Gol", "1")
        sucesso, dados = self.controller.simular_saida("ABC1234")
        self.assertTrue(sucesso)
        with patch.object(self.estacionamento_repo, "remover_por_placa", side_effect=OSError):
            with self.assertRaises(OSError):
                self.controller.confirmar_saida_e_pagamento(dados, "3")
        self.assertIsNotNone(self.estacionamento_repo.buscar_por_placa("ABC1234"))

        reiniciado = EstacionamentoController(
            ClienteRepository(self.arq_clientes),
            EstacionamentoRepository(self.arq_estacionados),
            PagamentoRepository(self.arq_pagamentos)
        )
        self.assertEqual(reiniciado.listar_estacionados(), [])
        self.assertFalse(reiniciado.confirmar_saida_e_pagamento(dados, "3")[0])
        self.assertEqual(len(reiniciado.consultar_pagamentos()), 1)
        self.assertTrue(reiniciado.registrar_entrada("001", "ABC1234", "Gol", "1")[0])
        self.assertFalse(reiniciado.confirmar_saida_e_pagamento(dados, "3")[0])
        self.assertEqual(len(reiniciado.listar_estacionados()), 1)

    def test_falha_na_gravacao_do_pagamento_mantem_veiculo(self):
        self.controller.cadastrar_cliente("Ana", "001", "1")
        self.controller.registrar_entrada("001", "ABC1234", "Gol", "1")
        sucesso, dados = self.controller.simular_saida("ABC1234")
        self.assertTrue(sucesso)
        with patch("repositories.arquivo_json.os.replace", side_effect=OSError):
            with self.assertRaises(OSError):
                self.controller.confirmar_saida_e_pagamento(dados, "1")
        self.assertEqual(self.pagamento_repo.obter_todos(), [])
        self.assertIsNotNone(self.estacionamento_repo.buscar_por_placa("ABC1234"))
        self.assertTrue(self.controller.confirmar_saida_e_pagamento(dados, "1")[0])


if __name__ == "__main__":
    unittest.main()
