from datetime import datetime
from models.cliente import criar_cliente_de_dict
from models.veiculo import criar_veiculo_de_dict


class RegistroEstacionamento:

    def __init__(self, cliente, veiculo, data_hora_entrada):
        self._cliente = cliente
        self._veiculo = veiculo
        self._data_hora_entrada = data_hora_entrada

    @property
    def cliente(self):
        return self._cliente

    @property
    def veiculo(self):
        return self._veiculo

    @property
    def data_hora_entrada(self):
        return self._data_hora_entrada

    def to_dict(self):
        return {
            "cliente": self._cliente.to_dict(),
            "veiculo": self._veiculo.to_dict(),
            "data_hora_entrada": self._data_hora_entrada.isoformat()
        }

    @classmethod
    def from_dict(cls, dados):
        cliente = criar_cliente_de_dict(dados["cliente"])
        veiculo = criar_veiculo_de_dict(dados["veiculo"])
        entrada = datetime.fromisoformat(dados["data_hora_entrada"])

        return cls(cliente, veiculo, entrada)