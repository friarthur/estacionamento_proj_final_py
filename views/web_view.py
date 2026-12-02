from datetime import datetime
from secrets import token_hex

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from controllers.estacionamento_controller import FORMAS_PAGAMENTO, TIPOS_CLIENTE


paginas = Blueprint("paginas", __name__)


def controller():
    return current_app.config["CONTROLLER"]


def avisar(sucesso, mensagem):
    flash(mensagem, "sucesso" if sucesso else "erro")


@paginas.app_template_filter("reais")
def formatar_reais(valor):
    numeros = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {numeros}"


@paginas.app_template_filter("data")
def formatar_data(data):
    return data.strftime("%d/%m/%Y às %H:%M:%S")


@paginas.app_template_filter("duracao")
def formatar_duracao(intervalo):
    minutos = int(intervalo.total_seconds()) // 60
    horas, minutos = divmod(minutos, 60)
    return f"{horas}h {minutos:02d}min"


@paginas.get("/")
def inicio():
    return render_template(
        "index.html", clientes=controller().listar_clientes(),
        registros=controller().listar_estacionados(),
        relatorio=controller().gerar_relatorio_financeiro()
    )


@paginas.route("/clientes", methods=["GET", "POST"])
def clientes():
    if request.method == "POST":
        sucesso, mensagem = controller().cadastrar_cliente(
            request.form.get("nome", ""), request.form.get("cpf", ""),
            request.form.get("tipo", "")
        )
        avisar(sucesso, mensagem)
        if sucesso:
            return redirect(url_for(".clientes"))
        return render_template(
            "clientes.html", clientes=controller().listar_clientes(),
            tipos=TIPOS_CLIENTE, dados=request.form, cpf=""
        ), 400

    cpf = request.args.get("cpf", "").strip()
    if cpf:
        cliente = controller().buscar_cliente(cpf)
        lista = [cliente] if cliente else []
    else:
        lista = controller().listar_clientes()
    return render_template("clientes.html", clientes=lista, tipos=TIPOS_CLIENTE, dados={}, cpf=cpf)


@paginas.route("/entrada", methods=["GET", "POST"])
def entrada():
    if request.method == "POST":
        sucesso, mensagem = controller().registrar_entrada(
            request.form.get("cpf", ""), request.form.get("placa", ""),
            request.form.get("modelo", ""), request.form.get("tipo", "")
        )
        avisar(sucesso, mensagem)
        if sucesso:
            return redirect(url_for(".estacionados"))
        return render_template("entrada.html", dados=request.form), 400
    return render_template("entrada.html", dados={})


@paginas.get("/estacionados")
def estacionados():
    return render_template("estacionados.html", registros=controller().listar_estacionados())


@paginas.get("/saida")
def saida():
    placa = request.args.get("placa", "").strip()
    dados = None
    codigo = None
    session.pop("saida", None)
    if placa:
        sucesso, resultado = controller().simular_saida(placa)
        if sucesso:
            dados = resultado
            registro = dados["registro"]
            codigo = token_hex(16)
            session["saida"] = {
                "codigo": codigo, "placa": registro.veiculo.placa,
                "entrada": registro.data_hora_entrada.isoformat(),
                "saida": dados["data_hora_saida"].isoformat()
            }
        else:
            avisar(False, resultado)

    return render_template(
        "saida.html", placa=placa, dados=dados,
        formas=FORMAS_PAGAMENTO, codigo=codigo
    )


@paginas.post("/saida")
def confirmar_saida():
    consulta = session.get("saida")
    if not consulta or consulta["codigo"] != request.form.get("codigo"):
        avisar(False, "Resumo expirado. Consulte a saída novamente.")
        return redirect(url_for(".saida"))

    acao = request.form.get("acao")
    if acao not in ("confirmar", "cancelar"):
        avisar(False, "Operação inválida.")
        return redirect(url_for(".saida", placa=consulta["placa"]))

    session.pop("saida")
    if acao == "cancelar":
        flash("Operação cancelada. O veículo permanece estacionado.", "aviso")
        return redirect(url_for(".estacionados"))

    sucesso, dados = controller().simular_saida(
        consulta["placa"], datetime.fromisoformat(consulta["saida"])
    )
    if not sucesso:
        avisar(False, dados)
        return redirect(url_for(".estacionados"))

    if dados["registro"].data_hora_entrada.isoformat() != consulta["entrada"]:
        avisar(False, "A permanência mudou. Consulte a saída novamente.")
        return redirect(url_for(".saida"))

    sucesso, mensagem = controller().confirmar_saida_e_pagamento(
        dados, request.form.get("forma", "")
    )
    avisar(sucesso, mensagem)
    if sucesso:
        return redirect(url_for(".estacionados"))
    return redirect(url_for(".saida", placa=consulta["placa"]))


@paginas.get("/pagamentos")
def pagamentos():
    return render_template("pagamentos.html", pagamentos=controller().consultar_pagamentos())


@paginas.get("/relatorio")
def relatorio():
    return render_template("relatorio.html", relatorio=controller().gerar_relatorio_financeiro())
