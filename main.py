"""Ponto de entrada do jogo: janela, loop principal e integração dos módulos.

Responsável: Erick (núcleo e integração).

Este arquivo só junta as partes do grupo:
- logica.py    (Asafe)   -> cartões do JSON, pontos, combo, vidas, rodadas e revisão
- entidades.py (Caio)    -> revisor e cartões que caem
- interface.py (Matheus) -> menu, fundos, HUD, cartões, pausa e fim de jogo
- dados.py     (template) -> leitura e gravação do recorde

O jogo começa no menu, onde o jogador escolhe o ambiente:
tecla 1 = escola, tecla 2 = clínica. Cada ambiente tem fundo e cartões próprios.

Regras:
- o revisor COLETOU o cartão   -> APROVOU a sugestão da IA
- deixou o cartão PASSAR       -> REJEITOU a sugestão da IA
- acerto (aprovar o correto ou rejeitar o incorreto) soma pontos e combo
- coletar um cartão incorreto tira 1 vida e zera o combo
- deixar passar um cartão correto não tira vida, mas zera o combo
- Espaço gasta 1 carga de revisão e mostra se o cartão mais próximo é confiável;
  a cada 5 acertos seguidos o jogador ganha 1 carga de volta
- são 3 rodadas de 8 cartões, e os cartões caem mais rápido a cada rodada
- vence quem termina as 3 rodadas com pelo menos 1 vida e 70% de acertos
A % de confiança aparece no cartão, mas NÃO decide se a resposta está certa.
"""
import os
import random

import pygame

# Os módulos do grupo podem ficar em src/ (padrão do template) ou na raiz.
try:
    from src import logica, entidades, interface, dados
except ImportError:
    import logica
    import entidades
    import interface
    import dados


# ----------------------------------------------------------------------------
# Configurações do núcleo
# ----------------------------------------------------------------------------
LARGURA_TELA = 800
ALTURA_TELA = 600
FPS = 60
TITULO_JOGO = "Plantão Responsável"

# Teclas do menu e o ambiente que cada uma escolhe (o nome é o mesmo do JSON).
# K_KP1 e K_KP2 são o 1 e o 2 do teclado numérico.
AMBIENTES_DO_MENU = {
    pygame.K_1: "escola",
    pygame.K_KP1: "escola",
    pygame.K_2: "clinica",
    pygame.K_KP2: "clinica",
}
VIDAS_INICIAIS = 3
CARGAS_INICIAIS = 3
TOTAL_RODADAS = 3
CARTOES_POR_RODADA = 8
INTERVALO_CARTOES = 120  # quadros entre um cartão e outro (2 s a 60 FPS)
MAX_CARTOES_NA_TELA = 2
DURACAO_AVISO = 180  # quadros que o aviso da última decisão fica na tela (3 s)
DURACAO_AVISO_RODADA = 120  # quadros mostrando "Rodada X de 3" (2 s)

PASTA_RAIZ = os.path.dirname(os.path.abspath(__file__))


def caminho_de_dados(nome_arquivo):
    """Procura o arquivo em dados/ (combinado do grupo) ou data/ (template)."""
    for pasta in ("dados", "data"):
        caminho = os.path.join(PASTA_RAIZ, pasta, nome_arquivo)
        if os.path.exists(caminho):
            return caminho
    return os.path.join(PASTA_RAIZ, "data", nome_arquivo)


# ----------------------------------------------------------------------------
# Estados: menu e partida
# ----------------------------------------------------------------------------
def criar_menu(recorde):
    """Monta o estado do menu inicial (ainda sem ambiente escolhido)."""
    return {"tela": "menu", "recorde": recorde}


def criar_estado(cartoes_do_ambiente, ambiente="escola", recorde=0):
    """Monta o estado de uma partida nova num dicionário."""
    return {
        "tela": "jogo",
        "ambiente": ambiente,
        "pontos": 0,
        "vidas": VIDAS_INICIAIS,
        "combo": 0,
        "cargas": CARGAS_INICIAIS,
        "recorde": recorde,
        "rodada": 1,
        "soltos_na_rodada": 0,  # cartões que já apareceram nesta rodada
        "decididos_na_rodada": 0,  # cartões já coletados ou que passaram nesta rodada
        "aviso_rodada": DURACAO_AVISO_RODADA,  # "Rodada X de 3" no começo da rodada
        "acertos": 0,
        "decisoes": 0,
        "erros": [],  # cartões em que o jogador errou: {texto, aprovou, explicacao}
        "aviso": None,  # resultado da última decisão, mostrado por alguns segundos
        "revisor": entidades.criar_revisor(),
        "direcao": 0,  # para onde o revisor anda: -1 esquerda, 0 parado, 1 direita
        "passo": 0,  # quadros seguidos andando (faz o revisor balançar)
        "cartoes_na_tela": [],
        "baralho": [],
        "todos_cartoes": cartoes_do_ambiente,
        "tempo_proximo": 0,
        "ultima_mensagem": "Pegue = APROVAR | Deixe cair = REJEITAR | Espaço = revisar",
        "pausado": False,
        "fim": False,
        "venceu": False,
    }


def iniciar_partida(cartoes, ambiente, recorde):
    """Começa uma partida no ambiente escolhido.

    Devolve o estado da partida, ou None se o JSON não tiver cartões desse ambiente.
    """
    cartoes_do_ambiente = logica.filtrar_por_ambiente(cartoes, ambiente)
    if len(cartoes_do_ambiente) == 0:
        print("Nenhum cartão do ambiente", ambiente, "foi encontrado no JSON.")
        return None
    return criar_estado(cartoes_do_ambiente, ambiente, recorde)


def sortear_proximo(estado):
    """Tira um cartão do baralho; quando acaba, embaralha tudo de novo."""
    if len(estado["baralho"]) == 0:
        estado["baralho"] = list(estado["todos_cartoes"])
        random.shuffle(estado["baralho"])
    return estado["baralho"].pop()


# ----------------------------------------------------------------------------
# Regras da partida: decisões, rodadas, fim e revisão
# ----------------------------------------------------------------------------
def registrar_decisao(estado, cartao_dados, aprovou):
    """Aplica a decisão do jogador: pontos, combo, vidas, cargas e mensagem."""
    acertou = aprovou == cartao_dados["confiavel"]

    # Resumo para a tela final: taxa de acertos e os cartões errados.
    estado["decisoes"] += 1
    if acertou:
        estado["acertos"] += 1
    else:
        estado["erros"].append({
            "texto": cartao_dados["texto"],
            "aprovou": aprovou,
            "explicacao": cartao_dados["explicacao"],
        })

    # Aviso na tela com o resultado e o motivo.
    estado["aviso"] = {
        "acertou": acertou,
        "aprovou": aprovou,
        "explicacao": cartao_dados["explicacao"],
        "tempo": DURACAO_AVISO,
    }

    estado["pontos"], estado["combo"] = logica.calcular_pontos(
        estado["pontos"], estado["combo"], acertou
    )
    # A cada 5 acertos seguidos, o jogador ganha 1 carga de revisão de volta.
    if acertou:
        estado["cargas"] = logica.recarregar_revisoes(estado["cargas"], estado["combo"])

    # Só perde vida quem APROVA (coleta) um cartão incorreto.
    # Deixar passar um cartão correto só zera o combo (feito em calcular_pontos).
    if aprovou and not acertou:
        estado["vidas"] = logica.perder_vida(estado["vidas"])

    acao = "Aprovou" if aprovou else "Rejeitou"
    resultado = "certo" if acertou else "errado"
    estado["ultima_mensagem"] = f"{acao} ({resultado}): {cartao_dados['explicacao']}"

    estado["decididos_na_rodada"] += 1
    if estado["vidas"] <= 0:
        encerrar_partida(estado)
    elif estado["decididos_na_rodada"] >= CARTOES_POR_RODADA:
        terminar_rodada(estado)


def terminar_rodada(estado):
    """Passa para a próxima rodada ou encerra a partida depois da última."""
    if estado["rodada"] >= TOTAL_RODADAS:
        encerrar_partida(estado)
        return
    estado["rodada"] += 1
    estado["soltos_na_rodada"] = 0
    estado["decididos_na_rodada"] = 0
    estado["aviso_rodada"] = DURACAO_AVISO_RODADA
    estado["tempo_proximo"] = 0


def encerrar_partida(estado):
    """Decide vitória ou derrota e salva o recorde se ele foi batido."""
    taxa = interface.taxa_de_acertos(estado["acertos"], estado["decisoes"])
    estado["venceu"] = logica.venceu(estado["vidas"], taxa)
    estado["fim"] = True

    if estado["pontos"] > estado["recorde"]:
        estado["recorde"] = estado["pontos"]
        dados.salvar_recorde(caminho_de_dados("recorde.txt"), estado["recorde"])


def revisar(estado):
    """Espaço: gasta 1 carga e revela se o cartão mais próximo é confiável."""
    if estado["cargas"] <= 0:
        estado["ultima_mensagem"] = "Sem cargas de revisão! Acerte 5 seguidas para recarregar"
        return

    # O Caio devolve o cartão visível e ainda não revisado mais perto do revisor.
    alvo = entidades.cartao_mais_proximo(estado["revisor"], estado["cartoes_na_tela"])
    if alvo is None:
        estado["ultima_mensagem"] = "Nenhum cartão para revisar agora"
        return

    estado["cargas"] = logica.usar_revisao(estado["cargas"])
    alvo["revisado"] = True  # o desenhar_cartao do Matheus mostra a marca
    if alvo["dados"]["confiavel"]:
        estado["ultima_mensagem"] = "Revisão: esse cartão é CONFIÁVEL"
    else:
        estado["ultima_mensagem"] = "Revisão: esse cartão NÃO é confiável"


# ----------------------------------------------------------------------------
# As três etapas do loop: eventos, atualização e desenho
# ----------------------------------------------------------------------------
def processar_eventos(estado, cartoes):
    """Trata as teclas e o botão de fechar a janela.

    - ESC ou fechar a janela: sai do jogo.
    - No menu: 1 (escola) ou 2 (clínica) começa a partida.
    - Jogando: P pausa/continua e Espaço revisa o cartão mais próximo.
    - No fim de jogo: Enter/R joga de novo no mesmo ambiente; M volta ao menu.

    'cartoes' é a lista com os cartões de todos os ambientes.
    Devolve (rodando, estado).
    """
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            return False, estado
        if evento.type != pygame.KEYDOWN:
            continue
        if evento.key == pygame.K_ESCAPE:
            return False, estado

        if estado["tela"] == "menu":
            if evento.key in AMBIENTES_DO_MENU:
                partida = iniciar_partida(
                    cartoes, AMBIENTES_DO_MENU[evento.key], estado["recorde"]
                )
                if partida is not None:
                    estado = partida
        elif estado["fim"]:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_r):
                estado = criar_estado(
                    estado["todos_cartoes"], estado["ambiente"], estado["recorde"]
                )
            elif evento.key == pygame.K_m:
                estado = criar_menu(estado["recorde"])
        else:
            if evento.key == pygame.K_p:
                estado["pausado"] = not estado["pausado"]
            elif evento.key == pygame.K_SPACE and not estado["pausado"]:
                revisar(estado)
    return True, estado


def atualizar(estado):
    """Atualiza um quadro: move o revisor, solta e derruba cartões, colisões."""
    if estado["tela"] != "jogo" or estado["fim"] or estado["pausado"]:
        return

    # O aviso da última decisão some depois de DURACAO_AVISO quadros.
    if estado["aviso"] is not None:
        estado["aviso"]["tempo"] -= 1
        if estado["aviso"]["tempo"] <= 0:
            estado["aviso"] = None

    teclas = pygame.key.get_pressed()
    x_antes = estado["revisor"].x
    entidades.mover_revisor(estado["revisor"], teclas)

    # A direção sai do quanto o revisor andou (encostado na borda, fica de frente).
    deslocamento = estado["revisor"].x - x_antes
    if deslocamento > 0:
        estado["direcao"] = 1
    elif deslocamento < 0:
        estado["direcao"] = -1
    else:
        estado["direcao"] = 0

    # Andando, o passo avança e o revisor balança; parado, volta ao zero.
    if deslocamento != 0:
        estado["passo"] += 1
    else:
        estado["passo"] = 0

    # Enquanto aparece "Rodada X de 3", nenhum cartão cai.
    if estado["aviso_rodada"] > 0:
        estado["aviso_rodada"] -= 1
        return

    # Solta um cartão novo de tempos em tempos, até 8 por rodada.
    # A velocidade depende da rodada (Asafe) e o Caio evita sobrepor cartões.
    estado["tempo_proximo"] -= 1
    pode_soltar = (
        estado["tempo_proximo"] <= 0
        and estado["soltos_na_rodada"] < CARTOES_POR_RODADA
        and len(estado["cartoes_na_tela"]) < MAX_CARTOES_NA_TELA
    )
    if pode_soltar:
        dados_cartao = sortear_proximo(estado)
        velocidade = logica.velocidade_da_rodada(estado["rodada"])
        cartao = entidades.criar_cartao(dados_cartao, velocidade, estado["cartoes_na_tela"])
        estado["cartoes_na_tela"].append(cartao)
        estado["soltos_na_rodada"] += 1
        estado["tempo_proximo"] = INTERVALO_CARTOES

    # Percorre uma cópia da lista para poder remover durante o laço
    for cartao in list(estado["cartoes_na_tela"]):
        entidades.atualizar_cartao(cartao, estado["cartoes_na_tela"])

        if entidades.colidiu(estado["revisor"], cartao):
            estado["cartoes_na_tela"].remove(cartao)
            registrar_decisao(estado, cartao["dados"], aprovou=True)
        elif entidades.saiu_da_tela(cartao):
            estado["cartoes_na_tela"].remove(cartao)
            registrar_decisao(estado, cartao["dados"], aprovou=False)

        # A partida ou a rodada pode ter acabado dentro de registrar_decisao.
        if estado["fim"] or estado["aviso_rodada"] > 0:
            break


def desenhar_aviso_rodada(tela, rodada):
    """Mostra "Rodada X de 3" no meio da tela no começo de cada rodada."""
    caixa = pygame.Rect(0, 0, 320, 80)
    caixa.center = (tela.get_width() // 2, tela.get_height() // 2 - 40)
    pygame.draw.rect(tela, interface.FIM_PAINEL, caixa, border_radius=14)
    pygame.draw.rect(tela, interface.HUD_TEXTO, caixa, width=2, border_radius=14)
    texto = interface.pegar_fonte(36, negrito=True).render(
        f"Rodada {rodada} de {TOTAL_RODADAS}", True, interface.COMBO_DESTAQUE
    )
    tela.blit(texto, texto.get_rect(center=caixa.center))


def desenhar(tela, estado):
    """Desenha o menu ou a partida.

    Na partida, a ordem é: fundo, aviso, cartões, revisor, HUD e, por cima,
    o aviso de rodada, a pausa ou o fim de jogo.
    O aviso vem antes dos cartões para nunca esconder um cartão caindo.
    No fim de jogo os cartões não são desenhados, para não aparecerem
    pedaços deles atrás do painel final.
    """
    if estado["tela"] == "menu":
        interface.desenhar_menu(tela, estado["recorde"])
        pygame.display.flip()
        return

    interface.desenhar_fundo(tela, estado["ambiente"])

    if not estado["fim"]:
        aviso = estado["aviso"]
        if aviso is not None:
            interface.desenhar_aviso_decisao(
                tela, aviso["acertou"], aviso["aprovou"], aviso["explicacao"], aviso["tempo"]
            )
        for cartao in estado["cartoes_na_tela"]:
            interface.desenhar_cartao(
                tela, cartao["rect"], cartao["dados"], cartao.get("revisado", False)
            )

    interface.desenhar_revisor(
        tela, estado["revisor"], estado["ambiente"], estado["direcao"], estado["passo"]
    )
    interface.desenhar_hud(
        tela, estado["pontos"], estado["vidas"], estado["combo"],
        rodada=estado["rodada"], cargas=estado["cargas"], recorde=estado["recorde"],
    )

    if estado["fim"]:
        interface.desenhar_fim_de_jogo(
            tela, estado["pontos"],
            venceu=estado["venceu"],
            acertos=estado["acertos"],
            total=estado["decisoes"],
            erros=estado["erros"],
        )
    elif estado["pausado"]:
        interface.desenhar_pausa(tela)
    elif estado["aviso_rodada"] > 0:
        desenhar_aviso_rodada(tela, estado["rodada"])

    pygame.display.flip()


def atualizar_titulo(estado):
    """Mostra rodada, pontos, vidas e o resultado da última ação no título."""
    if estado["tela"] == "menu":
        pygame.display.set_caption(
            f"{TITULO_JOGO} | Escolha o ambiente: 1 = Escola, 2 = Clínica"
            f" | Recorde: {estado['recorde']}"
        )
        return
    pygame.display.set_caption(
        f"{TITULO_JOGO} | Rodada {estado['rodada']}/{TOTAL_RODADAS}"
        f" | Pontos: {estado['pontos']} | Vidas: {estado['vidas']}"
        f" | Revisões: {estado['cargas']} | {estado['ultima_mensagem']}"
    )


# ----------------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------------
def executar_jogo():
    """Abre a janela no menu e roda o loop principal até o jogador sair."""
    cartoes = logica.carregar_cartoes(caminho_de_dados("cartoes.json"))
    if len(cartoes) == 0:
        print("Nenhum cartão foi encontrado em", caminho_de_dados("cartoes.json"))
        return
    recorde = dados.carregar_recorde(caminho_de_dados("recorde.txt"))

    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)
    relogio = pygame.time.Clock()

    estado = criar_menu(recorde)
    rodando = True
    while rodando:
        relogio.tick(FPS)
        rodando, estado = processar_eventos(estado, cartoes)
        atualizar(estado)
        desenhar(tela, estado)
        atualizar_titulo(estado)

    pygame.quit()


if __name__ == "__main__":
    executar_jogo()