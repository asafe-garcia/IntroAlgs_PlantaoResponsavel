# Plantão Responsável

Projeto final da disciplina de Introdução a Algoritmos/Programação (PUC Minas), desenvolvido com Python e Pygame a partir do [template da disciplina](https://github.com/ICEI-PUC-Minas-PPL-CDIA/IntroAlgs_pygame_template).

**Tema:** Inteligência Artificial no Cotidiano: Aplicações e Uso Responsável. O foco é a **revisão humana das sugestões da IA**, porque uma confiança alta não garante que a sugestão está certa.

## Integrantes do grupo

- Asafe Rodrigues Garcia
- Caio Silveira Figueiredo
- Erick Gabriel Chiaradia Kalil e Silva
- Matheus Wike Carvalho

## Descrição do jogo

Plantão Responsável é um jogo em que o jogador controla um revisor que supervisiona as sugestões de uma IA usada em uma escola ou em uma clínica. No início, o jogador escolhe o ambiente, e cada um tem seu próprio fundo e seus próprios cartões. Cartões com sugestões da IA caem do alto da tela, cada um com um texto curto e um nível de confiança. Alguns cartões estão corretos e outros contêm erros, vieses ou exageram na confiança. O jogador ganha pontos ao tomar a decisão certa e perde vidas ao aprovar sugestões erradas. A partida termina quando as vidas acabam ou quando as 3 rodadas do ambiente escolhido são concluídas.

## Objetivo do jogador

O objetivo é aprovar as sugestões corretas da IA (coletando os cartões) e rejeitar as incorretas (deixando-as passar), usando a revisão humana de forma estratégica. Para vencer, o jogador precisa concluir as 3 rodadas do ambiente escolhido com pelo menos 1 vida e pelo menos 70% de decisões corretas.

## Regras do jogo

- O jogador escolhe o ambiente (escola ou clínica) no menu inicial.
- O jogador começa com 3 vidas, 0 pontos e 3 cargas de revisão.
- Coletar um cartão correto soma pontos; deixar passar um cartão incorreto também soma pontos.
- Coletar um cartão incorreto tira uma vida e zera o combo de acertos.
- Deixar passar um cartão correto não tira vida, mas faz perder o combo e a pontuação daquele cartão.
- A revisão gasta uma carga e revela se o cartão mais próximo é confiável; as cargas se recarregam a cada 5 acertos seguidos.
- A velocidade dos cartões aumenta a cada rodada.
- A partida termina quando as vidas chegam a zero ou quando as 3 rodadas acabam.

## Controles

- Tecla 1: escolher o ambiente escola (no menu)
- Tecla 2: escolher o ambiente clínica (no menu)
- Seta para esquerda (ou A): mover para a esquerda
- Seta para direita (ou D): mover para a direita
- Espaço: revisar o cartão mais próximo
- Enter (ou R): jogar de novo no mesmo ambiente (na tela final)
- M: voltar ao menu para trocar de ambiente (na tela final)
- P: pausar o jogo
- ESC: sair do jogo

## Status das entregas

### Entrega 2: versão parcial executável (22/11)

Escopo desta entrega:

- ambiente **Escola** (o jogo já começa nele);
- janela do Pygame e loop principal (eventos, atualização, desenho, 60 FPS);
- revisor se movendo com setas ou A/D, sem sair da tela;
- cartões caindo, lidos do arquivo JSON, com texto e % de confiança;
- coletar o cartão = aprovar, deixar passar = rejeitar;
- pontuação, combo e vidas na tela, com a explicação da última decisão no título da janela;
- fim de jogo com 0 vidas. **Enter** (ou R) reinicia e **ESC** sai.

### Entrega 3: versão final (29/11)

Novidades desta entrega:

- **menu inicial** com a escolha do ambiente: tecla **1** (Escola) ou **2** (Clínica), cada opção com a miniatura do seu fundo;
- ambiente **Clínica**, com fundo próprio (painel com cruz e monitor cardíaco, piso de azulejo) e seus próprios cartões do JSON;
- **revisor redesenhado**: pessoa com prancheta e lupa (suéter na escola, jaleco e estetoscópio na clínica), que vira para o lado em que anda e balança ao caminhar;
- **aviso na tela** depois de cada decisão, com o resultado (acertou ou errou, aprovou ou rejeitou) e a explicação do cartão;
- **HUD** com pontos, recorde, rodada, combo, cargas de revisão (lupas) e vidas;
- **tela final** com VITÓRIA ou FIM DE JOGO, pontuação, taxa de acertos e a lista dos cartões errados com a explicação de cada um. **Enter** (ou R) joga de novo, **M** volta ao menu e **ESC** sai;
- **3 rodadas de 8 cartões**, com o aviso "Rodada X de 3" e cartões mais rápidos a cada rodada (velocidade 3, 4 e 5);
- **revisão com cargas**: **Espaço** gasta 1 carga e mostra no cartão mais próximo se ele é CONFIÁVEL ou NÃO CONFIÁVEL; a cada 5 acertos seguidos o jogador recupera 1 carga (no máximo 3);
- **vitória ou derrota**: vence quem termina as 3 rodadas com pelo menos 1 vida e 70% de acertos; perder todas as vidas encerra a partida na hora;
- **recorde salvo em arquivo** (`data/recorde.txt`), mostrado no menu, no HUD e atualizado no fim da partida;
- **pausa** com a tecla **P** (o jogo para e aparece a tela de pausa);
- correção dos acentos dos cartões no Windows (o JSON passou a ser lido em UTF-8).

## Como executar o projeto

Precisa de Python 3 instalado (marque "Add python.exe to PATH" na instalação).

```bash
git clone https://github.com/asafe-garcia/IntroAlgs_PlantaoResponsavel
cd IntroAlgs_PlantaoResponsavel
pip install -r requirements.txt
python main.py
```

No Windows, se `python` não funcionar, use `py` (por exemplo: `py -m pip install -r requirements.txt` e `py main.py`).

O projeto usa o **pygame-ce**, que é instalado pelo `requirements.txt`. O pygame original não tem versão pronta para o Python 3.14 em diante, e o pygame-ce funciona igual (o código continua usando `import pygame`).

## Como executar os testes

```bash
python -m pytest
```

## Estrutura do projeto

- `main.py`: ponto de entrada; janela, loop principal e integração dos módulos.
- `src/`: código-fonte do jogo.
  - `logica.py`: carregar e filtrar cartões, pontos, combo e vidas.
  - `entidades.py`: revisor e cartões (movimento, queda e colisão).
  - `interface.py`: menu, fundos da escola e da clínica, revisor, HUD, cartões com % de confiança, aviso de decisão, pausa e tela final.
- `data/` ou `dados/`: `cartoes.json` com os cartões do jogo; recorde e ranking.
- `assets/`: imagens, fontes e sons.
- `tests/`: testes unitários com `pytest` (lógica, cartões e funções da interface: quebra de texto, taxa de acertos, lista de erros e balanço do revisor).
- `docs/`: documentação do projeto, incluindo a proposta inicial.

### Divisão do trabalho

| Integrante | Parte |
|---|---|
| Erick Gabriel Chiaradia Kalil e Silva | Núcleo e integração (`main.py`, repositório, README) |
| Caio Silveira Figueiredo | Jogador e cartões (`entidades.py`) |
| Asafe Rodrigues Garcia | Dados e lógica (`logica.py`, `cartoes.json`, `tests/`) |
| Matheus Wike Carvalho | Interface e recursos (`interface.py`, `docs/proposta.md`) |

### Funções que o `main.py` usa de cada módulo

**logica.py**
- `carregar_cartoes(caminho) -> lista`
- `filtrar_por_ambiente(cartoes, ambiente) -> lista`
- `calcular_pontos(pontos, combo, acertou) -> (pontos, combo)`
- `perder_vida(vidas) -> int`
- `velocidade_da_rodada(rodada) -> int` (3, 4 e 5)
- `venceu(vidas, taxa) -> bool`
- `usar_revisao(cargas) -> int`
- `recarregar_revisoes(cargas, combo) -> int`

**entidades.py**
- `criar_revisor() -> pygame.Rect`
- `mover_revisor(revisor, teclas)`
- `criar_cartao(cartao_dados, velocidade=3, cartoes_existentes=None) -> {"rect", "dados", "velocidade"}`
- `atualizar_cartao(cartao, cartoes_existentes=None)`
- `cartao_mais_proximo(revisor, cartoes) -> cartão ou None`
- `saiu_da_tela(cartao) -> bool`
- `colidiu(revisor, cartao) -> bool`

**interface.py**
- `desenhar_menu(tela, recorde=0)`
- `desenhar_fundo(tela, ambiente="escola")`
- `desenhar_revisor(tela, rect, ambiente="escola", direcao=0, passo=0)`
- `desenhar_aviso_decisao(tela, acertou, aprovou, explicacao, tempo_restante=999)`
- `desenhar_cartao(tela, cartao_rect, cartao_dados, revisado=False)`
- `desenhar_hud(tela, pontos, vidas, combo, rodada=1, cargas=3, recorde=0)`
- `desenhar_fim_de_jogo(tela, pontos, venceu=False, acertos=0, total=0, erros=None)`
- `desenhar_pausa(tela)`
- `taxa_de_acertos(acertos, total) -> int` (usada também para decidir a vitória)
- `pegar_fonte(tamanho, negrito=False)` (usada no aviso "Rodada X de 3")

**dados.py** (do template)
- `carregar_recorde(caminho) -> int`
- `salvar_recorde(caminho, pontuacao)`

Nas funções da interface, os parâmetros com valor padrão (`=`) são opcionais. Em `desenhar_fim_de_jogo`, `erros` é uma lista de dicionários `{"texto", "aprovou", "explicacao"}`, um para cada cartão em que o jogador errou.

Cada cartão do JSON é um dicionário com as chaves `texto`, `ambiente`, `confianca`, `confiavel` e `explicacao`.

## Recursos externos

| Recurso | Onde é usado | Origem | Licença |
|---|---|---|---|
| Template da disciplina | Estrutura de pastas e arquivos de exemplo (`src/jogo.py`, `src/sprites.py`, `assets/imagens/spritesheet.bmp`) | [IntroAlgs_pygame_template](https://github.com/ICEI-PUC-Minas-PPL-CDIA/IntroAlgs_pygame_template) | Material da disciplina (PUC Minas) |
| pygame-ce | Janela, desenho, fontes e teclado | [pyga.me](https://pyga.me/) | LGPL 2.1 |
| pytest | Testes automatizados (`tests/`) | [pytest.org](https://pytest.org/) | MIT |
| Fonte Arial | Todos os textos do jogo (menu, HUD, cartões, avisos e telas de pausa e fim de jogo) | Fonte do sistema operacional, carregada com `pygame.font.SysFont` (não é distribuída no repositório) | Licença do sistema (Microsoft) |

- **Imagens:** o menu, os fundos da escola e da clínica, o revisor, o HUD (corações e lupas), os cartões, os avisos e as telas de pausa e de fim de jogo são desenhados pelo próprio código com primitivas do pygame (`pygame.draw`). A `spritesheet.bmp` veio do template e não é usada pelo jogo (`main.py`).
- **Fontes:** se a Arial não existir no computador, o pygame usa a fonte padrão que vem junto com ele, sem precisar de arquivo extra.
- **Sons:** nenhum até o momento.