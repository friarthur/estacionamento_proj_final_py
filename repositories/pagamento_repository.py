import json
import os
from repositories.arquivo_json import gravar_json
from models.pagamento import Pagamento


class PagamentoRepository:

    def __init__(self, arquivo_json=None):
        if arquivo_json is None:
            diretorio = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self._arquivo = os.path.join(diretorio, "data", "pagamentos.json")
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
        pagamentos = []

        try:
            with open(self._arquivo, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)

                for dado in dados:
                    pagamentos.append(Pagamento.from_dict(dado))

        except json.JSONDecodeError:
            raise RuntimeError("Arquivo JSON corrompido.")

        return pagamentos

    def salvar(self, pagamento):
        pagamentos = self.obter_todos()
        pagamentos.append(pagamento)

        dados = []

        for pagamento in pagamentos:
            dados.append(pagamento.to_dict())

        gravar_json(self._arquivo, dados)

    def proximo_id(self):
        pagamentos = self.obter_todos()
        maior_id = 0

        for pagamento in pagamentos:
            if pagamento.id_pagamento > maior_id:
                maior_id = pagamento.id_pagamento

        return maior_id + 1
