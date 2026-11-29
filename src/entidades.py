"""Revisor, cartões e colisões do jogo Plantão Responsável."""

import random
import pygame

LARGURA_TELA = 800
ALTURA_TELA = 600

# Medidas dos objetos em pixels.
LARGURA_REVISOR = 120
ALTURA_REVISOR = 44
LARGURA_CARTAO = 250
ALTURA_CARTAO = 90

# Velocidades em pixels por quadro, considerando 60 FPS no main.py.
VELOCIDADE_REVISOR = 6
VELOCIDADE_CARTAO = 3

# Distância mínima entre os cartões (em pixels).
ESPACAMENTO_CARTOES = 12


def criar_revisor():
    """Retorna um pygame.Rect centralizado próximo à borda inferior."""
    x = (LARGURA_TELA - LARGURA_REVISOR) // 2
    y = ALTURA_TELA - ALTURA_REVISOR - 20
    return pygame.Rect(x, y, LARGURA_REVISOR, ALTURA_REVISOR)


def mover_revisor(revisor, teclas):
    """Move o revisor horizontalmente com setas ou A/D, sem sair da tela."""
    esquerda = teclas[pygame.K_LEFT] or teclas[pygame.K_a]
    direita = teclas[pygame.K_RIGHT] or teclas[pygame.K_d]

    if esquerda and not direita:
        revisor.x -= VELOCIDADE_REVISOR
    elif direita and not esquerda:
        revisor.x += VELOCIDADE_REVISOR

    # Mantém o revisor inteiramente dentro da janela.
    revisor.x = max(0, min(revisor.x, LARGURA_TELA - revisor.width))


def desenhar_revisor(tela, revisor):
    """Desenha o revisor e uma identificação visual simples."""
    azul = (36, 126, 211)
    borda = (171, 224, 255)
    branco = (245, 250, 255)

    pygame.draw.rect(tela, azul, revisor, border_radius=10)
    pygame.draw.rect(tela, borda, revisor, width=2, border_radius=10)

    # Ícone simples de uma pessoa (cabeça e corpo) à esquerda.
    cabeca = (revisor.x + 22, revisor.y + 15)
    pygame.draw.circle(tela, branco, cabeca, 7)

    corpo = pygame.Rect(revisor.x + 12, revisor.y + 24, 20, 12)
    pygame.draw.rect(tela, branco, corpo, border_radius=4)

    # Linhas de identificação à direita, como um crachá.
    pygame.draw.line(
        tela, branco,
        (revisor.x + 46, revisor.y + 16),
        (revisor.right - 12, revisor.y + 16), 3
    )

    pygame.draw.line(
        tela, branco,
        (revisor.x + 46, revisor.y + 27),
        (revisor.right - 28, revisor.y + 27), 3
    )


def criar_cartao(cartao_dados, velocidade=3, cartoes_existentes=None):
    """Cria um cartão sem sobreposição com os cartões informados.
    Passe cartoes_existentes para evitar sobreposições.
    """
    existentes = cartoes_existentes if cartoes_existentes is not None else []
    y = -ALTURA_CARTAO

    while True:
        # Procura todas as posições horizontais que mantêm o espaçamento.
        posicoes_livres = []

        for x in range(LARGURA_TELA - LARGURA_CARTAO + 1):
            candidato = pygame.Rect(
                x, y, LARGURA_CARTAO, ALTURA_CARTAO
            )

            area_de_protecao = candidato.inflate(
                2 * ESPACAMENTO_CARTOES,
                2 * ESPACAMENTO_CARTOES
            )

            if all(
                not area_de_protecao.colliderect(outro["rect"])
                for outro in existentes
            ):
                posicoes_livres.append(x)

        if posicoes_livres:
            x = random.choice(posicoes_livres)
            rect = pygame.Rect(
                x, y, LARGURA_CARTAO, ALTURA_CARTAO
            )

            return {
                "rect": rect,
                "dados": cartao_dados,
                "velocidade": velocidade,
            }

        # Se a faixa de entrada estiver ocupada, posiciona o próximo cartão acima de todos os existentes; não descarta e não sobrepõe cartões.
        y = min(outro["rect"].top for outro in existentes) - (
            ALTURA_CARTAO + ESPACAMENTO_CARTOES
        )


def cartao_mais_proximo(revisor, cartoes):
    """Retorna o cartão visível e ainda não revisado mais próximo, ou None.
    """
    disponiveis = []

    for cartao in cartoes:
        rect = cartao["rect"]

        visivel = rect.bottom > 0 and rect.top < ALTURA_TELA
        nao_revisado = not cartao.get("revisado", False)

        if visivel and nao_revisado:
            disponiveis.append(cartao)

    if not disponiveis:
        return None

    x_revisor, y_revisor = revisor.center

    def distancia_quadrada(cartao):
        x_cartao, y_cartao = cartao["rect"].center

        return (
            (x_cartao - x_revisor) ** 2
            + (y_cartao - y_revisor) ** 2
        )

    return min(disponiveis, key=distancia_quadrada)


def atualizar_cartao(cartao, cartoes_existentes=None):
    """Move o cartão para baixo, evitando alcançar outro cartão à sua frente.

    Sem cartoes_existentes, mantém exatamente o comportamento anterior.
    """
    movimento = cartao["velocidade"]
    rect = cartao["rect"]

    if cartoes_existentes is not None and movimento > 0:
        for outro in cartoes_existentes:
            if outro is cartao:
                continue

            outro_rect = outro["rect"]

            # Só bloqueia se os cartões compartilharem a mesma faixa horizontal.
            na_mesma_faixa = (
                rect.left < outro_rect.right + ESPACAMENTO_CARTOES
                and rect.right > outro_rect.left - ESPACAMENTO_CARTOES
            )

            outro_esta_abaixo = rect.bottom <= outro_rect.top

            if na_mesma_faixa and outro_esta_abaixo:
                distancia_livre = (
                    outro_rect.top - rect.bottom - ESPACAMENTO_CARTOES
                )

                movimento = min(movimento, max(0, distancia_livre))

    rect.y += movimento


def saiu_da_tela(cartao):
    """Retorna True somente após o cartão sair completamente pelo rodapé."""
    return cartao["rect"].top >= ALTURA_TELA


def colidiu(revisor, cartao):
    """Retorna True se o retângulo do revisor intercepta o cartão."""
    return revisor.colliderect(cartao["rect"])
