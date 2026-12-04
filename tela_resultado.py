import pygame
import functions
from functions import carregar_fundo, carregar_personagem, criar_texto_contorno
from functions import descobrir_vencedor, desenhar_faixa
from button import criar_botoes_resultado, desenhar_botao_resultado

#cores
branco = (255, 255, 255)
amarelo = (255, 215, 0)
preto_borda = (30, 30, 45)
azul_texto = (30, 55, 160)
verde = (60, 190, 80)
verde_hover = (40, 150, 60)
cinza_hover = (215, 215, 225)

#IMAGENS
arquivo_fundo = "cenarios/imagem_resultado.png"

#MÚSICA
arquivo_musica = "music/musica_resultado.mp3"

def tela_resultado(tela, placar, jogador1, jogador2, contra_npc=False):
    largura = tela.get_width()
    altura = tela.get_height()
    relogio = pygame.time.Clock()
    meio = largura // 2

    #fontes
    fonte_titulo = pygame.font.SysFont("arial", 84, bold=True)
    fonte_faixa = pygame.font.SysFont("arial", 26, bold=True)
    fonte_botao = pygame.font.SysFont("arial", 30, bold=True)
    fonte_x = pygame.font.SysFont("arial", 96, bold=True)

    #botoes
    botao_jogar_novamente, botao_tela_inicial = criar_botoes_resultado(largura, altura)
    texto_jogar_novamente = criar_texto_contorno("JOGAR NOVAMENTE", fonte_botao, branco, preto_borda, 2)
    texto_tela_inicial = fonte_botao.render("TELA INICIAL", True, azul_texto)

    fundo = carregar_fundo(arquivo_fundo, largura, altura)
    vencedor = descobrir_vencedor(placar)
    nome_j2 = "NPC" if contra_npc else "JOGADOR 2"

    #prepara as imagens e os textos de acordo com o resultado
    if vencedor == 0:
        titulo = "EMPATE!"
        #jogador 1 na esquerda olhando para a direita, jogador 2 na direita olhando para a esquerda
        imagem_1 = carregar_personagem(jogador1 + ".png", 370, False)
        imagem_2 = carregar_personagem(jogador2 + ".png", 370, True)
        texto_x = criar_texto_contorno("X", fonte_x, branco, preto_borda, 4)
        faixa_1 = fonte_faixa.render("JOGADOR 1", True, preto_borda)
        faixa_2 = fonte_faixa.render(nome_j2, True, preto_borda)
    else:
        titulo = ("JOGADOR 1" if vencedor == 1 else nome_j2) + " GANHOU!"
        if vencedor == 1:
            nome_vencedor = jogador1
        else:
            nome_vencedor = jogador2
        imagem_vencedor = carregar_personagem(nome_vencedor + ".png", 420, False)
        faixa_campeao = fonte_faixa.render("CAMPEÃO", True, preto_borda)

    texto_titulo = criar_texto_contorno(titulo, fonte_titulo, amarelo, preto_borda, 5)  #titulo criado no mesmo canto independente de quem ganha ou perde

    #musica da tela de resultado:
    functions.tocar_musica_resultado(arquivo_musica)

    while True:
        mouse = pygame.mouse.get_pos()

        #eventos
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair"
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if botao_jogar_novamente.collidepoint(evento.pos):
                    functions.tocar_musica_menu()   #a tela de personagens nao liga a musica sozinha
                    return "jogar_novamente"      #vai para a tela de escolha de personagens
                if botao_tela_inicial.collidepoint(evento.pos):
                    functions.tocar_musica_menu()
                    return "inicial"

        #fundo e titulo
        tela.blit(fundo, (0, 0))
        tela.blit(texto_titulo, texto_titulo.get_rect(center=(meio, 80)))

        #personagens e faixas
        if vencedor == 0:       #se empatar aparece os dois personagens
            tela.blit(imagem_1, imagem_1.get_rect(midbottom=(meio - 250, 578)))
            tela.blit(imagem_2, imagem_2.get_rect(midbottom=(meio + 250, 578)))
            tela.blit(texto_x, texto_x.get_rect(center=(meio, 400)))
            desenhar_faixa(tela, (meio - 250, 600), 360, faixa_1)
            desenhar_faixa(tela, (meio + 250, 600), 360, faixa_2)
        else:   #se alguem ganhar aparece so o personagem do vencedor
            tela.blit(imagem_vencedor, imagem_vencedor.get_rect(midbottom=(meio, 578)))
            desenhar_faixa(tela, (meio, 600), 460, faixa_campeao)

        #botoes (ficam mais escuros com o mouse em cima)
        desenhar_botao_resultado(tela, botao_jogar_novamente, mouse, texto_jogar_novamente, verde, verde_hover)
        desenhar_botao_resultado(tela, botao_tela_inicial, mouse, texto_tela_inicial, branco, cinza_hover)

        pygame.display.update()
        relogio.tick(60)