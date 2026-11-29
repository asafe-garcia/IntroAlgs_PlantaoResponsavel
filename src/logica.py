"""Regras do jogo Plantão Responsável: cartões, pontos, combo e vidas."""

import json

def perder_vida(vidas):
    """Tira uma vida do jogador e retorna as vidas"""
    return vidas - 1

def calcular_pontos(pontos, combo, acertou):
    """Atualiza pontos e combo depois de uma decisão do jogador.

    Se acertou, soma 10 pontos e aumenta o combo em 1.
    Se errou, mantém os pontos e zera o combo.
    Retorna pontos e combo.
    """
    if acertou:
        pontos += 10
        combo += 1
    else:
        combo = 0

    return pontos,combo

def carregar_cartoes(caminho):
    """Lê o arquivo JSON e devolve a lista de cartões (lista de dicionários).

    Se o arquivo não existir, devolve uma lista vazia.
    """
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except FileNotFoundError:
        return []

def filtrar_por_ambiente(cartoes, ambiente):
    """Devolve só os cartões do ambiente pedido ('escola' ou 'clinica')."""
    cartoes_filtrados = []
    for cartao in cartoes:
        if cartao["ambiente"] == ambiente:
            cartoes_filtrados.append(cartao)

    return cartoes_filtrados

def velocidade_da_rodada(rodada):
    """Devolve 3, 4 e 5 para as rodadas 1, 2 e 3 respectivamente"""
    if rodada == 1:
        return 3
    elif rodada == 2:
        return 4
    elif rodada == 3:
        return 5
    else:
        return 3 + (rodada - 1)

def venceu(vidas, taxa):
    """Devolve true caso tenha vidas e taxa >= 70"""
    if vidas > 0 and taxa >= 70:
        return True
    return False

def usar_revisao(cargas):
    """Devolve a quantidade de cargas após o uso de uma carga"""
    if cargas > 0:
        return cargas - 1
    return cargas

def recarregar_revisoes(cargas, combo):
    """Devolve a quantidade de cargas após 5 acertos seguidos que acrescenta uma carga"""
    if (cargas < 3 and combo % 5 == 0 and combo > 0):
        return cargas + 1
    return cargas




    