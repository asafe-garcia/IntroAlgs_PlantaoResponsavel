from src.logica import (
    velocidade_da_rodada,
    venceu,
    usar_revisao,
    recarregar_revisoes,
)

def test_aumentar_velocidade_por_rodada():
    """A velocidades nas rodas 1, 2 e 3 deve ser 3, 4 e 5 respectivamente"""
    assert velocidade_da_rodada(1) == 3
    assert velocidade_da_rodada(2) == 4
    assert velocidade_da_rodada(3) == 5

def test_venceu_minimo_necessario():
    """Deve retornar True para a condição de vitoria minima."""
    assert venceu(2, 70) == True

def test_nao_venceu_semvidas_necessarias():
    """Deve retornar False pois tem pontos, mas não vidas necessarias."""
    assert venceu(0, 100) == False

def test_nao_venceu_sempontos_necessarios():
    """Deve retornar False pois tem vidas, mas não pontos necessarios."""
    assert venceu(3, 69) == False

def test_usar_revisao_gasta_uma_carga():
    """Usar a revisão tira 1 carga."""
    assert usar_revisao(3) == 2


def test_usar_revisao_sem_cargas_continua_zero():
    """Sem cargas, o valor continua 0 (e não None)."""
    assert usar_revisao(0) == 0


def test_recarrega_no_combo_5():
    """No combo 5, ganha 1 carga."""
    assert recarregar_revisoes(2, 5) == 3


def test_nao_recarrega_fora_do_multiplo_de_5():
    """No combo 4, as cargas ficam iguais (e não None)."""
    assert recarregar_revisoes(2, 4) == 2


def test_nao_passa_do_maximo():
    """Com 3 cargas (máximo), não ganha mais, mesmo no combo 5."""
    assert recarregar_revisoes(3, 5) == 3


def test_nao_recarrega_com_combo_zero():
    """Combo 0 não conta como múltiplo de 5."""
    assert recarregar_revisoes(1, 0) == 1


