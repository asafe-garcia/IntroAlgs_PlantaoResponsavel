"""Interface do jogo Plantão Responsável: fundo, HUD, cartões e fim de jogo.

Responsável: Matheus (interface e recursos).

Tudo é desenhado com primitivas do pygame (retângulos, linhas e texto),
então o jogo não depende de imagens externas.
As medidas são tiradas da própria tela (tela.get_width / get_height),
assim a interface acompanha o tamanho definido no main.py.
"""
import pygame

# ----------------------------------------------------------------------------
# Cores (R, G, B)
# ----------------------------------------------------------------------------
BRANCO = (255, 255, 255)
PRETO = (20, 20, 20)

PAREDE = (232, 222, 196)
RODAPE = (150, 110, 70)
PISO = (176, 132, 88)
PISO_LINHA = (156, 114, 74)

QUADRO = (38, 84, 62)
QUADRO_MOLDURA = (120, 82, 46)
GIZ = (225, 235, 225)

HUD_FUNDO = (35, 45, 60)
HUD_TEXTO = (235, 240, 245)
CORACAO = (220, 60, 70)
CORACAO_VAZIO = (90, 100, 115)
COMBO_DESTAQUE = (255, 200, 60)
HUD_SECUNDARIO = (170, 180, 195)
LUPA = (110, 200, 240)

CARTAO_FUNDO = (250, 250, 252)
CARTAO_BORDA = (70, 80, 100)
CARTAO_TEXTO = (30, 35, 45)
CARTAO_ROTULO = (110, 115, 130)
# A cor da confiança é SEMPRE a mesma (roxo neutro), para não sugerir que o
# cartão está certo ou errado: decidir isso é tarefa do jogador.
CONFIANCA_COR = (110, 80, 200)
CONFIANCA_TRILHO = (225, 222, 238)
# Cores da marca de revisão (só aparecem depois que o jogador gasta uma carga).
REVISAO_CONFIAVEL = (40, 160, 80)
REVISAO_NAO_CONFIAVEL = (210, 55, 60)

FIM_ESCURECER = (0, 0, 0, 160)  # o 4º valor é a transparência (0 a 255)
FIM_PAINEL = (35, 45, 60)
FIM_TITULO = (240, 90, 90)
FIM_VITORIA = (90, 210, 120)
FIM_DICA = (170, 180, 195)
FIM_SEPARADOR = (70, 85, 105)

# ----------------------------------------------------------------------------
# Medidas da interface
# ----------------------------------------------------------------------------
ALTURA_HUD = 50
VIDAS_MAXIMAS = 3  # mesmo valor de VIDAS_INICIAIS no main.py
CARGAS_MAXIMAS = 3
TOTAL_RODADAS = 3

# ----------------------------------------------------------------------------
# Fontes
# ----------------------------------------------------------------------------
# As fontes só podem ser criadas depois do pygame.init(), por isso não são
# criadas aqui no topo: ficam neste dicionário e são criadas na 1ª vez que
# alguém pede (e reaproveitadas nas próximas, sem recriar a cada quadro).
_fontes = {}


def pegar_fonte(tamanho, negrito=False):
    """Retorna uma fonte do sistema no tamanho pedido, guardada em cache."""
    chave = (tamanho, negrito)
    if chave not in _fontes:
        _fontes[chave] = pygame.font.SysFont("arial", tamanho, bold=negrito)
    return _fontes[chave]


# ----------------------------------------------------------------------------
# Fundo
# ----------------------------------------------------------------------------
def desenhar_fundo(tela):
    """Desenha uma sala de aula: parede, quadro-negro e piso de madeira."""
    largura = tela.get_width()
    altura = tela.get_height()
    altura_piso = 80
    topo_piso = altura - altura_piso

    # Parede.
    tela.fill(PAREDE)

    # Quadro-negro com moldura, centralizado abaixo da faixa do HUD.
    quadro = pygame.Rect(0, 0, int(largura * 0.6), int(altura * 0.32))
    quadro.centerx = largura // 2
    quadro.top = 70
    moldura = quadro.inflate(16, 16)
    pygame.draw.rect(tela, QUADRO_MOLDURA, moldura, border_radius=6)
    pygame.draw.rect(tela, QUADRO, quadro)

    # "Escrita" de giz no quadro.
    titulo = pegar_fonte(22, negrito=True).render("Revise antes de aprovar!", True, GIZ)
    tela.blit(titulo, titulo.get_rect(center=(quadro.centerx, quadro.top + 32)))
    for i, fracao in enumerate((0.7, 0.55, 0.62)):
        y = quadro.top + 70 + i * 22
        pygame.draw.line(tela, GIZ, (quadro.left + 30, y),
                         (quadro.left + 30 + int(quadro.width * fracao), y), 2)

    # Bandeja de giz embaixo do quadro.
    bandeja = pygame.Rect(quadro.left, moldura.bottom, quadro.width, 6)
    pygame.draw.rect(tela, QUADRO_MOLDURA, bandeja)

    # Piso de madeira com rodapé e tábuas.
    pygame.draw.rect(tela, PISO, (0, topo_piso, largura, altura_piso))
    pygame.draw.rect(tela, RODAPE, (0, topo_piso - 8, largura, 8))
    for x in range(0, largura, 100):
        pygame.draw.line(tela, PISO_LINHA, (x, topo_piso), (x, altura), 2)


# ----------------------------------------------------------------------------
# HUD
# ----------------------------------------------------------------------------
def desenhar_coracao(tela, centro_x, centro_y, tamanho, cor):
    """Desenha um coração: dois círculos em cima e um triângulo embaixo."""
    raio = tamanho // 4
    pygame.draw.circle(tela, cor, (centro_x - raio, centro_y - raio // 2), raio)
    pygame.draw.circle(tela, cor, (centro_x + raio, centro_y - raio // 2), raio)
    pontas = [
        (centro_x - 2 * raio, centro_y - raio // 4),
        (centro_x + 2 * raio, centro_y - raio // 4),
        (centro_x, centro_y + tamanho // 2),
    ]
    pygame.draw.polygon(tela, cor, pontas)


def desenhar_lupa(tela, centro_x, centro_y, cor):
    """Desenha uma lupa (uma carga de revisão): aro redondo e cabo inclinado."""
    pygame.draw.circle(tela, cor, (centro_x - 2, centro_y - 2), 7, width=3)
    pygame.draw.line(tela, cor, (centro_x + 3, centro_y + 3),
                     (centro_x + 8, centro_y + 8), 3)


def desenhar_hud(tela, pontos, vidas, combo, rodada=1, cargas=CARGAS_MAXIMAS,
                 recorde=0):
    """Desenha a faixa do topo com os dados da partida.

    Da esquerda para a direita: pontos e recorde, rodada, combo,
    cargas de revisão (lupas) e vidas (corações).
    """
    largura = tela.get_width()
    centro_y = ALTURA_HUD // 2
    fonte = pegar_fonte(22, negrito=True)

    pygame.draw.rect(tela, HUD_FUNDO, (0, 0, largura, ALTURA_HUD))

    # Pontos em cima e recorde embaixo, em letra menor.
    texto_pontos = fonte.render(f"Pontos: {pontos}", True, HUD_TEXTO)
    tela.blit(texto_pontos, texto_pontos.get_rect(midleft=(20, centro_y - 9)))
    texto_recorde = pegar_fonte(15).render(f"Recorde: {recorde}", True, HUD_SECUNDARIO)
    tela.blit(texto_recorde, texto_recorde.get_rect(midleft=(20, centro_y + 13)))

    # Rodada atual.
    texto_rodada = fonte.render(f"Rodada {rodada}/{TOTAL_RODADAS}", True, HUD_TEXTO)
    tela.blit(texto_rodada, texto_rodada.get_rect(center=(int(largura * 0.32), centro_y)))

    # Combo: só aparece em destaque quando há uma sequência de acertos.
    if combo > 1:
        cor_combo = COMBO_DESTAQUE
    else:
        cor_combo = CORACAO_VAZIO
    texto_combo = fonte.render(f"Combo x{combo}", True, cor_combo)
    tela.blit(texto_combo, texto_combo.get_rect(center=(largura // 2, centro_y)))

    # Cargas de revisão: lupas acesas para as disponíveis e apagadas para as gastas.
    for i in range(CARGAS_MAXIMAS):
        x = int(largura * 0.66) + i * 28
        if i < cargas:
            cor = LUPA
        else:
            cor = CORACAO_VAZIO
        desenhar_lupa(tela, x, centro_y, cor)

    # Vidas: corações cheios para as vidas restantes e apagados para as perdidas.
    tamanho = 22
    espaco = 32
    for i in range(VIDAS_MAXIMAS):
        x = largura - 30 - (VIDAS_MAXIMAS - 1 - i) * espaco
        if i < vidas:
            cor = CORACAO
        else:
            cor = CORACAO_VAZIO
        desenhar_coracao(tela, x, centro_y, tamanho, cor)


# ----------------------------------------------------------------------------
# Cartões
# ----------------------------------------------------------------------------
def quebrar_texto(texto, fonte, largura_maxima):
    """Divide o texto em linhas que cabem na largura dada (em pixels).

    As palavras nunca são cortadas no meio: quando a próxima palavra não
    cabe, ela começa uma nova linha.
    """
    linhas = []
    linha_atual = ""
    for palavra in texto.split():
        if linha_atual == "":
            tentativa = palavra
        else:
            tentativa = linha_atual + " " + palavra
        if fonte.size(tentativa)[0] <= largura_maxima or linha_atual == "":
            linha_atual = tentativa
        else:
            linhas.append(linha_atual)
            linha_atual = palavra
    if linha_atual != "":
        linhas.append(linha_atual)
    return linhas


def desenhar_icone_revisao(tela, centro_x, centro_y, confiavel):
    """Desenha um círculo colorido com um "certo" (confiável) ou um "X" (não confiável).

    O símbolo é feito com linhas, porque nem toda fonte tem os caracteres ✔ e ✘.
    """
    if confiavel:
        cor = REVISAO_CONFIAVEL
    else:
        cor = REVISAO_NAO_CONFIAVEL
    pygame.draw.circle(tela, cor, (centro_x, centro_y), 7)
    if confiavel:
        pontos = [(centro_x - 4, centro_y), (centro_x - 1, centro_y + 3), (centro_x + 4, centro_y - 3)]
        pygame.draw.lines(tela, BRANCO, False, pontos, 2)
    else:
        pygame.draw.line(tela, BRANCO, (centro_x - 3, centro_y - 3), (centro_x + 3, centro_y + 3), 2)
        pygame.draw.line(tela, BRANCO, (centro_x - 3, centro_y + 3), (centro_x + 3, centro_y - 3), 2)


def desenhar_cartao(tela, rect, dados, revisado=False):
    """Desenha um cartão com o texto da sugestão e a % de confiança da IA.

    Enquanto o cartão não foi revisado, o campo 'confiavel' NÃO é usado:
    o cartão não pode entregar a resposta. Depois da revisão (revisado=True),
    a borda e o rótulo mudam de cor e mostram se a sugestão é confiável.
    """
    margem = 10
    fonte_rotulo = pegar_fonte(12, negrito=True)
    fonte_texto = pegar_fonte(15)

    # Corpo do cartão.
    pygame.draw.rect(tela, CARTAO_FUNDO, rect, border_radius=8)

    if revisado:
        confiavel = dados.get("confiavel", False)
        if confiavel:
            cor_revisao = REVISAO_CONFIAVEL
            texto_revisao = "CONFIÁVEL"
        else:
            cor_revisao = REVISAO_NAO_CONFIAVEL
            texto_revisao = "NÃO CONFIÁVEL"
        # Borda mais grossa na cor do resultado da revisão.
        pygame.draw.rect(tela, cor_revisao, rect, width=4, border_radius=8)
        # No lugar do rótulo: ícone e resultado da revisão.
        desenhar_icone_revisao(tela, rect.x + margem + 7, rect.y + 13, confiavel)
        rotulo = fonte_rotulo.render(texto_revisao, True, cor_revisao)
        tela.blit(rotulo, (rect.x + margem + 18, rect.y + 7))
    else:
        pygame.draw.rect(tela, CARTAO_BORDA, rect, width=2, border_radius=8)
        # Linha de cima: rótulo à esquerda e % de confiança à direita.
        rotulo = fonte_rotulo.render("SUGESTÃO DA IA", True, CARTAO_ROTULO)
        tela.blit(rotulo, (rect.x + margem, rect.y + 7))

    confianca = dados.get("confianca", 0)
    texto_confianca = fonte_rotulo.render(f"Confiança {confianca}%", True, BRANCO)
    selo = texto_confianca.get_rect()
    selo.inflate_ip(12, 4)
    selo.topright = (rect.right - margem + 4, rect.y + 5)
    pygame.draw.rect(tela, CONFIANCA_COR, selo, border_radius=8)
    tela.blit(texto_confianca, texto_confianca.get_rect(center=selo.center))

    # Texto da sugestão, quebrado em linhas. Se sobrar texto, termina em "...".
    altura_linha = fonte_texto.get_linesize()
    topo_texto = rect.y + 26
    espaco_texto = rect.bottom - 10 - topo_texto
    max_linhas = max(1, espaco_texto // altura_linha)
    linhas = quebrar_texto(dados.get("texto", ""), fonte_texto, rect.width - 2 * margem)
    if len(linhas) > max_linhas:
        linhas = linhas[:max_linhas]
        linhas[-1] = linhas[-1] + "..."
    for i, linha in enumerate(linhas):
        superficie = fonte_texto.render(linha, True, CARTAO_TEXTO)
        tela.blit(superficie, (rect.x + margem, topo_texto + i * altura_linha))

    # Barra de confiança na base do cartão (mesma cor para qualquer valor).
    trilho = pygame.Rect(rect.x + margem, rect.bottom - 8, rect.width - 2 * margem, 4)
    pygame.draw.rect(tela, CONFIANCA_TRILHO, trilho, border_radius=2)
    preenchido = trilho.copy()
    preenchido.width = int(trilho.width * max(0, min(confianca, 100)) / 100)
    pygame.draw.rect(tela, CONFIANCA_COR, preenchido, border_radius=2)


# ----------------------------------------------------------------------------
# Fim de jogo
# ----------------------------------------------------------------------------
def taxa_de_acertos(acertos, total):
    """Retorna a porcentagem de acertos (0 a 100), arredondada.

    Se nenhuma decisão foi tomada (total 0), a taxa é 0.
    """
    if total <= 0:
        return 0
    return round(acertos * 100 / total)


def linhas_dos_erros(explicacoes, fonte, largura_maxima, max_linhas):
    """Monta as linhas da lista de erros, com um "• " no começo de cada item.

    Explicações repetidas aparecem uma vez só. Se a lista não couber em
    max_linhas, a última linha avisa quantos erros ficaram de fora.
    """
    unicas = []
    for explicacao in explicacoes:
        if explicacao not in unicas:
            unicas.append(explicacao)

    linhas = []
    for i, explicacao in enumerate(unicas):
        item = quebrar_texto("• " + explicacao, fonte, largura_maxima)
        restantes = len(unicas) - i
        # Guarda uma linha para o aviso, caso ainda falte algum item depois deste.
        if restantes > 1:
            espaco = max_linhas - 1
        else:
            espaco = max_linhas
        if len(linhas) + len(item) > espaco:
            linhas.append(f"... e mais {restantes} erro(s)")
            return linhas
        linhas.extend(item)
    return linhas


def desenhar_fim_de_jogo(tela, pontos, venceu=False, acertos=0, total=0, erros=None):
    """Escurece a cena e mostra o painel final da partida.

    Mostra VITÓRIA ou FIM DE JOGO, a pontuação, a taxa de acertos e a lista
    com as explicações dos cartões em que o jogador errou.
    'erros' é uma lista de textos (o campo 'explicacao' de cada cartão errado).
    """
    if erros is None:
        erros = []
    largura = tela.get_width()
    altura = tela.get_height()

    # Camada preta semitransparente por cima de tudo (o jogo fica ao fundo).
    escurecer = pygame.Surface((largura, altura), pygame.SRCALPHA)
    escurecer.fill(FIM_ESCURECER)
    tela.blit(escurecer, (0, 0))

    # Painel central.
    painel = pygame.Rect(0, 0, min(640, largura - 40), min(480, altura - 40))
    painel.center = (largura // 2, altura // 2)
    pygame.draw.rect(tela, FIM_PAINEL, painel, border_radius=14)
    pygame.draw.rect(tela, HUD_TEXTO, painel, width=2, border_radius=14)

    # Título: verde na vitória e vermelho na derrota.
    if venceu:
        titulo = pegar_fonte(48, negrito=True).render("VITÓRIA!", True, FIM_VITORIA)
    else:
        titulo = pegar_fonte(48, negrito=True).render("FIM DE JOGO", True, FIM_TITULO)
    tela.blit(titulo, titulo.get_rect(center=(painel.centerx, painel.top + 45)))

    # Pontuação e taxa de acertos.
    fonte_resumo = pegar_fonte(24, negrito=True)
    texto_pontos = fonte_resumo.render(f"Pontuação final: {pontos}", True, HUD_TEXTO)
    tela.blit(texto_pontos, texto_pontos.get_rect(center=(painel.centerx, painel.top + 100)))
    texto_taxa = fonte_resumo.render(
        f"Acertos: {acertos}/{total} ({taxa_de_acertos(acertos, total)}%)", True, HUD_TEXTO)
    tela.blit(texto_taxa, texto_taxa.get_rect(center=(painel.centerx, painel.top + 132)))

    # Linha separando o resumo da lista de erros.
    margem = 30
    y_separador = painel.top + 160
    pygame.draw.line(tela, FIM_SEPARADOR, (painel.left + margem, y_separador),
                     (painel.right - margem, y_separador), 2)

    # Lista com as explicações dos erros.
    fonte_secao = pegar_fonte(18, negrito=True)
    fonte_erro = pegar_fonte(15)
    topo_lista = y_separador + 14
    if len(erros) == 0:
        texto = fonte_secao.render("Nenhum erro. Ótima revisão!", True, FIM_VITORIA)
        tela.blit(texto, (painel.left + margem, topo_lista))
    else:
        texto = fonte_secao.render("Por que essas decisões estavam erradas:", True, COMBO_DESTAQUE)
        tela.blit(texto, (painel.left + margem, topo_lista))

        altura_linha = fonte_erro.get_linesize()
        y = topo_lista + 30
        fim_lista = painel.bottom - 70
        max_linhas = max(1, (fim_lista - y) // altura_linha)
        linhas = linhas_dos_erros(erros, fonte_erro, painel.width - 2 * margem, max_linhas)
        for linha in linhas:
            superficie = fonte_erro.render(linha, True, HUD_TEXTO)
            tela.blit(superficie, (painel.left + margem, y))
            y += altura_linha

    # Controles.
    fonte_dica = pegar_fonte(18)
    dica = fonte_dica.render("Enter ou R: jogar de novo    |    ESC: sair", True, FIM_DICA)
    tela.blit(dica, dica.get_rect(center=(painel.centerx, painel.bottom - 30)))
