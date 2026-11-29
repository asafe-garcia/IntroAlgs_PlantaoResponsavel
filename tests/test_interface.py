import pygame

from src.interface import linhas_dos_erros, pegar_fonte, quebrar_texto, taxa_de_acertos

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
    assert linhas == ["• Viés", "• Plágio"]


def test_linhas_dos_erros_respeita_limite():
    """Quando não cabe tudo, a lista para no limite e avisa o que sobrou."""
    fonte = pegar_fonte(15)
    erros = [f"Erro número {i}" for i in range(10)]
    linhas = linhas_dos_erros(erros, fonte, 500, 4)
    assert len(linhas) == 4
    assert linhas[-1] == "... e mais 7 erro(s)"
