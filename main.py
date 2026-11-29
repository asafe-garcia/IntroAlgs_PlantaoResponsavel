"""Ponto de entrada do jogo: janela, loop principal e integração dos módulos.

Responsável: Erick (núcleo e integração).

Este arquivo só junta as partes do grupo:
- logica.py    (Asafe)    -> cartões do JSON, pontos, combo e vidas
- entidades.py (Caio) -> revisor e cartões que caem
- interface.py (Matheus) -> menu, fundos, HUD, cartões e tela de fim de jogo

O jogo começa no menu, onde o jogador escolhe o ambiente:
tecla 1 = escola, tecla 2 = clínica. Cada ambiente tem fundo e cartões próprios.

Regras:
- o revisor COLETOU o cartão   -> APROVOU a sugestão da IA
- deixou o cartão PASSAR       -> REJEITOU a sugestão da IA
- acerto (aprovar o correto ou rejeitar o incorreto) soma pontos e combo
- coletar um cartão incorreto tira 1 vida e zera o combo
- deixar passar um cartão correto não tira vida, mas zera o combo
A % de confiança aparece no cartão, mas NÃO decide se a resposta está certa.
"""
import os
import random

import pygame

# Os módulos do grupo podem ficar em src/ (padrão do template) ou na raiz.
try:
    from src import logica, entidades, interface
except ImportError:
    import logica
    import entidades
    import interface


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
INTERVALO_CARTOES = 150  # quadros entre um cartão e outro (2,5 s a 60 FPS)
MAX_CARTOES_NA_TELA = 2
DURACAO_AVISO = 180  # quadros que o aviso da última decisão fica na tela (3 s)

PASTA_RAIZ = os.path.dirname(os.path.abspath(__file__))


def caminho_dos_cartoes():
    """Procura o JSON em dados/ (combinado do grupo) ou data/ (template)."""
    for pasta in ("dados", "data"):
        caminho = os.path.join(PASTA_RAIZ, pasta, "cartoes.json")
        if os.path.exists(caminho):
            return caminho
    return os.path.join(PASTA_RAIZ, "dados", "cartoes.json")


# ----------------------------------------------------------------------------
# Estados: menu e partida
# ----------------------------------------------------------------------------
def criar_menu():
    """Monta o estado do menu inicial (ainda sem ambiente escolhido)."""
    return {"tela": "menu"}


def criar_estado(cartoes_do_ambiente, ambiente="escola"):
    """Monta o estado de uma partida nova num dicionário."""
    return {
        "tela": "jogo",
        "ambiente": ambiente,
        "pontos": 0,
        "vidas": VIDAS_INICIAIS,
        "combo": 0,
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
        "ultima_mensagem": "Pegue = APROVAR | Deixe cair = REJEITAR",
        "fim": False,
    }


def iniciar_partida(cartoes, ambiente):
    """Começa uma partida no ambiente escolhido.

    Devolve o estado da partida, ou None se o JSON não tiver cartões desse ambiente.
    """
    cartoes_do_ambiente = logica.filtrar_por_ambiente(cartoes, ambiente)
    if len(cartoes_do_ambiente) == 0:
        print("Nenhum cartão do ambiente", ambiente, "foi encontrado no JSON.")
        return None
    return criar_estado(cartoes_do_ambiente, ambiente)


def sortear_proximo(estado):
    """Tira um cartão do baralho; quando acaba, embaralha tudo de novo."""
    if len(estado["baralho"]) == 0:
        estado["baralho"] = list(estado["todos_cartoes"])
        random.shuffle(estado["baralho"])
    return estado["baralho"].pop()


def registrar_decisao(estado, cartao_dados, aprovou):
    """Aplica a decisão do jogador: pontos, combo, vidas e mensagem."""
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
    # Só perde vida quem APROVA (coleta) um cartão incorreto.
    # Deixar passar um cartão correto só zera o combo (feito em calcular_pontos).
    if aprovou and not acertou:
        estado["vidas"] = logica.perder_vida(estado["vidas"])

    acao = "Aprovou" if aprovou else "Rejeitou"
    resultado = "certo" if acertou else "errado"
    estado["ultima_mensagem"] = f"{acao} ({resultado}): {cartao_dados['explicacao']}"

    if estado["vidas"] <= 0:
        estado["fim"] = True


# ----------------------------------------------------------------------------
# As três etapas do loop: eventos, atualização e desenho
# ----------------------------------------------------------------------------
def processar_eventos(estado, cartoes):
    """Trata as teclas e o botão de fechar a janela.

    - ESC ou fechar a janela: sai do jogo.
    - No menu: 1 (escola) ou 2 (clínica) começa a partida.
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
                partida = iniciar_partida(cartoes, AMBIENTES_DO_MENU[evento.key])
                if partida is not None:
                    estado = partida
        elif estado["fim"]:
            if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_r):
                estado = criar_estado(estado["todos_cartoes"], estado["ambiente"])
            elif evento.key == pygame.K_m:
                estado = criar_menu()
    return True, estado


def atualizar(estado):
    """Atualiza um quadro: move o revisor, solta e derruba cartões, colisões."""
    if estado["tela"] != "jogo" or estado["fim"]:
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

    # Solta um cartão novo de tempos em tempos
    estado["tempo_proximo"] -= 1
    if estado["tempo_proximo"] <= 0 and len(estado["cartoes_na_tela"]) < MAX_CARTOES_NA_TELA:
        dados = sortear_proximo(estado)
        estado["cartoes_na_tela"].append(entidades.criar_cartao(dados))
        estado["tempo_proximo"] = INTERVALO_CARTOES

    # Percorre uma cópia da lista para poder remover durante o laço
    for cartao in list(estado["cartoes_na_tela"]):
        entidades.atualizar_cartao(cartao)

        if entidades.colidiu(estado["revisor"], cartao):
            registrar_decisao(estado, cartao["dados"], aprovou=True)
            estado["cartoes_na_tela"].remove(cartao)
        elif entidades.saiu_da_tela(cartao):
            registrar_decisao(estado, cartao["dados"], aprovou=False)
            estado["cartoes_na_tela"].remove(cartao)

        if estado["fim"]:
            break


def desenhar(tela, estado):
    """Desenha o menu ou a partida.

    Na partida, a ordem é: fundo, aviso, cartões, revisor, HUD e fim de jogo.
    O aviso vem antes dos cartões para nunca esconder um cartão caindo.
    No fim de jogo os cartões não são desenhados, para não aparecerem
    pedaços deles atrás do painel final.
    """
    if estado["tela"] == "menu":
        interface.desenhar_menu(tela)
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
            interface.desenhar_cartao(tela, cartao["rect"], cartao["dados"])

    interface.desenhar_revisor(
        tela, estado["revisor"], estado["ambiente"], estado["direcao"], estado["passo"]
    )
    interface.desenhar_hud(tela, estado["pontos"], estado["vidas"], estado["combo"])

    if estado["fim"]:
        interface.desenhar_fim_de_jogo(
            tela, estado["pontos"],
            acertos=estado["acertos"],
            total=estado["decisoes"],
            erros=estado["erros"],
        )

    pygame.display.flip()


def atualizar_titulo(estado):
    """Mostra pontos, vidas e o resultado da última decisão no título."""
    if estado["tela"] == "menu":
        pygame.display.set_caption(f"{TITULO_JOGO} | Escolha o ambiente: 1 = Escola, 2 = Clínica")
        return
    pygame.display.set_caption(
        f"{TITULO_JOGO} | Pontos: {estado['pontos']} | Vidas: {estado['vidas']}"
        f" | {estado['ultima_mensagem']}"
    )


# ----------------------------------------------------------------------------
# Programa principal
# ----------------------------------------------------------------------------
def executar_jogo():
    """Abre a janela no menu e roda o loop principal até o jogador sair."""
    cartoes = logica.carregar_cartoes(caminho_dos_cartoes())
    if len(cartoes) == 0:
        print("Nenhum cartão foi encontrado em", caminho_dos_cartoes())
        return

    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)
    relogio = pygame.time.Clock()

    estado = criar_menu()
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
