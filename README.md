# Sistema de estacionamento

Trabalho acadêmico de Análise e Desenvolvimento de Sistemas para praticar programação orientada a objetos, separação em camadas e os princípios SRP e OCP. O mesmo backend atende à interface web e ao menu de terminal.

O sistema cadastra clientes comuns, VIP e mensalistas, permite buscar clientes por CPF na web, registra entradas e saídas por placa e guarda os pagamentos simulados em JSON. A página inicial acompanha os veículos no pátio e os totais de atendimento. O relatório financeiro é a contribuição adicional do trabalho.

## Tecnologias e execução no Linux

A interface web usa Flask, templates Jinja, HTML5, CSS3 e JavaScript puro. Os formulários usam GET e POST, com páginas renderizadas no servidor. O backend usa Python e arquivos JSON. A versão validada neste ambiente foi Python 3.14.10 com Flask 3.1.3.

Na raiz do projeto, crie um ambiente virtual e instale as dependências nele.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Abra [http://127.0.0.1:5000](http://127.0.0.1:5000) no navegador. Para usar o menu de terminal ou rodar a suíte de testes, use os comandos abaixo separadamente. O terminal também pode ser executado com o Python do sistema.

```bash
python3 main.py
python -m unittest discover -v
```

Os testes usam diretórios temporários. Para executar apenas a suíte do backend, use `python3 -m unittest tests.test_sistema -v`.

## Estrutura

| Caminho | Responsabilidade |
|---|---|
| `app.py` e `main.py` | Inicialização da aplicação web e do terminal, respectivamente |
| `models/` | Entidades, tarifas e consolidação financeira |
| `controllers/` | Coordenação de cadastros, entradas, saídas, pagamentos e consultas |
| `repositories/` | Leitura, reconstrução dos objetos e gravação dos arquivos JSON |
| `views/` | Rotas web e interação pelo terminal |
| `templates/` e `static/` | Páginas HTML, estilos e interações visuais |
| `data/` | Clientes, veículos estacionados e pagamentos |
| `tests/` | Testes do backend e integração das rotas web |

## Cobrança e persistência

O carro custa R$ 10,00 por hora e a moto R$ 5,00 por hora. A cobrança considera cada hora iniciada, com mínimo de uma hora. Para um carro por três horas, o cliente comum paga R$ 30,00, o VIP paga R$ 15,00 e o mensalista tem isenção. As formas simuladas são PIX, dinheiro e cartão. A isenção também gera um registro.

O controller grava o pagamento antes de retirar o veículo do pátio. Se houver interrupção após essa gravação, a próxima consulta ao pátio ou à placa identifica a permanência já paga pela placa e pelo horário de entrada e conclui a retirada. A gravação substitui o arquivo JSON apenas depois de gerar o conteúdo completo em um arquivo temporário da mesma pasta.

## POO e SOLID

- **Encapsulamento.** As entidades guardam dados em atributos protegidos, como `_cpf` em `Cliente`, e expõem propriedades como `cpf`.
- **Herança.** `ClienteComum`, `ClienteVip` e `ClienteMensalista` herdam de `Cliente`. `Carro` e `Moto` herdam de `Veiculo`.
- **Abstração.** `Cliente` e `Veiculo` definem contratos com `ABC` e `abstractmethod`.
- **Polimorfismo.** O controller chama `cliente.calcular_tarifa(valor_original)`. Cada subclasse aplica sua regra. A tarifa por hora do veículo é obtida pela propriedade `valor_hora`.
- **SRP.** A view recebe os dados, o controller coordena a operação, os repositories cuidam dos arquivos e `RelatorioFinanceiro` consolida os pagamentos.
- **OCP.** Uma nova categoria pode implementar `calcular_tarifa` em uma subclasse e ser registrada em `MAPA_CLIENTES` e `TIPOS_CLIENTE`. O cálculo central e as outras subclasses permanecem iguais. O menu do terminal tem uma lista textual que precisa refletir novas opções.

## Relatório financeiro

`RelatorioFinanceiro.gerar_dados()` consolida o histórico JSON. A página mostra a quantidade de operações, o bruto, os descontos, a arrecadação efetiva e as somas por categoria e por forma de pagamento. Uma isenção conta como atendimento e contribui com zero para a arrecadação.

## Limitações

O sistema é local e funciona com uma única instância por conjunto de arquivos. Use o terminal e o servidor web em momentos diferentes ao trabalhar com o mesmo diretório `data/`. O servidor de desenvolvimento do Flask é usado na demonstração local. Os pagamentos são simulados e o CPF é conferido para preenchimento e duplicidade, aceitando busca com ou sem pontuação. A consulta de saída na web congela o horário exibido até a confirmação ou uma nova consulta.
