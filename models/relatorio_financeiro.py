class RelatorioFinanceiro:

    def __init__(self, pagamentos):
        self._pagamentos = pagamentos

    def gerar_dados(self):
        total_operacoes = len(self._pagamentos)
        total_bruto = 0
        total_descontos = 0
        total_arrecadado = 0

        atendimentos_por_tipo = {}
        arrecadacao_por_tipo = {}
        arrecadacao_por_forma = {}

        for pagamento in self._pagamentos:
            total_bruto += pagamento.valor_original
            total_descontos += pagamento.desconto
            total_arrecadado += pagamento.valor_final

            tipo = pagamento.tipo_cliente
            forma = pagamento.forma_pagamento

            if tipo not in atendimentos_por_tipo:
                atendimentos_por_tipo[tipo] = 0
                arrecadacao_por_tipo[tipo] = 0

            if forma not in arrecadacao_por_forma:
                arrecadacao_por_forma[forma] = 0

            atendimentos_por_tipo[tipo] += 1
            arrecadacao_por_tipo[tipo] += pagamento.valor_final
            arrecadacao_por_forma[forma] += pagamento.valor_final

        for tipo in arrecadacao_por_tipo:
            arrecadacao_por_tipo[tipo] = round(arrecadacao_por_tipo[tipo], 2)

        for forma in arrecadacao_por_forma:
            arrecadacao_por_forma[forma] = round(arrecadacao_por_forma[forma], 2)

        return {
            "total_operacoes": total_operacoes,
            "total_bruto": round(total_bruto, 2),
            "total_descontos": round(total_descontos, 2),
            "total_arrecadado": round(total_arrecadado, 2),
            "atendimentos_por_tipo": atendimentos_por_tipo,
            "arrecadacao_por_tipo": arrecadacao_por_tipo,
            "arrecadacao_por_forma": arrecadacao_por_forma
        }