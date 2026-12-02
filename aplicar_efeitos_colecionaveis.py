import pygame
from math import cos, sin

#---------------- EFEITOS DOS COLECIONAVEIS ----------------
#lata_de_pitu  -> controles invertidos por 8 segundos
#redbull       -> velocidade dobrada por 10 segundos
#luva_de_boxe  -> a luva fica no personagem; ao encostar no outro, o outro fica atordoado por 5 segundos

DURACAO_INVERTIDO = 8000    #em milissegundos
DURACAO_RAPIDO = 10000
DURACAO_ATORDOADO = 5000

#quando os controles estao invertidos, cada acao usa a tecla da acao contraria
CONTROLES_TROCADOS = {
    "esquerda": "direita",
    "direita": "esquerda",
    "pular": "baixo",
    "baixo": "pular",
    "chute": "chute",
}

def criar_efeitos():
    #guarda ate quando (em milissegundos) cada efeito dura; 0 = desligado
    return {"invertido": 0, "rapido": 0, "atordoado": 0, "luva": False}

def aplicar_efeito(jogador, tipo, agora):
    #chamado quando o jogador pega um colecionavel
    if tipo == "lata_de_pitu":
        jogador.efeitos["invertido"] = agora + DURACAO_INVERTIDO
    elif tipo == "redbull":
        jogador.efeitos["rapido"] = agora + DURACAO_RAPIDO
    elif tipo == "luva_de_boxe":
        jogador.efeitos["luva"] = True

def efeito_ativo(jogador, nome, agora):
    return agora < jogador.efeitos[nome]

def tecla_da_acao(jogador, acao, agora):
    #devolve qual tecla faz a acao agora, ira servir para a pitu
    if efeito_ativo(jogador, "invertido", agora):
        acao = CONTROLES_TROCADOS[acao]
    return jogador.controles[acao]

def multiplicador_velocidade(jogador, agora):
    #serve para quando pegar o redbull e para o efeito de atordoado pela luva
    if efeito_ativo(jogador, "atordoado", agora):
        return 0        #atordoado nao anda
    if efeito_ativo(jogador, "rapido", agora):
        return 2        #redbull dobra a velocidade
    return 1

def verificar_soco(jogadores, agora):
    #se quem tem a luva encostar no outro, o outro fica atordoado e a luva e usada
    for jogador, outro in ((jogadores[0], jogadores[1]), (jogadores[1], jogadores[0])):
        if not jogador.efeitos["luva"]:
            continue
        #'inflate' deixa a area um pouco maior, porque os dois nunca ficam um dentro do outro, por isso aumentamos um pouco a area de pegar a luva
        if jogador.retangulo().inflate(8, 8).colliderect(outro.retangulo()):
            outro.efeitos["atordoado"] = agora + DURACAO_ATORDOADO
            jogador.efeitos["luva"] = False
            return True
    return False

def desenhar_efeitos(tela, jogador, agora, imagem_luva, fonte):
    area = jogador.retangulo()

    #luva equipada na mao da frente do personagem
    if jogador.efeitos["luva"]:
        if jogador.direcao == 1:
            luva = imagem_luva
            centro = (area.right - 4, area.top + area.height * 0.55)
        else:
            luva = pygame.transform.flip(imagem_luva, True, False)
            centro = (area.left + 4, area.top + area.height * 0.55)
        tela.blit(luva, luva.get_rect(center=centro))

    #estrelinhas girando em cima da cabeca de quem esta atordoado
    if efeito_ativo(jogador, "atordoado", agora):
        for numero in range(3):
            angulo = agora / 200 + numero * 2.1
            x = area.centerx + cos(angulo) * 22
            y = area.top - 10 + sin(angulo) * 6
            pygame.draw.circle(tela, (255, 220, 0), (round(x), round(y)), 5)

    #nome do efeito e quantos segundos faltam, em cima da cabeca
    avisos = []
    if efeito_ativo(jogador, "atordoado", agora):
        avisos.append(("TONTO", jogador.efeitos["atordoado"], (255, 220, 0)))
    if efeito_ativo(jogador, "invertido", agora):
        avisos.append(("BEBADO", jogador.efeitos["invertido"], (255, 120, 60)))
    if efeito_ativo(jogador, "rapido", agora):
        avisos.append(("TURBO", jogador.efeitos["rapido"], (80, 200, 255)))

    y = area.top - 26
    for nome, termina_em, cor in avisos:
        segundos = (termina_em - agora) // 1000 + 1
        texto = fonte.render(f"{nome} {segundos}s", True, cor)
        fundo = texto.get_rect(midbottom=(area.centerx, y)).inflate(8, 4)
        pygame.draw.rect(tela, (25, 25, 25), fundo, border_radius=6)
        tela.blit(texto, texto.get_rect(center=fundo.center))
        y = fundo.top - 2