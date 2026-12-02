import json
import os
from repositories.arquivo_json import gravar_json
from models.registro_estacionamento import RegistroEstacionamento


class EstacionamentoRepository:

    def __init__(self, arquivo_json=None):
        if arquivo_json is None:
            diretorio = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self._arquivo = os.path.join(diretorio, "data", "estacionados.json")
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
        registros = []

        try:
            with open(self._arquivo, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)

                for dado in dados:
                    registros.append(RegistroEstacionamento.from_dict(dado))

        except json.JSONDecodeError:
            raise RuntimeError("Arquivo JSON corrompido.")

        return registros

    def buscar_por_placa(self, placa):
        placa = placa.strip().upper()
        registros = self.obter_todos()

        for registro in registros:
            if registro.veiculo.placa == placa:
                return registro

        return None

    def salvar(self, registro):
        registros = self.obter_todos()
        registros.append(registro)

        self._gravar(registros)

    def remover_por_placa(self, placa):
        registros = self.obter_todos()
        placa = placa.strip().upper()
        novos = []

        for registro in registros:
            if registro.veiculo.placa != placa:
                novos.append(registro)

        if len(novos) != len(registros):
            self._gravar(novos)
            return True

        return False

    def _gravar(self, registros):
        dados = []

        for registro in registros:
            dados.append(registro.to_dict())

        gravar_json(self._arquivo, dados)
