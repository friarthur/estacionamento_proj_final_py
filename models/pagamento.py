from datetime import datetime


class Pagamento:

    def __init__(self, id_pagamento, cpf_cliente, nome_cliente,
                 tipo_cliente, placa_veiculo, modelo_veiculo,
                 tipo_veiculo, data_hora_entrada, data_hora_saida,
                 horas_cobradas, valor_original, desconto,
                 valor_final, forma_pagamento):

        self._id_pagamento = id_pagamento
        self._cpf_cliente = cpf_cliente
        self._nome_cliente = nome_cliente
        self._tipo_cliente = tipo_cliente
        self._placa_veiculo = placa_veiculo
        self._modelo_veiculo = modelo_veiculo
        self._tipo_veiculo = tipo_veiculo
        self._data_hora_entrada = data_hora_entrada
        self._data_hora_saida = data_hora_saida
        self._horas_cobradas = horas_cobradas
        self._valor_original = valor_original
        self._desconto = desconto
        self._valor_final = valor_final
        self._forma_pagamento = forma_pagamento

    @property
    def id_pagamento(self):
        return self._id_pagamento

    @property
    def tipo_cliente(self):
        return self._tipo_cliente

    @property
    def forma_pagamento(self):
        return self._forma_pagamento

    @property
    def valor_original(self):
        return self._valor_original

    @property
    def desconto(self):
        return self._desconto

    @property
    def valor_final(self):
        return self._valor_final

    @property
    def horas_cobradas(self):
        return self._horas_cobradas

    @property
    def placa_veiculo(self):
        return self._placa_veiculo

    @property
    def nome_cliente(self):
        return self._nome_cliente

    @property
    def tipo_veiculo(self):
        return self._tipo_veiculo

    @property
    def data_hora_entrada(self):
        return self._data_hora_entrada

    @property
    def data_hora_saida(self):
        return self._data_hora_saida

    def to_dict(self):
        return {
            "id_pagamento": self._id_pagamento,
            "cpf_cliente": self._cpf_cliente,
            "nome_cliente": self._nome_cliente,
            "tipo_cliente": self._tipo_cliente,
            "placa_veiculo": self._placa_veiculo,
            "modelo_veiculo": self._modelo_veiculo,
            "tipo_veiculo": self._tipo_veiculo,
            "data_hora_entrada": self._data_hora_entrada.isoformat(),
            "data_hora_saida": self._data_hora_saida.isoformat(),
            "horas_cobradas": self._horas_cobradas,
            "valor_original": round(self._valor_original, 2),
            "desconto": round(self._desconto, 2),
            "valor_final": round(self._valor_final, 2),
            "forma_pagamento": self._forma_pagamento
        }

    @classmethod
    def from_dict(cls, dados):
        return cls(
            dados["id_pagamento"],
            dados["cpf_cliente"],
            dados["nome_cliente"],
            dados["tipo_cliente"],
            dados["placa_veiculo"],
            dados["modelo_veiculo"],
            dados["tipo_veiculo"],
            datetime.fromisoformat(dados["data_hora_entrada"]),
            datetime.fromisoformat(dados["data_hora_saida"]),
            dados["horas_cobradas"],
            float(dados["valor_original"]),
            float(dados["desconto"]),
            float(dados["valor_final"]),
            dados["forma_pagamento"]
        )
