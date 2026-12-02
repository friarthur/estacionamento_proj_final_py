from abc import ABC, abstractmethod


class Veiculo(ABC):

    def __init__(self, placa, modelo):
        self._placa = placa.strip().upper()
        self._modelo = modelo.strip()

    @property
    def placa(self):
        return self._placa

    @property
    def modelo(self):
        return self._modelo

    @property
    @abstractmethod
    def tipo(self):
        pass

    @property
    @abstractmethod
    def valor_hora(self):
        pass

    def calcular_valor_permanencia(self, horas):
        return horas * self.valor_hora

    def to_dict(self):
        return {
            "placa": self._placa,
            "modelo": self._modelo,
            "tipo": self.tipo
        }


class Carro(Veiculo):

    @property
    def tipo(self):
        return "Carro"

    @property
    def valor_hora(self):
        return 10.0


class Moto(Veiculo):

    @property
    def tipo(self):
        return "Moto"

    @property
    def valor_hora(self):
        return 5.0


MAPA_VEICULOS = {
    "Carro": Carro,
    "Moto": Moto
}


def criar_veiculo_de_dict(dados):
    tipo = dados.get("tipo", "Carro")

    if tipo not in MAPA_VEICULOS:
        raise ValueError("Tipo de veículo desconhecido")

    classe = MAPA_VEICULOS[tipo]

    return classe(
        dados["placa"],
        dados["modelo"]
    )