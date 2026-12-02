# Relatório final de entrega

O projeto original tinha um menu de terminal, dois modelos abstratos, subclasses de clientes e veículos, três repositories JSON, um controller e um relatório financeiro. A inspeção dos imports, dos arquivos e da documentação encontrou somente a implementação de terminal. Flask foi adotado para a interface web, com HTML5, CSS3 e JavaScript puro.

## Auditoria dos requisitos

| Requisito | Arquivo responsável | Classe ou método | Situação |
|---|---|---|---|
| Arquitetura Model, View, Controller e Repository | `models/`, `views/`, `controllers/`, `repositories/` | Entidades, views web e terminal, `EstacionamentoController` e repositories | Implementado |
| Cliente abstrato, encapsulamento, herança e subclasses concretas | `models/cliente.py` | `Cliente`, `ClienteComum`, `ClienteVip`, `ClienteMensalista` | Implementado |
| Cadastro dos três tipos, campos obrigatórios e CPF único | `controllers/estacionamento_controller.py`, `repositories/cliente_repository.py` | `cadastrar_cliente`, `buscar_por_cpf` | Corrigido |
| Listagem e busca por CPF | `controllers/estacionamento_controller.py`, `views/web_view.py`, `templates/clientes.html` | `listar_clientes`, `buscar_cliente`, `clientes` | Implementado |
| Reconstrução dos clientes e veículos no JSON | `models/cliente.py`, `models/veiculo.py`, `models/registro_estacionamento.py` | `criar_cliente_de_dict`, `criar_veiculo_de_dict`, `RegistroEstacionamento.from_dict` | Implementado |
| Entrada, associação ao CPF, registro de horário e bloqueio de placa repetida | `controllers/estacionamento_controller.py`, `templates/entrada.html` | `registrar_entrada` | Implementado |
| Consulta do pátio com acesso à saída por placa | `views/web_view.py`, `templates/tabela_estacionados.html`, `repositories/estacionamento_repository.py` | `estacionados`, `buscar_por_placa` | Implementado |
| Saída com dados, permanência, horas cobradas e valores | `controllers/estacionamento_controller.py`, `templates/saida.html` | `simular_saida`, `calcular_permanencia_horas` | Implementado |
| Tarifas de carro e moto, integral, VIP e isenção | `models/veiculo.py`, `models/cliente.py`, `tests/test_sistema.py` | `calcular_valor_permanencia`, `calcular_tarifa`, `test_regras_tarifas_clientes_e_veiculos` | Implementado |
| Confirmação, cancelamento e meios de pagamento simulados | `views/web_view.py`, `views/terminal_view.py`, `controllers/estacionamento_controller.py` | `confirmar_saida`, `exibir_resumo_saida`, `confirmar_saida_e_pagamento` | Corrigido |
| Pagamento persistido antes de liberar, prevenção de duplicatas e recuperação após falha | `controllers/estacionamento_controller.py`, `repositories/arquivo_json.py` | `confirmar_saida_e_pagamento`, `_remover_se_pago`, `gravar_json` | Corrigido |
| Histórico com cliente, veículo, horários e cobrança | `models/pagamento.py`, `templates/pagamentos.html` | `Pagamento.to_dict`, `Pagamento.from_dict`, `pagamentos` em `views/web_view.py` | Implementado |
| Relatório com totais e agrupamentos por cliente e forma | `models/relatorio_financeiro.py`, `templates/relatorio.html` | `RelatorioFinanceiro.gerar_dados` | Implementado |
| Dashboard com indicadores reais, atalhos e lista do pátio | `views/web_view.py`, `templates/index.html` | `inicio` | Implementado |
| Interface responsiva, menu lateral, formulários GET e POST e JavaScript de interface | `templates/base.html`, `static/css/style.css`, `static/js/script.js` | Navegação compartilhada e `ajustarMenu` | Implementado |
| Menu de terminal e tratamento de opção inválida | `main.py`, `views/terminal_view.py` | `main`, `TerminalView.exibir_menu` | Implementado |
| SRP e OCP no cálculo e no relatório | `models/cliente.py`, `models/relatorio_financeiro.py`, `controllers/estacionamento_controller.py` | `calcular_tarifa`, `gerar_dados`, `simular_saida`, `MAPA_CLIENTES`, `TIPOS_CLIENTE` | Implementado |
| Testes isolados em Linux e reabertura dos arquivos por nova instância da aplicação | `tests/test_sistema.py`, `tests/test_web.py` | `TestSistemaEstacionamento`, `TestInterfaceWeb` | Implementado |
| Conferência visual em navegador | `templates/`, `static/` | Renderização no Firefox ou Chrome | Pendente |
| Documentação acadêmica, execução e roteiro web de 8 minutos | `README.md`, `ROTEIRO_VIDEO.md` | Instruções de instalação, apresentação e demonstração com JSON temporário | Implementado |

## Verificação

No Linux, com Python 3.14.10 e Flask 3.1.3, `python3 -B -m unittest discover -v` executou **15 testes**, todos aprovados. Foram 10 testes de backend e 5 de integração web. O fluxo web verificou três séries de cadastro, entrada, consulta e pagamento com saída exata três horas depois da entrada. Os valores finais foram R$ 30,00, R$ 15,00 e R$ 0,00. O relatório resultante somou R$ 90,00 de bruto, R$ 45,00 de descontos e R$ 45,00 de arrecadação.

O menu de terminal foi executado, incluindo opção inválida, consultas e encerramento. Os arquivos reais foram comparados por SHA-256 com a leitura inicial e permaneceram iguais. A tentativa de abrir uma porta local foi bloqueada pelo ambiente, e Firefox e Chrome falharam ao iniciar em modo headless. As requisições e a renderização HTML foram verificadas com o cliente de testes do Flask.

## Alterações

**Arquivos modificados**

- `main.py`, `controllers/estacionamento_controller.py`, `models/pagamento.py` e `views/terminal_view.py`
- `repositories/cliente_repository.py`, `repositories/estacionamento_repository.py` e `repositories/pagamento_repository.py`
- `tests/test_sistema.py`, `README.md` e `ROTEIRO_VIDEO.md`

**Arquivos criados**

- `app.py`, `requirements.txt`, `views/web_view.py`, `repositories/arquivo_json.py`, `tests/test_web.py` e `RELATORIO_FINAL.md`
- `templates/base.html`, `templates/index.html`, `templates/clientes.html`, `templates/entrada.html`, `templates/saida.html`, `templates/estacionados.html`, `templates/tabela_estacionados.html`, `templates/pagamentos.html` e `templates/relatorio.html`
- `static/css/style.css` e `static/js/script.js`

**Funcionalidades preservadas.** Menu de terminal, hierarquias de clientes e veículos, tarifas por hora iniciada, PIX, dinheiro, cartão, isenção, registros JSON e classe de relatório financeiro.

**Problemas corrigidos.** CPF com pontuação podia duplicar o cadastro. O terminal teve tipagens e docstring removidas e ganhou cancelamento explícito. Uma falha após gravar o pagamento podia permitir nova cobrança. A gravação direta podia deixar JSON incompleto. Na suíte inicial, quatro de cinco testes falharam por expectativas de mensagem e simulações de tempo ligeiramente acima do limite de cobrança. Os testes passaram a usar o horário exato associado à entrada.

**Limitações.** O servidor é local e usa uma instância por diretório de dados. Ao usar o mesmo JSON para terminal e web, execute as interfaces em momentos diferentes. Os pagamentos são simulados e o CPF é verificado para preenchimento e duplicidade. O resumo web mantém o horário da consulta para confirmar a mesma cobrança apresentada.

Para iniciar a interface web após instalar as dependências no ambiente virtual, use `python app.py` e abra `http://127.0.0.1:5000`. Para executar o terminal, use `python3 main.py`.
