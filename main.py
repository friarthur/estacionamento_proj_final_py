from repositories.cliente_repository import ClienteRepository
from repositories.estacionamento_repository import EstacionamentoRepository
from repositories.pagamento_repository import PagamentoRepository
from controllers.estacionamento_controller import EstacionamentoController
from views.terminal_view import TerminalView


def main():
    cliente_repo = ClienteRepository()
    estacionamento_repo = EstacionamentoRepository()
    pagamento_repo = PagamentoRepository()

    controller = EstacionamentoController(
        cliente_repo,
        estacionamento_repo,
        pagamento_repo
    )

    view = TerminalView()

    while True:
        try:
            opcao = view.exibir_menu()

            if opcao == "1":
                nome, cpf, tipo = view.coletar_dados_cliente()
                sucesso, mensagem = controller.cadastrar_cliente(nome, cpf, tipo)

                if sucesso:
                    view.mensagem_sucesso(mensagem)
                else:
                    view.mensagem_erro(mensagem)

            elif opcao == "2":
                clientes = controller.listar_clientes()
                view.exibir_clientes(clientes)

            elif opcao == "3":
                cpf, placa, modelo, tipo = view.coletar_dados_entrada()

                sucesso, mensagem = controller.registrar_entrada(
                    cpf, placa, modelo, tipo
                )

                if sucesso:
                    view.mensagem_sucesso(mensagem)
                else:
                    view.mensagem_erro(mensagem)

            elif opcao == "4":
                placa = view.coletar_placa_saida()
                sucesso, resultado = controller.simular_saida(placa)

                if not sucesso:
                    view.mensagem_erro(resultado)
                    continue

                pagamento = view.exibir_resumo_saida(resultado)

                if pagamento == "0":
                    view.mensagem_aviso("Operação cancelada.")
                    continue

                sucesso, mensagem = controller.confirmar_saida_e_pagamento(
                    resultado, pagamento
                )

                if sucesso:
                    view.mensagem_sucesso(mensagem)
                else:
                    view.mensagem_erro(mensagem)

            elif opcao == "5":
                estacionados = controller.listar_estacionados()
                view.exibir_estacionados(estacionados)

            elif opcao == "6":
                pagamentos = controller.consultar_pagamentos()
                view.exibir_pagamentos(pagamentos)

            elif opcao == "7":
                relatorio = controller.gerar_relatorio_financeiro()
                view.exibir_relatorio_financeiro(relatorio)

            elif opcao == "0":
                print("Encerrando o sistema...")
                break

            else:
                view.mensagem_aviso("Opção inválida.")

        except (KeyboardInterrupt, EOFError):
            print("\nSistema encerrado.")
            break

        except Exception as erro:
            view.mensagem_erro(str(erro))


if __name__ == "__main__":
    main()
