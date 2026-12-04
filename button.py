import pygame

#cores
azul_escuro = (25, 25, 100)
dourado = (240, 190, 50)
dourado_escuro = (180, 130, 20)
cinza_claro = (240, 240, 250)
cinza_escuro = (160, 160, 185)

def criar_botoes_iniciais(largura):
    """Retorna os botoes jogar, loja e som"""
    botao_jogar = pygame.Rect(0, 0, 150, 150)
    botao_jogar.center = (largura // 2, 385)
    
    botao_loja = pygame.Rect(0, 0, 150, 150)
    botao_loja.center = (largura // 2, 556)
    
    botao_som = pygame.Rect(largura - 120, 30, 85, 85)

    return botao_jogar, botao_loja, botao_som

def criar_botoes_modo(largura):
    """Retorna os botoes de 1 jogador (contra o NPC) e 2 jogadores"""
    botao_1p = pygame.Rect(0, 0, 210, 150)
    botao_1p.center = (largura // 2 - 118, 385)

    botao_2p = pygame.Rect(0, 0, 210, 150)
    botao_2p.center = (largura // 2 + 118, 385)

    return botao_1p, botao_2p

def desenhar_botao_seta(tela, botao, mouse, icone):
    if botao.collidepoint(mouse):
        cor = cinza_escuro
    else:
        cor = cinza_claro
    pygame.draw.rect(tela, cor, botao, border_radius=16)
    tela.blit(icone, icone.get_rect(center=botao.center))

def criar_botoes_mapas(largura, altura):
    """Retornara os botoes necessarios para a escolha dos mapas, voltar, avancar, aleatorio, som"""
    botao_voltar = pygame.Rect(30, 24, 80, 80)
    botao_som = pygame.Rect(largura - 110, 24, 80, 80)

    botao_aleatorio = pygame.Rect(0, 0, 300, 70)
    botao_aleatorio.center = (largura // 2, 631)

    botao_avancar = pygame.Rect(0, 0, 80, 80)
    botao_avancar.center = (largura // 2, altura - 60)

    return botao_voltar, botao_som, botao_aleatorio, botao_avancar

def desenhar_botao_dourado(tela, botao, mouse, texto):
    if botao.collidepoint(mouse):
        cor = dourado_escuro
    else:
        cor = dourado
    pygame.draw.rect(tela, cor, botao, border_radius=15)
    pygame.draw.rect(tela, azul_escuro, botao, 5, border_radius=15)
    tela.blit(texto, texto.get_rect(center=botao.center))

#------------botoes pausa--------------
def criar_botao_pausa(largura):
    """Retorna o botao de pausa no canto superior direito da partida"""
    return pygame.Rect(largura - 110, 24, 80, 80)

def desenhar_botao_pausa(tela, botao, mouse):
    #botao com o simbolo de pausa (duas barras)
    if botao.collidepoint(mouse):
        cor = cinza_escuro
    else:
        cor = cinza_claro
    pygame.draw.rect(tela, cor, botao, border_radius=16)
    pygame.draw.rect(tela, azul_escuro, (botao.centerx - 14, botao.centery - 16, 10, 32), border_radius=3)
    pygame.draw.rect(tela, azul_escuro, (botao.centerx + 4, botao.centery - 16, 10, 32), border_radius=3)

def criar_botoes_pausa(largura, altura):
    """Retorna os botoes continuar e sair do menu de pausa"""
    botao_continuar = pygame.Rect(0, 0, 418, 92)
    botao_continuar.center = (largura // 2, altura // 2 + 30)

    botao_sair = pygame.Rect(0, 0, 418, 92)
    botao_sair.center = (largura // 2, altura // 2 + 140)

    return botao_continuar, botao_sair

#---------botoes loja------------
branco = (255, 255, 255)
preto_borda = (30, 30, 45)
vermelho = (220, 40, 50)
vermelho_escuro = (170, 25, 35)
verde = (60, 190, 80)
verde_hover = (40, 150, 60)
verde_sombra = (30, 110, 45)
cinza_botao = (150, 150, 155)
cinza_botao_sombra = (95, 95, 100)

def criar_botoes_loja(largura, altura):
    """Retorna os botoes voltar, fechar e comprar e a area do card grande (popup)"""
    botao_voltar = pygame.Rect(30, 24, 80, 80)

    area_popup = pygame.Rect(0, 0, 412, 682)
    area_popup.midtop = (largura // 2, 98)

    botao_fechar = pygame.Rect(0, 0, 48, 48)
    botao_fechar.center = (area_popup.right - 4, area_popup.top + 6)

    botao_comprar = pygame.Rect(0, 0, 320, 78)
    botao_comprar.center = (largura // 2, area_popup.top + 621)

    return botao_voltar, botao_fechar, botao_comprar, area_popup

def desenhar_botao_fechar(tela, botao, mouse):
    #bolinha vermelha com um X branco (fica mais escura com o mouse em cima)
    if botao.collidepoint(mouse):
        cor = vermelho_escuro
    else:
        cor = vermelho
    x = botao.centerx
    y = botao.centery
    pygame.draw.circle(tela, cor, botao.center, 24)
    pygame.draw.circle(tela, branco, botao.center, 24, 3)
    pygame.draw.line(tela, branco, (x - 9, y - 9), (x + 9, y + 9), 5)
    pygame.draw.line(tela, branco, (x - 9, y + 9), (x + 9, y - 9), 5)

def desenhar_botao_comprar(tela, botao, mouse, texto, ativo):
    #verde se da pra comprar, cinza se nao da (o texto ja vem pronto)
    if ativo:
        if botao.collidepoint(mouse):
            cor = verde_hover
        else:
            cor = verde
        cor_sombra = verde_sombra
    else:
        cor = cinza_botao
        cor_sombra = cinza_botao_sombra

    pygame.draw.rect(tela, cor_sombra, botao.move(0, 6), border_radius=18)
    pygame.draw.rect(tela, cor, botao, border_radius=18)
    pygame.draw.rect(tela, preto_borda, botao, 5, border_radius=18)
    tela.blit(texto, texto.get_rect(center=botao.center))

#------------botoes tela resultado-----------
cinza_hover_branco = (215, 215, 225)    #cor que sera utilizada

def criar_botoes_resultado(largura, altura):
    """Retorna os botoes jogar novamente e tela inicial"""
    botao_jogar_novamente = pygame.Rect(0, 0, 418, 92)
    botao_jogar_novamente.center = (largura // 2 - 235, altura - 82)

    botao_tela_inicial = pygame.Rect(0, 0, 418, 92)
    botao_tela_inicial.center = (largura // 2 + 235, altura - 82)

    return botao_jogar_novamente, botao_tela_inicial

def desenhar_botao_resultado(tela, botao, mouse, texto, cor, cor_hover):
    #botao com sombra embaixo; fica mais escuro com o mouse em cima
    if botao.collidepoint(mouse):
        cor_atual = cor_hover
    else:
        cor_atual = cor
    pygame.draw.rect(tela, preto_borda, botao.move(0, 6), border_radius=22)
    pygame.draw.rect(tela, cor_atual, botao, border_radius=22)
    pygame.draw.rect(tela, preto_borda, botao, 5, border_radius=22)
    tela.blit(texto, texto.get_rect(center=botao.center))