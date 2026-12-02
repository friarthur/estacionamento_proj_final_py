import json
import os
from repositories.arquivo_json import gravar_json
from models.cliente import criar_cliente_de_dict


class ClienteRepository:

    def __init__(self, arquivo_json=None):
        if arquivo_json is None:
            diretorio = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self._arquivo = os.path.join(diretorio, "data", "clientes.json")
        else:
            self._arquivo = arquivo_json

        self._garantir_arquivo()

    def _garantir_arquivo(self):
        pasta = os.path.dirname(self._arquivo)

        if pasta and not os.path.exists(pasta):
            os.makedirs(pasta)

        if not os.path.exists(self._arquivo):
            gravar_json(self._arquivo, [])

    def obter_todos(self):
        clientes = []

        try:
            with open(self._arquivo, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)

                for dado in dados:
                    clientes.append(criar_cliente_de_dict(dado))

        except json.JSONDecodeError:
            raise RuntimeError("Arquivo JSON corrompido.")

        return clientes

    def buscar_por_cpf(self, cpf):
        clientes = self.obter_todos()
        cpf = cpf.strip().replace(".", "").replace("-", "")

        for cliente in clientes:
            if cliente.cpf.replace(".", "").replace("-", "") == cpf:
                return cliente

        return None

    def salvar(self, cliente):
        clientes = self.obter_todos()
        clientes.append(cliente)

        dados = []

        for cliente in clientes:
            dados.append(cliente.to_dict())

        gravar_json(self._arquivo, dados)

    def proximo_id(self):
        clientes = self.obter_todos()
        maior_id = 0

        for cliente in clientes:
            if cliente.id_cliente > maior_id:
                maior_id = cliente.id_cliente

        return maior_id + 1
