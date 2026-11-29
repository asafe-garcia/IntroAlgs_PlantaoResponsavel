"""Interface do jogo Plantão Responsável: menu, fundos, HUD, cartões, pausa e fim de jogo.

Responsável: Matheus (interface e recursos).

Tudo é desenhado com primitivas do pygame (retângulos, linhas e texto),
então o jogo não depende de imagens externas.
As medidas são tiradas da própria tela (tela.get_width / get_height),
assim a interface acompanha o tamanho definido no main.py.
"""
import math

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

CLINICA_PAREDE = (222, 238, 236)
CLINICA_FAIXA = (110, 175, 170)
CLINICA_PISO = (205, 215, 222)
CLINICA_PISO_LINHA = (182, 194, 203)
CLINICA_PAINEL = (248, 252, 252)
CLINICA_MOLDURA = (60, 110, 150)
CLINICA_CRUZ = (215, 60, 65)
CLINICA_TEXTO = (40, 80, 110)
CLINICA_MONITOR = (40, 170, 120)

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

PELE = (241, 194, 150)
CABELO = (70, 45, 30)
OLHOS = (40, 35, 35)
ROUPA_ESCOLA = (36, 126, 211)
GOLA_ESCOLA = (245, 250, 255)
JALECO = (245, 248, 250)
JALECO_SOMBRA = (175, 188, 200)
GOLA_CLINICA = (60, 160, 150)
ESTETOSCOPIO = (90, 100, 115)
PRANCHETA = (150, 105, 60)
PAPEL = (250, 250, 245)
PAPEL_LINHA = (170, 175, 185)
LUPA_ARO = (60, 70, 90)
LUPA_VIDRO = (190, 230, 250)
SOMBRA = (0, 0, 0, 60)

MENU_FUNDO = (28, 36, 50)
MENU_OPCAO = (45, 58, 78)
MENU_OPCAO_BORDA = (110, 200, 240)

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
def desenhar_fundo(tela, ambiente="escola"):
    """Desenha o fundo do ambiente escolhido: 'escola' ou 'clinica'."""
    if ambiente == "clinica":
        desenhar_fundo_clinica(tela)
    else:
        desenhar_fundo_escola(tela)


def desenhar_fundo_escola(tela):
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


def desenhar_cruz(tela, centro_x, centro_y, tamanho, cor):
    """Desenha a cruz de saúde: um retângulo em pé e outro deitado."""
    grossura = tamanho // 3
    pygame.draw.rect(tela, cor, (centro_x - grossura // 2, centro_y - tamanho // 2,
                                 grossura, tamanho))
    pygame.draw.rect(tela, cor, (centro_x - tamanho // 2, centro_y - grossura // 2,
                                 tamanho, grossura))


def desenhar_fundo_clinica(tela):
    """Desenha uma sala de clínica: parede clara, painel com cruz e monitor, piso de azulejo."""
    largura = tela.get_width()
    altura = tela.get_height()
    altura_piso = 80
    topo_piso = altura - altura_piso

    # Parede com uma faixa colorida na altura das mãos.
    tela.fill(CLINICA_PAREDE)
    pygame.draw.rect(tela, CLINICA_FAIXA, (0, topo_piso - 70, largura, 12))

    # Painel iluminado no mesmo lugar do quadro-negro da escola.
    painel = pygame.Rect(0, 0, int(largura * 0.6), int(altura * 0.32))
    painel.centerx = largura // 2
    painel.top = 70
    moldura = painel.inflate(16, 16)
    pygame.draw.rect(tela, CLINICA_MOLDURA, moldura, border_radius=10)
    pygame.draw.rect(tela, CLINICA_PAINEL, painel, border_radius=6)

    # Cruz e frase no alto do painel.
    desenhar_cruz(tela, painel.left + 40, painel.top + 32, 30, CLINICA_CRUZ)
    titulo = pegar_fonte(22, negrito=True).render("Confira antes de aprovar!", True, CLINICA_TEXTO)
    tela.blit(titulo, titulo.get_rect(midleft=(painel.left + 70, painel.top + 32)))

    # Linha de batimentos cardíacos, como em um monitor.
    base = painel.top + 115
    x = painel.left + 25
    fim = painel.right - 25
    pontos = []
    while x < fim:
        pontos.extend([(x, base), (x + 30, base), (x + 38, base - 35),
                       (x + 46, base + 20), (x + 54, base), (x + 90, base)])
        x += 90
    pontos = [(min(px, fim), py) for px, py in pontos]
    pygame.draw.lines(tela, CLINICA_MONITOR, False, pontos, 3)

    # Piso de azulejos.
    pygame.draw.rect(tela, CLINICA_PISO, (0, topo_piso, largura, altura_piso))
    pygame.draw.rect(tela, CLINICA_FAIXA, (0, topo_piso - 6, largura, 6))
    for x in range(0, largura, 50):
        pygame.draw.line(tela, CLINICA_PISO_LINHA, (x, topo_piso), (x, altura), 2)
    for y in range(topo_piso + 40, altura, 40):
        pygame.draw.line(tela, CLINICA_PISO_LINHA, (0, y), (largura, y), 2)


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
    if combo > 0:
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
# Revisor (jogador)
# ----------------------------------------------------------------------------
ALTURA_DESENHO_REVISOR = 64  # o corpo passa um pouco da base do rect de colisão
VELOCIDADE_PASSO = 0.35  # quanto o balanço avança a cada quadro andando
BALANCO_ALTURA = 3       # pixels que o corpo desce a cada passo
BALANCO_ANGULO = 4       # graus que o corpo inclina para cada lado


def balanco_do_passo(passo):
    """Retorna (descida, angulo) do balanço para o quadro 'passo' da caminhada.

    Parado (passo 0) não há balanço. Andando, o corpo desce até
    BALANCO_ALTURA pixels a cada passo e inclina para um lado e para o outro.
    A descida nunca é negativa: a cabeça não sobe acima do rect de colisão.
    """
    onda = math.sin(passo * VELOCIDADE_PASSO)
    descida = round(abs(onda) * BALANCO_ALTURA)
    angulo = onda * BALANCO_ANGULO
    return descida, angulo


def desenhar_revisor(tela, rect, ambiente="escola", direcao=0, passo=0):
    """Desenha o revisor: uma pessoa com prancheta numa mão e lupa na outra.

    'rect' é o retângulo de colisão criado em entidades.py. O desenho fica
    dentro da largura dele e o topo da cabeça coincide com o topo do rect,
    então o cartão encosta na pessoa no mesmo momento em que conta a colisão.
    Na escola a pessoa usa um suéter azul; na clínica, jaleco e estetoscópio.

    'direcao' diz para onde a pessoa está andando: -1 (esquerda), 0 (parada,
    de frente) ou 1 (direita). Andando, ela fica de perfil com a lupa à frente.
    'passo' conta os quadros seguidos de caminhada e faz o corpo balançar
    (veja balanco_do_passo); com passo 0 a pessoa fica parada.
    """
    # Sombra no chão (semitransparente), sempre no mesmo lugar.
    sombra = pygame.Surface((80, 12), pygame.SRCALPHA)
    pygame.draw.ellipse(sombra, SOMBRA, sombra.get_rect())
    tela.blit(sombra, (rect.centerx - 40, rect.top + 54))

    # A pessoa é desenhada virada para a direita numa superfície separada.
    # Para a esquerda, basta espelhar essa superfície na horizontal.
    pessoa = pygame.Surface((rect.width, ALTURA_DESENHO_REVISOR), pygame.SRCALPHA)
    desenhar_pessoa(pessoa, pygame.Rect(0, 0, rect.width, rect.height), ambiente,
                    de_lado=(direcao != 0))
    if direcao < 0:
        pessoa = pygame.transform.flip(pessoa, True, False)

    # Balanço da caminhada: gira um pouco e desce. Girar muda o tamanho da
    # superfície, então ela é posicionada pelo centro, e não pelo canto.
    descida, angulo = balanco_do_passo(passo)
    centro = (rect.centerx, rect.top + ALTURA_DESENHO_REVISOR // 2 + descida)
    if angulo != 0:
        pessoa = pygame.transform.rotate(pessoa, angulo)
    tela.blit(pessoa, pessoa.get_rect(center=centro))


def desenhar_pessoa(tela, rect, ambiente, de_lado):
    """Desenha a pessoa do revisor dentro de 'rect', virada para a direita.

    De frente (de_lado=False) o rosto fica centralizado. De lado, os olhos e a
    boca vão para a direita, aparece o nariz e o cabelo cobre a nuca.
    """
    cx = rect.centerx
    topo = rect.top

    if ambiente == "clinica":
        cor_roupa = JALECO
    else:
        cor_roupa = ROUPA_ESCOLA

    # Braços abertos até as pontas do rect (mostram a largura que pega cartões).
    mao_esquerda = (rect.left + 20, topo + 30)
    mao_direita = (rect.right - 20, topo + 30)
    pygame.draw.line(tela, cor_roupa, (cx - 14, topo + 32), mao_esquerda, 7)
    pygame.draw.line(tela, cor_roupa, (cx + 14, topo + 32), mao_direita, 7)
    if ambiente == "clinica":
        # Contorno das mangas, para o jaleco branco não sumir no fundo claro.
        pygame.draw.line(tela, JALECO_SOMBRA, (cx - 14, topo + 36),
                         (mao_esquerda[0], mao_esquerda[1] + 3), 1)
        pygame.draw.line(tela, JALECO_SOMBRA, (cx + 14, topo + 36),
                         (mao_direita[0], mao_direita[1] + 3), 1)

    # Tronco.
    tronco = pygame.Rect(cx - 18, topo + 25, 36, 35)
    pygame.draw.rect(tela, cor_roupa, tronco, border_radius=10)
    if ambiente == "clinica":
        pygame.draw.rect(tela, JALECO_SOMBRA, tronco, width=1, border_radius=10)
        # Gola em V com a roupa verde por baixo e a abertura do jaleco.
        pygame.draw.polygon(tela, GOLA_CLINICA, [(cx - 7, topo + 25), (cx + 7, topo + 25),
                                                 (cx, topo + 36)])
        pygame.draw.line(tela, JALECO_SOMBRA, (cx, topo + 36), (cx, topo + 59), 1)
        # Estetoscópio pendurado no pescoço.
        pygame.draw.lines(tela, ESTETOSCOPIO, False,
                          [(cx - 8, topo + 26), (cx - 11, topo + 34), (cx - 9, topo + 40)], 2)
        pygame.draw.circle(tela, ESTETOSCOPIO, (cx - 9, topo + 42), 3)
    else:
        pygame.draw.polygon(tela, GOLA_ESCOLA, [(cx - 7, topo + 25), (cx + 7, topo + 25),
                                                (cx, topo + 33)])

    # Crachá.
    cracha = pygame.Rect(cx + 5, topo + 40, 9, 12)
    pygame.draw.rect(tela, BRANCO, cracha, border_radius=2)
    pygame.draw.rect(tela, LUPA, (cracha.x, cracha.y, cracha.width, 3), border_radius=1)

    # Cabeça: cabelo atrás, rosto na frente, olhos e sorriso.
    if de_lado:
        # De perfil: rosto e olhos deslocados para a frente, cabelo na nuca e nariz.
        pygame.draw.circle(tela, CABELO, (cx - 2, topo + 12), 12)
        pygame.draw.circle(tela, PELE, (cx + 1, topo + 15), 10)
        pygame.draw.circle(tela, CABELO, (cx - 7, topo + 15), 5)
        pygame.draw.circle(tela, PELE, (cx + 10, topo + 17), 3)
        pygame.draw.circle(tela, OLHOS, (cx + 2, topo + 15), 2)
        pygame.draw.circle(tela, OLHOS, (cx + 7, topo + 15), 2)
        pygame.draw.arc(tela, OLHOS, (cx + 1, topo + 16, 7, 6), 3.4, 6.0, 1)
    else:
        pygame.draw.circle(tela, CABELO, (cx, topo + 12), 12)
        pygame.draw.circle(tela, PELE, (cx, topo + 15), 10)
        pygame.draw.circle(tela, OLHOS, (cx - 4, topo + 15), 2)
        pygame.draw.circle(tela, OLHOS, (cx + 4, topo + 15), 2)
        pygame.draw.arc(tela, OLHOS, (cx - 4, topo + 15, 8, 6), 3.4, 6.0, 1)

    # Prancheta na mão esquerda.
    prancheta = pygame.Rect(rect.left + 2, topo + 12, 22, 30)
    pygame.draw.rect(tela, PRANCHETA, prancheta, border_radius=3)
    papel = prancheta.inflate(-6, -8)
    papel.y += 2
    pygame.draw.rect(tela, PAPEL, papel)
    for i in range(3):
        y = papel.y + 5 + i * 6
        pygame.draw.line(tela, PAPEL_LINHA, (papel.x + 2, y), (papel.right - 3, y), 1)
    pygame.draw.rect(tela, LUPA_ARO, (prancheta.centerx - 5, prancheta.y - 2, 10, 5),
                     border_radius=2)

    # Lupa na mão direita: cabo, vidro e aro.
    centro_lupa = (rect.right - 12, topo + 14)
    pygame.draw.line(tela, LUPA_ARO, mao_direita, (centro_lupa[0] - 4, centro_lupa[1] + 7), 4)
    pygame.draw.circle(tela, LUPA_VIDRO, centro_lupa, 8)
    pygame.draw.circle(tela, LUPA_ARO, centro_lupa, 9, width=3)

    # Mãos por cima da prancheta e do cabo da lupa.
    pygame.draw.circle(tela, PELE, mao_esquerda, 4)
    pygame.draw.circle(tela, PELE, mao_direita, 4)


# ----------------------------------------------------------------------------
# Cartões
# ----------------------------------------------------------------------------
def partir_palavra(palavra, fonte, largura_maxima):
    """Divide uma palavra maior que a largura em pedaços que cabem nela.

    Palavras que já cabem voltam inteiras, numa lista de um item só.
    """
    if fonte.size(palavra)[0] <= largura_maxima:
        return [palavra]
    pedacos = []
    atual = ""
    for letra in palavra:
        if atual != "" and fonte.size(atual + letra)[0] > largura_maxima:
            pedacos.append(atual)
            atual = letra
        else:
            atual += letra
    if atual != "":
        pedacos.append(atual)
    return pedacos


def quebrar_texto(texto, fonte, largura_maxima):
    """Divide o texto em linhas que cabem na largura dada (em pixels).

    Quando a próxima palavra não cabe, ela começa uma nova linha. Só uma
    palavra maior que a linha inteira é cortada no meio (ver partir_palavra).
    """
    linhas = []
    linha_atual = ""
    for palavra in texto.split():
        for pedaco in partir_palavra(palavra, fonte, largura_maxima):
            if linha_atual == "":
                tentativa = pedaco
            else:
                tentativa = linha_atual + " " + pedaco
            if fonte.size(tentativa)[0] <= largura_maxima or linha_atual == "":
                linha_atual = tentativa
            else:
                linhas.append(linha_atual)
                linha_atual = pedaco
    if linha_atual != "":
        linhas.append(linha_atual)
    return linhas


def limitar_linhas(linhas, fonte, largura_maxima, max_linhas):
    """Mantém no máximo max_linhas; se sobrar texto, a última termina em "...".

    O "..." também precisa caber na largura, então letras do fim da última
    linha são retiradas até caber.
    """
    if len(linhas) <= max_linhas:
        return linhas
    linhas = linhas[:max_linhas]
    ultima = linhas[-1]
    while ultima != "" and fonte.size(ultima + "...")[0] > largura_maxima:
        ultima = ultima[:-1]
    linhas[-1] = ultima.rstrip() + "..."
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
    linhas = limitar_linhas(linhas, fonte_texto, rect.width - 2 * margem, max_linhas)
    for i, linha in enumerate(linhas):
        superficie = fonte_texto.render(linha, True, CARTAO_TEXTO)
        tela.blit(superficie, (rect.x + margem, topo_texto + i * altura_linha))

    # Barra de confiança na base do cartão (mesma cor para qualquer valor).
    trilho = pygame.Rect(rect.x + margem, rect.bottom - 8, rect.width - 2 * margem, 4)
    pygame.draw.rect(tela, CONFIANCA_TRILHO, trilho, border_radius=2)
    preenchido = trilho.copy()
    preenchido.width = int(trilho.width * max(0, min(confianca, 100)) / 100)
    pygame.draw.rect(tela, CONFIANCA_COR, preenchido, border_radius=2)


def desenhar_aviso_decisao(tela, acertou, aprovou, explicacao, tempo_restante=999):
    """Mostra, logo abaixo do HUD, o resultado da última decisão e o motivo.

    Deve ser desenhado ANTES dos cartões, para nunca esconder um cartão que
    está caindo. Nos últimos 30 quadros (tempo_restante) o aviso vai sumindo.
    """
    largura = tela.get_width()
    margem = 14
    fonte_titulo = pegar_fonte(17, negrito=True)
    fonte_texto = pegar_fonte(15)

    if acertou:
        cor = REVISAO_CONFIAVEL
        resultado = "Acertou"
    else:
        cor = REVISAO_NAO_CONFIAVEL
        resultado = "Errou"
    if aprovou:
        acao = "você aprovou a sugestão"
    else:
        acao = "você rejeitou a sugestão"

    largura_aviso = largura - 40
    linhas = quebrar_texto(explicacao, fonte_texto, largura_aviso - 2 * margem)
    linhas = limitar_linhas(linhas, fonte_texto, largura_aviso - 2 * margem, 2)
    altura_linha = fonte_texto.get_linesize()
    altura_aviso = 38 + len(linhas) * altura_linha + 8

    # O aviso é desenhado numa superfície própria para poder ficar transparente.
    aviso = pygame.Surface((largura_aviso, altura_aviso), pygame.SRCALPHA)
    pygame.draw.rect(aviso, CARTAO_FUNDO, aviso.get_rect(), border_radius=10)
    pygame.draw.rect(aviso, cor, aviso.get_rect(), width=3, border_radius=10)
    desenhar_icone_revisao(aviso, margem + 7, 19, acertou)
    titulo = fonte_titulo.render(f"{resultado}: {acao}", True, cor)
    aviso.blit(titulo, titulo.get_rect(midleft=(margem + 20, 19)))
    for i, linha in enumerate(linhas):
        superficie = fonte_texto.render(linha, True, CARTAO_TEXTO)
        aviso.blit(superficie, (margem, 36 + i * altura_linha))

    if tempo_restante < 30:
        aviso.set_alpha(max(0, tempo_restante) * 255 // 30)
    tela.blit(aviso, (20, ALTURA_HUD + 8))


# ----------------------------------------------------------------------------
# Menu
# ----------------------------------------------------------------------------
# Miniaturas dos fundos usadas no menu. Desenhar e reduzir o fundo a cada
# quadro seria desperdício, então cada miniatura é feita uma vez e guardada.
_previas = {}


def pegar_previa(ambiente, tamanho_tela, tamanho_previa):
    """Retorna uma miniatura do fundo do ambiente, guardada em cache."""
    chave = (ambiente, tamanho_tela, tamanho_previa)
    if chave not in _previas:
        fundo = pygame.Surface(tamanho_tela)
        desenhar_fundo(fundo, ambiente)
        _previas[chave] = pygame.transform.smoothscale(fundo, tamanho_previa)
    return _previas[chave]


def desenhar_menu(tela, recorde=0):
    """Desenha o menu inicial: título, as duas opções de ambiente e os controles."""
    largura = tela.get_width()
    altura = tela.get_height()
    tela.fill(MENU_FUNDO)

    # Título e subtítulo.
    titulo = pegar_fonte(46, negrito=True).render("Plantão Responsável", True, HUD_TEXTO)
    tela.blit(titulo, titulo.get_rect(center=(largura // 2, 65)))
    subtitulo = pegar_fonte(18).render(
        "Revise as sugestões da IA: confiança alta não garante acerto.", True, HUD_SECUNDARIO)
    tela.blit(subtitulo, subtitulo.get_rect(center=(largura // 2, 108)))

    # Opções de ambiente, cada uma com a miniatura do seu fundo.
    opcoes = [("escola", "1 - Escola"), ("clinica", "2 - Clínica")]
    tamanho_previa = (300, 180)
    for i, (ambiente, nome) in enumerate(opcoes):
        caixa = pygame.Rect(0, 0, 320, 250)
        caixa.top = 140
        if i == 0:
            caixa.right = largura // 2 - 15
        else:
            caixa.left = largura // 2 + 15
        pygame.draw.rect(tela, MENU_OPCAO, caixa, border_radius=12)
        pygame.draw.rect(tela, MENU_OPCAO_BORDA, caixa, width=2, border_radius=12)

        previa = pegar_previa(ambiente, tela.get_size(), tamanho_previa)
        tela.blit(previa, previa.get_rect(midtop=(caixa.centerx, caixa.top + 10)))

        texto = pegar_fonte(26, negrito=True).render(nome, True, HUD_TEXTO)
        tela.blit(texto, texto.get_rect(center=(caixa.centerx, caixa.bottom - 30)))

    # Como jogar e controles.
    fonte = pegar_fonte(17)
    linhas = [
        "Pegue o cartão = APROVAR    |    Deixe cair = REJEITAR",
        "Setas ou A/D: mover    |    Espaço: revisar    |    P: pausar    |    ESC: sair",
    ]
    for i, linha in enumerate(linhas):
        texto = fonte.render(linha, True, HUD_SECUNDARIO)
        tela.blit(texto, texto.get_rect(center=(largura // 2, 425 + i * 28)))

    # Escolha e recorde.
    escolha = pegar_fonte(22, negrito=True).render(
        "Aperte 1 ou 2 para escolher o ambiente", True, HUD_TEXTO)
    tela.blit(escolha, escolha.get_rect(center=(largura // 2, altura - 80)))
    texto_recorde = pegar_fonte(20, negrito=True).render(f"Recorde: {recorde}", True, COMBO_DESTAQUE)
    tela.blit(texto_recorde, texto_recorde.get_rect(center=(largura // 2, altura - 45)))


# ----------------------------------------------------------------------------
# Pausa
# ----------------------------------------------------------------------------
def escurecer_tela(tela):
    """Cobre a tela com uma camada preta semitransparente (o jogo fica ao fundo)."""
    escurecer = pygame.Surface(tela.get_size(), pygame.SRCALPHA)
    escurecer.fill(FIM_ESCURECER)
    tela.blit(escurecer, (0, 0))


def desenhar_pausa(tela):
    """Escurece a cena e mostra o aviso de pausa com os controles."""
    escurecer_tela(tela)

    painel = pygame.Rect(0, 0, 360, 170)
    painel.center = (tela.get_width() // 2, tela.get_height() // 2)
    pygame.draw.rect(tela, FIM_PAINEL, painel, border_radius=14)
    pygame.draw.rect(tela, HUD_TEXTO, painel, width=2, border_radius=14)

    titulo = pegar_fonte(48, negrito=True).render("PAUSADO", True, COMBO_DESTAQUE)
    tela.blit(titulo, titulo.get_rect(center=(painel.centerx, painel.top + 55)))

    fonte_dica = pegar_fonte(18)
    dica_continuar = fonte_dica.render("P: continuar", True, FIM_DICA)
    dica_sair = fonte_dica.render("ESC: sair", True, FIM_DICA)
    tela.blit(dica_continuar, dica_continuar.get_rect(center=(painel.centerx, painel.top + 110)))
    tela.blit(dica_sair, dica_sair.get_rect(center=(painel.centerx, painel.top + 138)))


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


RECUO_EXPLICACAO = 16  # a explicação fica um pouco à direita do cartão


def linhas_dos_erros(erros, fonte, largura_maxima, max_linhas):
    """Monta as linhas da lista de erros da tela final.

    Cada erro pode ser:
    - um dicionário com 'texto', 'aprovou' e 'explicacao': vira uma linha
      "• Aprovou: <texto do cartão>" seguida da explicação;
    - um texto simples (só a explicação): vira "• <explicação>".

    Retorna uma lista de pares (linha, tipo), em que tipo é 'cartao',
    'explicacao' ou 'aviso'. Erros repetidos aparecem uma vez só. Se a lista
    não couber em max_linhas, a última linha avisa quantos ficaram de fora.
    """
    unicos = []
    for erro in erros:
        if erro not in unicos:
            unicos.append(erro)

    linhas = []
    for i, erro in enumerate(unicos):
        if isinstance(erro, dict):
            if erro.get("aprovou"):
                acao = "Aprovou"
            else:
                acao = "Rejeitou"
            item = []
            for linha in quebrar_texto(f"• {acao}: {erro.get('texto', '')}", fonte, largura_maxima):
                item.append((linha, "cartao"))
            for linha in quebrar_texto(erro.get("explicacao", ""), fonte,
                                       largura_maxima - RECUO_EXPLICACAO):
                item.append((linha, "explicacao"))
        else:
            item = []
            for linha in quebrar_texto("• " + erro, fonte, largura_maxima):
                item.append((linha, "explicacao"))

        restantes = len(unicos) - i
        # Guarda uma linha para o aviso, caso ainda falte algum item depois deste.
        if restantes > 1:
            espaco = max_linhas - 1
        else:
            espaco = max_linhas
        if len(linhas) + len(item) > espaco:
            linhas.append((f"... e mais {restantes} erro(s)", "aviso"))
            return linhas
        linhas.extend(item)
    return linhas


def desenhar_fim_de_jogo(tela, pontos, venceu=False, acertos=0, total=0, erros=None):
    """Escurece a cena e mostra o painel final da partida.

    Mostra VITÓRIA ou FIM DE JOGO, a pontuação, a taxa de acertos e a lista
    dos cartões em que o jogador errou, com a explicação de cada um.
    'erros' é uma lista de dicionários {'texto', 'aprovou', 'explicacao'}
    (ou só de textos com a explicação; veja linhas_dos_erros).
    """
    if erros is None:
        erros = []
    largura = tela.get_width()
    altura = tela.get_height()

    escurecer_tela(tela)

    # Painel central.
    painel = pygame.Rect(0, 0, min(640, largura - 40), min(540, altura - 40))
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
        texto = fonte_secao.render("Revise onde você errou:", True, COMBO_DESTAQUE)
        tela.blit(texto, (painel.left + margem, topo_lista))

        altura_linha = fonte_erro.get_linesize()
        y = topo_lista + 30
        fim_lista = painel.bottom - 60
        max_linhas = max(1, (fim_lista - y) // altura_linha)
        linhas = linhas_dos_erros(erros, fonte_erro, painel.width - 2 * margem, max_linhas)
        for linha, tipo in linhas:
            # O cartão em branco; a explicação mais clara e recuada; o aviso em cinza.
            x = painel.left + margem
            if tipo == "cartao":
                cor = HUD_TEXTO
            elif tipo == "explicacao":
                cor = FIM_DICA
                x += RECUO_EXPLICACAO
            else:
                cor = FIM_DICA
            superficie = fonte_erro.render(linha, True, cor)
            tela.blit(superficie, (x, y))
            y += altura_linha

    # Controles.
    fonte_dica = pegar_fonte(18)
    dica = fonte_dica.render("Enter ou R: jogar de novo    |    M: menu    |    ESC: sair",
                             True, FIM_DICA)
    tela.blit(dica, dica.get_rect(center=(painel.centerx, painel.bottom - 30)))
