class TerminalView:

    @staticmethod
    def exibir_menu():
        print("\n" + "=" * 50)
        print("    SISTEMA DE ESTACIONAMENTO AUTÔNOMO (ADS)   ")
        print("=" * 50)
        print("[1] Cadastrar cliente")
        print("[2] Listar clientes")
        print("[3] Registrar entrada de veículo")
        print("[4] Registrar saída de veículo")
        print("[5] Listar veículos estacionados")
        print("[6] Consultar histórico de pagamentos")
        print("[7] Relatório financeiro")
        print("[0] Sair")
        print("-" * 50)
        return input("Escolha uma opção: ").strip()

    @staticmethod
    def mensagem_sucesso(msg):
        print(f"\n[SUCESSO] {msg}")

    @staticmethod
    def mensagem_erro(msg):
        print(f"\n[ERRO] {msg}")

    @staticmethod
    def mensagem_aviso(msg):
        print(f"\n[AVISO] {msg}")

    @staticmethod
    def coletar_dados_cliente():
        print("\n--- CADASTRO DE CLIENTE ---")
        nome = input("Nome completo: ")
        cpf = input("CPF (somente números ou formatado): ")
        print("Tipo de Cliente:")
        print(" [1] Comum (Sem desconto)")
        print(" [2] VIP (50% de desconto)")
        print(" [3] Mensalista (Isenção)")
        tipo = input("Selecione o tipo: ").strip()
        return nome, cpf, tipo

    @staticmethod
    def exibir_clientes(clientes):
        print("\n" + "-" * 60)
        print(f"{'ID':<5} | {'NOME':<25} | {'CPF':<15} | {'TIPO':<10}")
        print("-" * 60)
        if not clientes:
            print("Nenhum cliente cadastrado no momento.")
        else:
            for c in clientes:
                print(f"{c.id_cliente:<5} | {c.nome:<25} | {c.cpf:<15} | {c.tipo:<10}")
        print("-" * 60)

    @staticmethod
    def coletar_dados_entrada():
        print("\n--- REGISTRO DE ENTRADA ---")
        cpf = input("CPF do cliente cadastrado: ")
        placa = input("Placa do veículo: ")
        modelo = input("Modelo do veículo: ")
        print("Tipo do veículo:")
        print(" [1] Carro (R$ 10,00/h)")
        print(" [2] Moto  (R$ 5,00/h)")
        tipo = input("Selecione o tipo: ").strip()
        return cpf, placa, modelo, tipo

    @staticmethod
    def exibir_estacionados(estacionados):
        print("\n" + "-" * 75)
        print(f"{'PLACA':<10} | {'MODELO':<15} | {'TIPO':<8} | {'CLIENTE':<20} | {'ENTRADA':<16}")
        print("-" * 75)
        if not estacionados:
            print("Pátio vazio. Nenhum veículo estacionado.")
        else:
            for r in estacionados:
                hora = r.data_hora_entrada.strftime("%d/%m %H:%M")
                print(f"{r.veiculo.placa:<10} | {r.veiculo.modelo:<15} | {r.veiculo.tipo:<8} | {r.cliente.nome[:18]:<20} | {hora:<16}")
        print("-" * 75)

    @staticmethod
    def coletar_placa_saida():
        print("\n--- REGISTRO DE SAÍDA ---")
        return input("Informe a placa do veículo: ").strip()

    @staticmethod
    def exibir_resumo_saida(dados):
        reg = dados["registro"]
        print("\n" + "=" * 45)
        print("          RESUMO DA PERMANÊNCIA          ")
        print("=" * 45)
        print(f"Cliente        : {reg.cliente.nome} ({reg.cliente.tipo})")
        print(f"CPF            : {reg.cliente.cpf}")
        print(f"Veículo        : {reg.veiculo.modelo} - Placa: {reg.veiculo.placa} ({reg.veiculo.tipo})")
        print(f"Entrada        : {reg.data_hora_entrada.strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"Saída          : {dados['data_hora_saida'].strftime('%d/%m/%Y %H:%M:%S')}")
        print(f"Horas Cobradas : {dados['horas_cobradas']}h (por hora iniciada)")
        print("-" * 45)
        print(f"Valor Original : R$ {dados['valor_original']:.2f}")
        print(f"Desconto       : R$ {dados['desconto']:.2f}")
        print(f"VALOR FINAL    : R$ {dados['valor_final']:.2f}")
        print("=" * 45)

        if dados['valor_final'] == 0.0:
            print(" [1] Confirmar isenção")
            print(" [0] Cancelar")
            opcao = input("Selecione uma opção: ").strip()
            if opcao == "1":
                return "ISENTO"
            return opcao

        print("Forma de Pagamento:")
        print(" [1] PIX")
        print(" [2] Dinheiro")
        print(" [3] Cartão")
        print(" [0] Cancelar")
        return input("Selecione a forma de pagamento: ").strip()

    @staticmethod
    def exibir_pagamentos(pagamentos):
        print("\n" + "-" * 85)
        print(f"{'ID':<4} | {'PLACA':<9} | {'CLIENTE':<18} | {'HORAS':<5} | {'ORIGINAL':<9} | {'FINAL':<9} | {'FORMA':<15}")
        print("-" * 85)
        if not pagamentos:
            print("Nenhum histórico de pagamento registrado.")
        else:
            for p in pagamentos:
                print(f"{p.id_pagamento:<4} | {p.placa_veiculo:<9} | {p.tipo_cliente:<18} | {p.horas_cobradas:<5}h | R${p.valor_original:<7.2f} | R${p.valor_final:<7.2f} | {p.forma_pagamento:<15}")
        print("-" * 85)

    @staticmethod
    def exibir_relatorio_financeiro(rel):
        print("\n" + "=" * 55)
        print("           RELATÓRIO FINANCEIRO CONSOLIDADO       ")
        print("=" * 55)
        print(f"Total de Operações Concluídas : {rel['total_operacoes']}")
        print(f"Valor Bruto das Tarifas       : R$ {rel['total_bruto']:.2f}")
        print(f"Total de Descontos Concedidos : R$ {rel['total_descontos']:.2f}")
        print(f"Valor Efetivamente Arrecadado : R$ {rel['total_arrecadado']:.2f}")
        print("-" * 55)
        print("Atendimentos por Categoria de Cliente:")
        for tipo, qtd in rel["atendimentos_por_tipo"].items():
            print(f" - {tipo:<12}: {qtd} atendimentos")
        print("-" * 55)
        print("Arrecadação Líquida por Categoria de Cliente:")
        for tipo, valor in rel["arrecadacao_por_tipo"].items():
            print(f" - {tipo:<12}: R$ {valor:.2f}")
        print("-" * 55)
        print("Arrecadação por Forma de Pagamento:")
        for forma, valor in rel["arrecadacao_por_forma"].items():
            print(f" - {forma:<18}: R$ {valor:.2f}")
        print("=" * 55)
