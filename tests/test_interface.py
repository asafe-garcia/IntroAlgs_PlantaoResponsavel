import pygame

from src.interface import (
    limitar_linhas,
    linhas_dos_erros,
    pegar_fonte,
    quebrar_texto,
    taxa_de_acertos,
)

pygame.font.init()


def test_quebrar_texto_curto_fica_em_uma_linha():
    """Um texto que cabe na largura deve continuar em uma linha só."""
    fonte = pegar_fonte(15)
    assert quebrar_texto("Revisar a nota", fonte, 500) == ["Revisar a nota"]


def test_quebrar_texto_longo_respeita_a_largura():
    """Cada linha deve caber na largura e nenhuma palavra pode se perder."""
    fonte = pegar_fonte(15)
    texto = "Aluno com dificuldade em frações: recomendar exercícios de reforço"
    linhas = quebrar_texto(texto, fonte, 150)
    assert len(linhas) > 1
    for linha in linhas:
        assert fonte.size(linha)[0] <= 150
    assert " ".join(linhas) == texto


def test_quebrar_texto_vazio():
    """Texto vazio não deve gerar nenhuma linha."""
    assert quebrar_texto("", pegar_fonte(15), 200) == []


def test_taxa_de_acertos():
    """A taxa é a porcentagem arredondada; sem decisões, é 0."""
    assert taxa_de_acertos(7, 10) == 70
    assert taxa_de_acertos(2, 3) == 67
    assert taxa_de_acertos(0, 0) == 0


def test_linhas_dos_erros_remove_repetidos():
    """A mesma explicação deve aparecer uma vez só, com marcador."""
    fonte = pegar_fonte(15)
    linhas = linhas_dos_erros(["Viés", "Viés", "Plágio"], fonte, 500, 10)
    assert linhas == [("• Viés", "explicacao"), ("• Plágio", "explicacao")]


def test_linhas_dos_erros_mostra_cartao_e_decisao():
    """Com o dicionário do erro, aparece a decisão, o cartão e depois a explicação."""
    fonte = pegar_fonte(15)
    erro = {"texto": "Nota 9,5 para redação copiada", "aprovou": True,
            "explicacao": "A IA não detectou o plágio."}
    linhas = linhas_dos_erros([erro, dict(erro)], fonte, 500, 10)
    assert linhas == [
        ("• Aprovou: Nota 9,5 para redação copiada", "cartao"),
        ("A IA não detectou o plágio.", "explicacao"),
    ]
    rejeitado = dict(erro, aprovou=False)
    assert linhas_dos_erros([rejeitado], fonte, 500, 10)[0][0].startswith("• Rejeitou:")


def test_linhas_dos_erros_respeita_limite():
    """Quando não cabe tudo, a lista para no limite e avisa o que sobrou."""
    fonte = pegar_fonte(15)
    erros = [f"Erro número {i}" for i in range(10)]
    linhas = linhas_dos_erros(erros, fonte, 500, 4)
    assert len(linhas) == 4
    assert linhas[-1] == ("... e mais 7 erro(s)", "aviso")


def test_quebrar_texto_parte_palavra_maior_que_a_linha():
    """Uma palavra maior que a largura é dividida e nenhuma linha passa do limite."""
    fonte = pegar_fonte(15)
    palavra = "a" * 80
    linhas = quebrar_texto("Oi " + palavra, fonte, 120)
    assert len(linhas) > 2
    for linha in linhas:
        assert fonte.size(linha)[0] <= 120
    assert "".join(linhas).replace(" ", "") == "Oi" + palavra


def test_limitar_linhas_reticencias_cabem_na_largura():
    """A última linha termina em "..." e, mesmo assim, cabe na largura."""
    fonte = pegar_fonte(15)
    texto = "Uma sugestão bem comprida que precisa de muitas linhas para caber " * 3
    linhas = limitar_linhas(quebrar_texto(texto, fonte, 200), fonte, 200, 2)
    assert len(linhas) == 2
    assert linhas[-1].endswith("...")
    for linha in linhas:
        assert fonte.size(linha)[0] <= 200


def test_limitar_linhas_sem_excesso_nao_muda_nada():
    """Se o texto já cabe, as linhas voltam iguais e sem "..."."""
    fonte = pegar_fonte(15)
    assert limitar_linhas(["Linha curta"], fonte, 200, 2) == ["Linha curta"]


def test_balanco_do_passo_parado_e_andando():
    """Parado não balança; andando, desce no máximo 3 px e inclina até 4 graus."""
    from src.interface import BALANCO_ALTURA, BALANCO_ANGULO, balanco_do_passo

    assert balanco_do_passo(0) == (0, 0)
    for passo in range(1, 200):
        descida, angulo = balanco_do_passo(passo)
        assert 0 <= descida <= BALANCO_ALTURA
        assert -BALANCO_ANGULO <= angulo <= BALANCO_ANGULO
