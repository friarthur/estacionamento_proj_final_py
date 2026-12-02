from abc import ABC, abstractmethod


class Cliente(ABC):

    def __init__(self, id_cliente, nome, cpf):
        self._id_cliente = id_cliente
        self._nome = nome
        self._cpf = cpf

    @property
    def id_cliente(self):
        return self._id_cliente

    @property
    def nome(self):
        return self._nome

    @property
    def cpf(self):
        return self._cpf

    @property
    @abstractmethod
    def tipo(self):
        pass

    @abstractmethod
    def calcular_tarifa(self, valor_base):
        pass

    def to_dict(self):
        return {
            "id_cliente": self._id_cliente,
            "nome": self._nome,
            "cpf": self._cpf,
            "tipo": self.tipo
        }


class ClienteComum(Cliente):

    @property
    def tipo(self):
        return "Comum"

    def calcular_tarifa(self, valor_base):
        return valor_base


class ClienteVip(Cliente):

    @property
    def tipo(self):
        return "VIP"

    def calcular_tarifa(self, valor_base):
        return valor_base / 2


class ClienteMensalista(Cliente):

    @property
    def tipo(self):
        return "Mensalista"

    def calcular_tarifa(self, valor_base):
        return 0.0


MAPA_CLIENTES = {
    "Comum": ClienteComum,
    "VIP": ClienteVip,
    "Mensalista": ClienteMensalista
}


def criar_cliente_de_dict(dados):
    tipo = dados.get("tipo", "Comum")

    if tipo not in MAPA_CLIENTES:
        raise ValueError("Tipo de cliente desconhecido")

    classe = MAPA_CLIENTES[tipo]

    return classe(
        dados["id_cliente"],
        dados["nome"],
        dados["cpf"]
    )