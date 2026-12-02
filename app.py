from pathlib import Path
from secrets import token_hex

from flask import Flask

from controllers.estacionamento_controller import EstacionamentoController
from repositories.cliente_repository import ClienteRepository
from repositories.estacionamento_repository import EstacionamentoRepository
from repositories.pagamento_repository import PagamentoRepository
from views.web_view import paginas


def criar_app(pasta_dados=None):
    app = Flask(__name__)
    app.secret_key = token_hex(32)

    if pasta_dados is None:
        pasta_dados = Path(__file__).resolve().parent / "data"
    else:
        pasta_dados = Path(pasta_dados)

    app.config["CONTROLLER"] = EstacionamentoController(
        ClienteRepository(pasta_dados / "clientes.json"),
        EstacionamentoRepository(pasta_dados / "estacionados.json"),
        PagamentoRepository(pasta_dados / "pagamentos.json")
    )
    app.register_blueprint(paginas)
    return app


if __name__ == "__main__":
    criar_app().run(threaded=False)
