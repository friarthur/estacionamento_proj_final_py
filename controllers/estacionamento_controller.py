import math
from datetime import datetime
from models.cliente import MAPA_CLIENTES
from models.veiculo import Carro, Moto
from models.registro_estacionamento import RegistroEstacionamento
from models.pagamento import Pagamento
from models.relatorio_financeiro import RelatorioFinanceiro


TIPOS_CLIENTE = {"1": "Comum", "2": "VIP", "3": "Mensalista"}
FORMAS_PAGAMENTO = {"1": "PIX", "2": "Dinheiro", "3": "Cartão"}


class EstacionamentoController:

    def __init__(self, cliente_repo, estacionamento_repo, pagamento_repo):
        self._cliente_repo = cliente_repo
        self._estacionamento_repo = estacionamento_repo
        self._pagamento_repo = pagamento_repo

    def cadastrar_cliente(self, nome, cpf, tipo_opcao):
        nome = nome.strip()
        cpf = cpf.strip()

        if not nome or not cpf.replace(".", "").replace("-", "").strip():
            return False, "Nome e CPF são obrigatórios."

        if self._cliente_repo.buscar_por_cpf(cpf):
            return False, "CPF já cadastrado."

        tipo = TIPOS_CLIENTE.get(tipo_opcao)
        if tipo is None:
            return False, "Tipo de cliente inválido."

        classe = MAPA_CLIENTES[tipo]
        cliente = classe(self._cliente_repo.proximo_id(), nome, cpf)
        self._cliente_repo.salvar(cliente)

        return True, "Cliente cadastrado com sucesso!"

    def listar_clientes(self):
        return self._cliente_repo.obter_todos()

    def buscar_cliente(self, cpf):
        return self._cliente_repo.buscar_por_cpf(cpf)

    def registrar_entrada(self, cpf, placa, modelo, tipo_veiculo):
        cpf = cpf.strip()
        placa = placa.strip().upper()
        modelo = modelo.strip()

        if not placa or not modelo:
            return False, "Placa e modelo são obrigatórios."

        cliente = self._cliente_repo.buscar_por_cpf(cpf)

        if not cliente:
            return False, "Cliente não encontrado."

        if self._buscar_estacionado(placa):
            return False, "Veículo já estacionado."

        if tipo_veiculo == "1":
            veiculo = Carro(placa, modelo)
        elif tipo_veiculo == "2":
            veiculo = Moto(placa, modelo)
        else:
            return False, "Tipo de veículo inválido."

        registro = RegistroEstacionamento(
            cliente,
            veiculo,
            datetime.now()
        )

        self._estacionamento_repo.salvar(registro)

        return True, "Entrada registrada com sucesso!"

    def listar_estacionados(self):
        registros = []
        pagamentos = self._pagamento_repo.obter_todos()
        for registro in self._estacionamento_repo.obter_todos():
            if self._remover_se_pago(registro, pagamentos):
                continue
            registros.append(registro)
        return registros

    def _remover_se_pago(self, registro, pagamentos):
        for pagamento in pagamentos:
            if (pagamento.placa_veiculo == registro.veiculo.placa
                    and pagamento.data_hora_entrada == registro.data_hora_entrada):
                self._estacionamento_repo.remover_por_placa(registro.veiculo.placa)
                return True
        return False

    def _buscar_estacionado(self, placa):
        registro = self._estacionamento_repo.buscar_por_placa(placa)
        if registro and self._remover_se_pago(registro, self._pagamento_repo.obter_todos()):
            return None
        return registro

    def calcular_permanencia_horas(self, entrada, saida):
        segundos = (saida - entrada).total_seconds()
        horas = math.ceil(segundos / 3600)

        if horas < 1:
            horas = 1

        return horas

    def simular_saida(self, placa, data_hora_saida=None):
        placa = placa.strip().upper()
        registro = self._buscar_estacionado(placa)

        if not registro:
            return False, "Veículo não encontrado."

        if data_hora_saida is None:
            data_hora_saida = datetime.now()

        if data_hora_saida < registro.data_hora_entrada:
            return False, "Horário de saída anterior à entrada."

        horas = self.calcular_permanencia_horas(
            registro.data_hora_entrada,
            data_hora_saida
        )

        valor_original = registro.veiculo.calcular_valor_permanencia(horas)
        valor_final = registro.cliente.calcular_tarifa(valor_original)
        desconto = valor_original - valor_final

        dados = {
            "registro": registro,
            "data_hora_saida": data_hora_saida,
            "horas_cobradas": horas,
            "valor_original": valor_original,
            "desconto": desconto,
            "valor_final": valor_final
        }

        return True, dados

    def confirmar_saida_e_pagamento(self, dados_saida, opcao_pagamento):
        if opcao_pagamento == "0":
            return False, "Operação cancelada."

        anterior = dados_saida["registro"]
        sucesso, resultado = self.simular_saida(
            anterior.veiculo.placa, dados_saida["data_hora_saida"]
        )
        if not sucesso:
            return False, resultado

        dados_saida = resultado
        registro = dados_saida["registro"]
        if registro.data_hora_entrada != anterior.data_hora_entrada:
            return False, "A permanência mudou. Consulte a saída novamente."

        if dados_saida["valor_final"] == 0 and opcao_pagamento == "ISENTO":
            forma = "Isenção Mensalista"
        elif dados_saida["valor_final"] > 0 and opcao_pagamento in FORMAS_PAGAMENTO:
            forma = FORMAS_PAGAMENTO[opcao_pagamento]
        else:
            return False, "Forma de pagamento inválida."

        novo_id = self._pagamento_repo.proximo_id()

        pagamento = Pagamento(
            novo_id,
            registro.cliente.cpf,
            registro.cliente.nome,
            registro.cliente.tipo,
            registro.veiculo.placa,
            registro.veiculo.modelo,
            registro.veiculo.tipo,
            registro.data_hora_entrada,
            dados_saida["data_hora_saida"],
            dados_saida["horas_cobradas"],
            dados_saida["valor_original"],
            dados_saida["desconto"],
            dados_saida["valor_final"],
            forma
        )

        self._pagamento_repo.salvar(pagamento)
        self._estacionamento_repo.remover_por_placa(registro.veiculo.placa)

        return True, "Pagamento realizado e veículo liberado!"

    def consultar_pagamentos(self):
        return self._pagamento_repo.obter_todos()

    def gerar_relatorio_financeiro(self):
        pagamentos = self._pagamento_repo.obter_todos()
        relatorio = RelatorioFinanceiro(pagamentos)

        return relatorio.gerar_dados()
