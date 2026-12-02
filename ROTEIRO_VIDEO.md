# Roteiro de apresentação

**Duração prevista de 8 minutos.** A demonstração é feita no navegador com arquivos JSON descartáveis.

## Preparação antes de gravar

Ative o ambiente virtual do README. Na raiz do projeto, inicie o Flask com um diretório temporário vazio.

```bash
export ESTACIONAMENTO_DEMO=$(mktemp -d /tmp/estacionamento-demo.XXXXXX)
printf '%s\n' "$ESTACIONAMENTO_DEMO"
python -c 'import os; from app import criar_app; criar_app(os.environ["ESTACIONAMENTO_DEMO"]).run(threaded=False)'
```

Abra `http://127.0.0.1:5000`. Anote o caminho impresso para usá-lo no segundo terminal. A gravação começa com o dashboard vazio.

## Sequência da gravação

| Tempo | O que mostrar | Arquivo ou método |
|---|---|---|
| 0:00–0:40 | Apresente o objetivo acadêmico e os quatro indicadores do dashboard. Mostre os atalhos do menu. | `templates/index.html`, `views/web_view.py` → `inicio` |
| 0:40–1:35 | Cadastre três clientes fictícios, um Comum, um VIP e um Mensalista, com CPFs diferentes. Mostre a listagem e faça uma busca por CPF. | `templates/clientes.html`, `EstacionamentoController.cadastrar_cliente` e `buscar_cliente` |
| 1:35–2:25 | Registre um carro para cada CPF com as placas DEMO001, DEMO002 e DEMO003. Mostre o pátio e o horário de entrada gerado pelo backend. Aplique o ajuste de demonstração abaixo antes de abrir as saídas. | `templates/entrada.html`, `templates/tabela_estacionados.html`, `EstacionamentoController.registrar_entrada` |
| 2:25–3:50 | Consulte as três placas. Mostre as três horas cobradas e compare os totais. No primeiro carro, clique em Cancelar, confirme que o veículo permanece no pátio e consulte novamente. Conclua as saídas com PIX, cartão e isenção, respectivamente. | `templates/saida.html`, `EstacionamentoController.simular_saida`, `confirmar_saida_e_pagamento` |
| 3:50–4:35 | Mostre o histórico e o relatório. Confira 3 operações, R$ 90,00 de bruto, R$ 45,00 de descontos e R$ 45,00 arrecadados. Aponte as tabelas por categoria e por forma. | `templates/pagamentos.html`, `templates/relatorio.html`, `models/relatorio_financeiro.py` → `RelatorioFinanceiro.gerar_dados` |
| 4:35–5:40 | Abra as classes abstratas. Mostre `_cpf` e a propriedade `cpf` para encapsulamento, as subclasses para herança e os métodos abstratos para abstração. | `models/cliente.py` → `Cliente`, `ClienteComum`, `ClienteVip`, `ClienteMensalista`. `models/veiculo.py` → `Veiculo`, `Carro`, `Moto` |
| 5:40–6:30 | Mostre a chamada a `calcular_tarifa` e as três implementações. Explique o OCP com a inclusão hipotética de uma subclasse e seu registro nos mapas. | `controllers/estacionamento_controller.py` → `simular_saida`, `TIPOS_CLIENTE`. `models/cliente.py` → `calcular_tarifa`, `MAPA_CLIENTES` |
| 6:30–7:35 | Use a entrada para traçar o caminho do formulário POST até o controller e a gravação JSON. Abra o histórico temporário. Explique SRP usando as rotas, o controller, o repository e a classe do relatório. | `templates/entrada.html`, `views/web_view.py` → `entrada`, `repositories/estacionamento_repository.py` → `salvar`, `data/pagamentos.json` no projeto e `pagamentos.json` no diretório temporário da demonstração |
| 7:35–8:00 | Conclua pela decisão arquitetural principal. Cada categoria guarda a própria regra de cobrança em sua classe concreta. A mesma chamada polimórfica atende o terminal e a web e evita condicionais de desconto no controller. | `models/cliente.py` → `calcular_tarifa`. `EstacionamentoController.simular_saida` |

## Simular três horas cobradas

Depois de registrar os três carros, abra um segundo terminal na raiz do projeto, ative o ambiente virtual e use o caminho temporário impresso na preparação. Faça o ajuste imediatamente antes de mostrar as saídas. O recuo de 2h53 deixa uma margem de sete minutos para gravar. O sistema cobra três horas porque a terceira já começou. A suíte de testes também valida três horas exatas.

```bash
export ESTACIONAMENTO_DEMO=/tmp/estacionamento-demo.SUBSTITUA
python - <<'PY'
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from repositories.arquivo_json import gravar_json

pasta = Path(os.environ["ESTACIONAMENTO_DEMO"]).resolve()
if pasta.parent != Path("/tmp") or not pasta.name.startswith("estacionamento-demo."):
    raise SystemExit("Use o diretório temporário criado para a demonstração.")

arquivo = pasta / "estacionados.json"
registros = json.loads(arquivo.read_text(encoding="utf-8"))
entrada = datetime.now() - timedelta(hours=2, minutes=53)
for registro in registros:
    if registro["veiculo"]["placa"] in ("DEMO001", "DEMO002", "DEMO003"):
        registro["data_hora_entrada"] = entrada.isoformat()
gravar_json(arquivo, registros)
PY
```

| Placa | Cliente | Valor original | Desconto | Valor final |
|---|---|---:|---:|---:|
| DEMO001 | Comum | R$ 30,00 | R$ 0,00 | R$ 30,00 |
| DEMO002 | VIP | R$ 30,00 | R$ 15,00 | R$ 15,00 |
| DEMO003 | Mensalista | R$ 30,00 | R$ 30,00 | R$ 0,00 |

Encerre o servidor de demonstração com Ctrl+C.
