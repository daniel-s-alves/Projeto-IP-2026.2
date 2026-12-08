from math import sqrt
from random import choice, randint, randrange, shuffle

import pygame

import functions
from counters import DURACAO_PARTIDA, criar_placar
from functions import (
    CONTROLES_JOGADOR_1, CONTROLES_JOGADOR_2, carregar_fundo, carregar_gol, carregar_icone,
    carregar_imagem_colecionavel, carregar_personagem, criar_fundo_borrado,
    criar_painel_npc, criar_painel_controles, criar_texto_contorno
)

from button import (
    branco, cinza_hover_branco, criar_botao_pausa, criar_botoes_pausa,
    desenhar_botao_pausa, desenhar_botao_resultado, verde, verde_hover
)

from npc import NPC, TeclasVirtuais
from aplicar_efeitos_colecionaveis import (
    aplicar_efeito, criar_efeitos, desenhar_efeitos, efeito_ativo,
    multiplicador_velocidade, tecla_da_acao, verificar_soco
)

#---------------- CONSTANTES ----------------
GRAVIDADE = 1300
GRAVIDADE_PULO = GRAVIDADE * 1.25
VELOCIDADE_JOGADOR = 258
ALTURA_JOGADOR = 96
ALTURA_JOGADOR_AGACHADO = 63
ALTURA_MAXIMA_PULO = 113.1 * 1.10
VELOCIDADE_PULO = sqrt(2 * GRAVIDADE_PULO * ALTURA_MAXIMA_PULO)
ALTURA_GOL = round(ALTURA_JOGADOR + ALTURA_MAXIMA_PULO)
RESTITUICAO_BOLA = 0.45
VELOCIDADE_MINIMA_QUIQUE = 65
VELOCIDADE_CHUTE_X = 640
VELOCIDADE_CHUTE_Y = 810
ALCANCE_CHUTE = 22
PROPORCAO_CABECA = 0.62
RESTITUICAO_CABECA = 0.65
RESTITUICAO_CORPO = 0.35
RESTITUICAO_PES = 0.85
VELOCIDADE_MINIMA_REBOTE_PES = 380
VELOCIDADE_MINIMA_CABECEIO = 140
VELOCIDADE_MAXIMA_BOLA = 950
RESTITUICAO_PAREDE = 0.7
ATRITO_PISO = 2
TAMANHO_COLECIONAVEL = 52
DIAMETRO_BOLA = round(48 * 0.8)
PAUSA_BOLA_APOS_GOL_MS = 500
ESPERA_FIM_DA_PARTIDA_MS = 2000   #tempo depois do apito final ate ir para a tela de resultado

#sons
SOM_APITO = "music/apito_bola.mp3"
SOM_COLECIONAVEL = "music/coletar_colecionavel.mp3"

#imagens do painel de comando
ICONE_CHUTE = "chute.png"
TECLAS_JOGADOR_1 = "wasd.png"           #imagem com W, A, S e D juntos
TECLAS_JOGADOR_2 = "setas_jogo.png"     #imagem com as quatro setas juntas

#proporcoes medidas na imagem do gol
INICIO_TRAVESSAO = 80 / 184     #onde comeca a barra de cima
LINHA_GOL = 156 / 184           #lado de dentro da trave vertical
ESPESSURA_TRAVESSAO = 20 / 432

#imagem de cada mapa e a altura do chao (proporcao da altura da tela)
CENARIOS_PARTIDA = {
    "aflitos": ("objetos_partida/mapa_nautico_jogo.png", 612 / 768),
    "cin": ("objetos_partida/mapa_cin_jogo.png", 739 / 941),
    "raiz": ("objetos_partida/mapa_rua_jogo.png", 605 / 768),
}


#---------------- COLISOES ----------------
def dentro(limites, ponto):     #limites da tela, para nada atravessar a tela ou sumir
    return limites.left <= ponto.x <= limites.right and limites.top <= ponto.y <= limites.bottom


def sair_do_retangulo(area, centro, metade, limites, circular=False):
    #MUITO IMPORTANTE UMA DAS FUNCOES PRINCIPAIS, serve para evitar que dois objetos ocupem o mesmo espaço
    if circular:
        #evitar que a bola passe por dentro dos personagens
        ponto = pygame.Vector2(
            max(area.left, min(area.right, centro.x)),
            max(area.top, min(area.bottom, centro.y)),
        )
        deslocamento = centro - ponto
        distancia = deslocamento.length()
        if distancia >= metade.x:
            return None
        if distancia > 0:
            normal = deslocamento / distancia
            if dentro(limites, ponto + normal * metade.x):
                return normal, metade.x - distancia

    #desenvolve a saida do personagem, se o personagem pular em cima da bola, a bola corre pra esquerda para evitar entrar dentro do personagem
    saidas = (
        (pygame.Vector2(-1, 0), centro.x + metade.x - area.left),
        (pygame.Vector2(1, 0), area.right - (centro.x - metade.x)),
        (pygame.Vector2(0, -1), centro.y + metade.y - area.top),
        (pygame.Vector2(0, 1), area.bottom - (centro.y - metade.y)),
    )
    if min(distancia for _, distancia in saidas) <= 0:
        return None
    livres = [(normal, distancia) for normal, distancia in saidas if dentro(limites, centro + normal * distancia)]
    return min(livres, key=lambda saida: saida[1], default=None)


def colidir_jogadores(jogador_a, jogador_b, largura):
    """Impede que um jogador atravesse o outro."""
    #trata o caso de um jogador estar em cima do outro
    de_cima, de_baixo = sorted((jogador_a, jogador_b), key=lambda jogador: jogador.y)
    sobra_x = (de_cima.largura + de_baixo.largura) / 2 - abs(de_cima.x - de_baixo.x)
    topo_de_baixo = de_baixo.y - de_baixo.imagem_atual().get_height()
    sobra_y = de_cima.y - topo_de_baixo
    if sobra_x <= 0 or sobra_y <= 0:
        return  #nao estao se encostando

    if de_cima.velocidade_y >= 0 and sobra_y <= sobra_x:
        #um fica em cima do outro e nao cai nem desliza
        de_cima.y = topo_de_baixo
        de_cima.velocidade_y = 0
        de_cima.apoiado_em_obstaculo = True
        return

    #estao lado a lado: cada um e empurrado metade do que entrou no outro
    esquerda, direita = sorted((jogador_a, jogador_b), key=lambda jogador: jogador.x)
    esquerda.x -= sobra_x / 2
    direita.x += sobra_x / 2
    #se um deles bater na borda da tela
    limite_esquerda = esquerda.largura / 2
    if esquerda.x < limite_esquerda:
        direita.x += limite_esquerda - esquerda.x
        esquerda.x = limite_esquerda
    limite_direita = largura - direita.largura / 2
    if direita.x > limite_direita:
        esquerda.x -= direita.x - limite_direita
        direita.x = limite_direita


#---------------- JOGADOR ----------------
def area_do_corpo(imagem):
    #parte do personagem abaixo da cabeca (usada na batida da bola no corpo)
    largura, altura = imagem.get_size()
    topo = round(altura * PROPORCAO_CABECA)
    corpo = imagem.subsurface((0, topo, largura, altura - topo))
    return corpo.get_bounding_rect(128).move(0, topo)


def espelhar(imagens):
    #vira os personagens de lado quado muda a direcao
    return [pygame.transform.flip(imagem, True, False) for imagem in imagens]


class Jogador:
    def __init__(self, nome, controles, x, piso, virar):
        imagem = carregar_personagem(nome + ".png", ALTURA_JOGADOR, False, alpha_minimo=128)
        agachada = pygame.transform.smoothscale(imagem, (imagem.get_width(), ALTURA_JOGADOR_AGACHADO))
        self.largura = imagem.get_width()

        #1 = olhando para a direita, -1 = olhando para a esquerda
        self.imagens = {1: [imagem, agachada], -1: espelhar([imagem, agachada])}
        self.areas_corpo = {}
        for direcao in (1, -1):
            for img in self.imagens[direcao]:
                self.areas_corpo[img] = area_do_corpo(img)

        self.controles = controles
        self.posicao_inicial = (x, piso)
        self.direcao_inicial = -1 if virar else 1
        self.efeitos = criar_efeitos()  #efeitos dos colecionaveis
        self.reiniciar()

    def reiniciar(self):
        self.x, self.y = self.posicao_inicial
        self.direcao = self.direcao_inicial
        self.velocidade_x = 0
        self.velocidade_y = 0
        self.descendo = False
        self.apoiado_em_obstaculo = False
        self.agachado = False

    def pular(self, tecla, piso, agora):
        if efeito_ativo(self, "atordoado", agora):
            return  #atordoado nao pula logo retorna nada
        if tecla == tecla_da_acao(self, "pular", agora) and (self.y == piso or self.apoiado_em_obstaculo):
            self.velocidade_y = -VELOCIDADE_PULO
            self.apoiado_em_obstaculo = False

    def atualizar(self, teclas, dt, largura, piso, obstaculos, agora): #atualiza as posicoes
        #andar para os lados (tecla_da_acao ja troca as teclas se o jogador tomou pitu)
        direita = teclas[tecla_da_acao(self, "direita", agora)]
        esquerda = teclas[tecla_da_acao(self, "esquerda", agora)]
        direcao = (int(direita) - int(esquerda)) * multiplicador_velocidade(self, agora)
        #o personagem olha para o lado em que esta andando
        if direcao > 0:
            self.direcao = 1
        elif direcao < 0:
            self.direcao = -1
        margem = self.largura // 2
        x_anterior = self.x
        self.x = max(margem, min(largura - margem, self.x + direcao * VELOCIDADE_JOGADOR * dt))
        self.velocidade_x = (self.x - x_anterior) / dt if dt > 0 else 0

        #gravidade e pulo
        deslocamento_y = self.velocidade_y * dt + GRAVIDADE_PULO * dt ** 2 / 2
        self.velocidade_y += GRAVIDADE_PULO * dt
        self.descendo = self.y < piso and self.velocidade_y > 0 and not self.apoiado_em_obstaculo
        self.y = min(piso, self.y + deslocamento_y)
        if self.y == piso:
            self.velocidade_y = 0
        self.apoiado_em_obstaculo = False
        agachar = teclas[tecla_da_acao(self, "baixo", agora)] and not efeito_ativo(self, "atordoado", agora)
        self.agachado = self.y == piso and agachar
        self.colidir_com_cenario(obstaculos, margem, largura, piso)

    def colidir_com_cenario(self, obstaculos, margem, largura, piso):   #impede que o cenario seja atravessado
        metade = pygame.Vector2(self.imagens[self.direcao][int(self.agachado)].get_size()) / 2
        centro = pygame.Vector2(self.x, max(metade.y, self.y - metade.y))
        limites = pygame.Rect(margem, metade.y, largura - 2 * margem, piso - 2 * metade.y)
        velocidade = pygame.Vector2(self.velocidade_x, self.velocidade_y)
        for obstaculo in obstaculos:
            contato = sair_do_retangulo(obstaculo, centro, metade, limites)
            if contato is None:
                continue
            normal, profundidade = contato
            centro += normal * profundidade
            aproximacao = velocidade.dot(normal)
            if aproximacao < 0:
                velocidade -= normal * aproximacao
            if normal.y < -0.5:  #esta em cima do obstaculo
                self.apoiado_em_obstaculo = True
        self.x, self.y = centro.x, centro.y + metade.y
        self.velocidade_x, self.velocidade_y = velocidade

    def imagem_atual(self):
        imagem, agachada = self.imagens[self.direcao]
        return agachada if self.agachado else imagem

    def retangulo(self):
        return self.imagem_atual().get_rect(midbottom=(round(self.x), round(self.y)))

    def retangulo_corpo(self):
        area = self.retangulo()
        return self.areas_corpo[self.imagem_atual()].move(area.x, area.y)

    def desenhar(self, tela):
        tela.blit(self.imagem_atual(), self.retangulo())


#---------------- BOLA ----------------
class Bola:
    def __init__(self, x, y):
        imagem = pygame.image.load("objetos_partida/bola_jogo.png").convert_alpha()
        imagem = imagem.subsurface(imagem.get_bounding_rect())
        self.imagem = pygame.transform.smoothscale(imagem, (DIAMETRO_BOLA, DIAMETRO_BOLA))
        self.raio = self.imagem.get_width() / 2
        self.metade = pygame.Vector2(self.raio, self.raio)
        self.posicao = pygame.Vector2()
        self.velocidade = pygame.Vector2()
        self.reiniciar(x, y)

    def reiniciar(self, x, y):  #quando for gol - reinicia as posicoes e reseta a velocidade
        self.posicao.update(x, y - self.raio)
        self.velocidade.update(0, 0)

    def cruzou_linha_do_gol(self, anterior, linha, sentido, topo, piso):
        #a bola entra quando a parte de tras dela passa da linha do gol - quando entra totalemnte no gol, tem que entrar completa
        limite = linha + sentido * self.raio
        if not sentido * (anterior.x - limite) <= 0 < sentido * (self.posicao.x - limite):
            return False
        fracao = (limite - anterior.x) / (self.posicao.x - anterior.x)
        altura = anterior.y + fracao * (self.posicao.y - anterior.y)
        return topo + self.raio <= altura <= piso - self.raio

    def chutar(self, jogador):
        #o chute so acontece quando a bola ta perto do personagem
        area = jogador.retangulo()
        distancia_frente = (self.posicao.x - jogador.x) * jogador.direcao
        altura_bola = jogador.y - self.posicao.y
        alcance = area.width / 2 + self.raio + ALCANCE_CHUTE
        if not (0 <= distancia_frente <= alcance):
            return False
        if not (-self.raio <= altura_bola <= area.height / 3 + self.raio):
            return False
        #se a bola ja estiver encostada no jogador, o chute sai pela frente do pe
        self.posicao.x = jogador.x + jogador.direcao * max(distancia_frente, area.width / 2)
        self.velocidade.update(jogador.direcao * VELOCIDADE_CHUTE_X, -VELOCIDADE_CHUTE_Y)
        return True

    def colidir_cabeca(self, jogador):
        #colisao da bola com a cabeca dos personagens
        area = jogador.retangulo()
        #a cabeca e tratada como uma elipse, aumentada pelo raio da bola
        altura_cabeca = area.height * PROPORCAO_CABECA
        centro = pygame.Vector2(area.centerx, area.top + altura_cabeca / 2)
        raio_x = area.width / 2 + self.raio
        raio_y = altura_cabeca / 2 + self.raio
        deslocamento = self.posicao - centro
        distancia = pygame.Vector2(deslocamento.x / raio_x, deslocamento.y / raio_y).length()
        if distancia >= 1:
            return
        contato = deslocamento / distancia if distancia else pygame.Vector2(0, -raio_y)
        self.posicao = centro + contato
        normal = pygame.Vector2(contato.x / raio_x ** 2, contato.y / raio_y ** 2).normalize()
        self.rebater(jogador, normal, RESTITUICAO_CABECA, VELOCIDADE_MINIMA_CABECEIO)

    def colidir_corpo(self, jogador, limites):
        #colisao da bola com o corpos dos personagens
        area = jogador.retangulo_corpo()
        contato = sair_do_retangulo(area, self.posicao, self.metade, limites, circular=True)
        if contato is None:
            return

        if jogador.descendo and self.velocidade.x and self.posicao.y >= area.bottom - self.raio:
            #a bola sai pelo lado de onde veio para nao ficar presa embaixo dos pes
            direcao = -1 if self.velocidade.x > 0 else 1
            destino_x = (area.left if direcao < 0 else area.right) + direcao * self.raio
            if limites.left <= destino_x <= limites.right:
                self.posicao.x = destino_x
                self.velocidade.x = direcao * max(VELOCIDADE_MINIMA_REBOTE_PES, abs(self.velocidade.x) * RESTITUICAO_PES)
                self.velocidade.y = max(0, self.velocidade.y)
                return

        normal, profundidade = contato
        self.posicao += normal * profundidade
        self.rebater(jogador, normal, RESTITUICAO_CORPO)

    def rebater(self, jogador, normal, restituicao, velocidade_minima=0):   #a bola bate em algum objeto e é rebatida forte para manter a bola no jogo
        velocidade_jogador = pygame.Vector2(jogador.velocidade_x, jogador.velocidade_y)
        velocidade_normal = (self.velocidade - velocidade_jogador).dot(normal)
        if velocidade_normal < 0:
            rebote = max(velocidade_minima, -velocidade_normal * restituicao)
            self.velocidade += normal * (rebote - velocidade_normal)
            if self.velocidade.length_squared() > VELOCIDADE_MAXIMA_BOLA ** 2:
                self.velocidade.scale_to_length(VELOCIDADE_MAXIMA_BOLA)

    def atualizar(self, dt, largura, piso, jogadores, obstaculos):
        #movimento e gravidade
        limite_piso = piso - self.raio
        limite_direita = largura - self.raio
        if self.posicao.y < limite_piso or self.velocidade.y < 0:
            self.posicao.y += self.velocidade.y * dt + GRAVIDADE * dt ** 2 / 2
            self.velocidade.y += GRAVIDADE * dt
        self.posicao.x += self.velocidade.x * dt
        limites = pygame.Rect(self.raio, self.raio, limite_direita - self.raio, limite_piso - self.raio)

        for jogador in jogadores:
            self.colidir_cabeca(jogador)
            self.colidir_corpo(jogador, limites)

        #paredes da tela (esquerda, direita e teto)
        if self.posicao.x <= self.raio:
            self.posicao.x = self.raio
            if self.velocidade.x < 0:
                self.velocidade.x *= -RESTITUICAO_PAREDE
        elif self.posicao.x >= limite_direita:
            self.posicao.x = limite_direita
            if self.velocidade.x > 0:
                self.velocidade.x *= -RESTITUICAO_PAREDE
        if self.posicao.y <= self.raio:
            self.posicao.y = self.raio
            if self.velocidade.y < 0:
                self.velocidade.y *= -RESTITUICAO_PAREDE

        #chao: quica e vai perdendo velocidade
        elif self.posicao.y >= limite_piso:
            self.posicao.y = limite_piso
            if self.velocidade.y > 0:
                quique = self.velocidade.y * RESTITUICAO_BOLA
                self.velocidade.y = -quique if quique >= VELOCIDADE_MINIMA_QUIQUE else 0
            self.velocidade.x *= 1 - ATRITO_PISO * dt
            if abs(self.velocidade.x) < 12:
                self.velocidade.x = 0

        #travessoes e paredes invisiveis atras dos gols
        for obstaculo in obstaculos:
            #parede invisivel para a bola nao prender atrás do gol
            contato = sair_do_retangulo(obstaculo, self.posicao, self.metade, limites, circular=True)
            if contato is None:
                continue
            normal, profundidade = contato
            self.posicao += normal * profundidade
            aproximacao = self.velocidade.dot(normal)
            if aproximacao < 0:
                self.velocidade -= normal * aproximacao * (1 + RESTITUICAO_PAREDE)

    def desenhar(self, tela):
        centro = (round(self.posicao.x), round(self.posicao.y))
        tela.blit(self.imagem, self.imagem.get_rect(center=centro))


#---------------- COLECIONAVEIS ----------------
class Colecionaveis:
    def __init__(self, contadores, largura, piso):
        self.contadores = contadores
        self.ativos = []     #(tipo, imagem, area) que estao aparecendo na tela
        self.agendados = []  #(segundo, tipo, imagem, area) que ainda vao aparecer

        tipos = list(contadores)
        if randint(3, 4) == 4:  #aparece colecionaveis aleatoriamente
            tipos.append(choice(tipos))
        shuffle(tipos)

        topo = max(0, piso - ALTURA_JOGADOR - int(ALTURA_MAXIMA_PULO))
        faixa = (DURACAO_PARTIDA - 10) // len(tipos)
        for indice, tipo in enumerate(tipos):
            imagem = carregar_imagem_colecionavel(tipo, TAMANHO_COLECIONAVEL)
            area = imagem.get_rect(
                x=randint(0, largura - imagem.get_width()),
                y=randint(topo, piso - imagem.get_height()),
            )
            segundo = randrange(5 + indice * faixa, 5 + (indice + 1) * faixa)
            self.agendados.append((segundo, tipo, imagem, area))

    def atualizar(self, segundos, jogadores):
        #Mostra os colecionaveis que chegaram na hora e devolve quantos foram pegos agora para ser utilizado na parte de comprar skins
        while self.agendados and self.agendados[0][0] <= segundos:
            self.ativos.append(self.agendados.pop(0)[1:])

        restantes = []
        pegos = []
        for tipo, imagem, area in self.ativos:
            quem_pegou = None
            for jogador in jogadores:
                if area.colliderect(jogador.retangulo()):
                    quem_pegou = jogador
                    break
            if quem_pegou is None:
                restantes.append((tipo, imagem, area))
            else:
                self.contadores[tipo] += 1
                pegos.append((quem_pegou, tipo))
        self.ativos = restantes
        return pegos

    def desenhar(self, tela):
        for _, imagem, area in self.ativos:
            tela.blit(imagem, area)


#---------------- CAMPO E PLACAR ----------------
def montar_campo(largura, altura, mapa):
    #monta o campo e desenha o placar
    arquivo_fundo, altura_relativa_piso = CENARIOS_PARTIDA[mapa]
    piso = round(altura * altura_relativa_piso)

    gol_esquerdo = carregar_gol(ALTURA_GOL)
    gol_direito = pygame.transform.flip(gol_esquerdo, True, False)
    largura_gol = gol_esquerdo.get_width()
    area_gol_esquerdo = gol_esquerdo.get_rect(bottomleft=(0, piso))
    area_gol_direito = gol_direito.get_rect(bottomright=(largura, piso))

    #barra de cima de cada gol (bola e jogadores batem nela)
    inicio = round(largura_gol * INICIO_TRAVESSAO)
    espessura = round(ALTURA_GOL * ESPESSURA_TRAVESSAO)
    travessao_esquerdo = pygame.Rect(inicio, area_gol_esquerdo.top, largura_gol - inicio, espessura)
    travessao_direito = pygame.Rect(area_gol_direito.left, area_gol_direito.top, largura_gol - inicio, espessura)

    #paredes invisiveis entre o gol e a borda da tela para a bola naof ficar presa entre a rede e o limite do jogo
    parede_esquerda = pygame.Rect(0, 0, inicio, travessao_esquerdo.bottom)
    parede_direita = pygame.Rect(largura - inicio, 0, inicio, travessao_direito.bottom)

    linha = round(largura_gol * LINHA_GOL)
    return {
        "fundo": carregar_fundo(arquivo_fundo, largura, altura),
        "piso": piso,
        "gols_desenho": ((gol_esquerdo, area_gol_esquerdo), (gol_direito, area_gol_direito)),
        "obstaculos_jogador": (travessao_esquerdo, travessao_direito),
        "obstaculos_bola": (travessao_esquerdo, travessao_direito, parede_esquerda, parede_direita),
        #(linha do gol, sentido, altura do travessao, quem marca o ponto)
        "gols": (
            (linha, -1, travessao_esquerdo.bottom, "jogador_2"),
            (largura - linha, 1, travessao_direito.bottom, "jogador_1"),
        ),
    }


def desenhar_placar(tela, fontes, placar, tempo_restante, retratos):
    azul = (25, 24, 76)
    creme = (248, 239, 220)
    amarelo = (255, 219, 85)

    caixa = pygame.Rect(0, 18, 230, 54)
    caixa.centerx = tela.get_width() // 2

    # Dois retângulos sobrepostos formam os cantos em degraus.
    pygame.draw.rect(tela, azul, caixa.inflate(-12, 0))
    pygame.draw.rect(tela, azul, caixa.inflate(0, -12))

    interior = caixa.inflate(-8, -8)
    pygame.draw.rect(tela, creme, interior.inflate(-8, 0))
    pygame.draw.rect(tela, creme, interior.inflate(0, -8))

    faixa_tempo = pygame.Rect(0, 0, 76, 34)
    faixa_tempo.midtop = (caixa.centerx, caixa.bottom - 4)
    pygame.draw.rect(tela, azul, faixa_tempo, border_radius=5)

    gols = fontes[0].render(
        f"{placar['jogador_1']} × {placar['jogador_2']}", True, azul
    )
    tela.blit(gols, gols.get_rect(center=caixa.center))

    esquerda, direita = retratos
    tela.blit(esquerda, esquerda.get_rect(center=(caixa.left + 33, caixa.centery)))
    tela.blit(direita, direita.get_rect(center=(caixa.right - 33, caixa.centery)))

    tempo = fontes[1].render(f"{tempo_restante:02d}s", True, amarelo)
    tela.blit(tempo, tempo.get_rect(center=faixa_tempo.center))

#---------------- MENU DE PAUSA ----------------
def menu_pausa(tela):
    """Menu de pausa por cima da partida; devolve quanto tempo ficou pausado e a acao escolhida."""
    largura, altura = tela.get_size()
    relogio = pygame.time.Clock()
    borrada = criar_fundo_borrado(tela)     #foto borrada do campo congelado

    fonte_titulo = pygame.font.SysFont("arial", 84, bold=True)
    fonte_botao = pygame.font.SysFont("arial", 30, bold=True)
    botao_continuar, botao_sair = criar_botoes_pausa(largura, altura)

    texto_titulo = criar_texto_contorno("PAUSADO", fonte_titulo, (255, 215, 0), (30, 30, 45), 5)
    texto_continuar = criar_texto_contorno("CONTINUAR", fonte_botao, branco, (30, 30, 45), 2)
    texto_sair = fonte_botao.render("SAIR", True, (30, 55, 160))

    comeco = pygame.time.get_ticks()
    while True:
        mouse = pygame.mouse.get_pos()
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return pygame.time.get_ticks() - comeco, "sair"
            if evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE:
                return pygame.time.get_ticks() - comeco, "continuar"
            if evento.type == pygame.MOUSEBUTTONDOWN:
                if botao_continuar.collidepoint(evento.pos):
                    return pygame.time.get_ticks() - comeco, "continuar"
                if botao_sair.collidepoint(evento.pos):
                    return pygame.time.get_ticks() - comeco, "inicial"

        tela.blit(borrada, (0, 0))
        tela.blit(texto_titulo, texto_titulo.get_rect(center=(largura // 2, altura // 2 - 110)))
        desenhar_botao_resultado(tela, botao_continuar, mouse, texto_continuar, verde, verde_hover)
        desenhar_botao_resultado(tela, botao_sair, mouse, texto_sair, branco, cinza_hover_branco)
        pygame.display.update()
        relogio.tick(60)


#---------------- TELA DA PARTIDA ----------------
def tela_partida(tela, jogador1, jogador2, mapa_escolhido, contadores_colecionaveis, contra_npc=False):
    #reunir tudo para aparecer na tela princiapal
    largura, altura = tela.get_size()
    campo = montar_campo(largura, altura, mapa_escolhido)
    piso = campo["piso"]
    relogio = pygame.time.Clock()

    jogadores = (
        Jogador(jogador1, CONTROLES_JOGADOR_1, largura // 4, piso, virar=False),
        Jogador(jogador2, CONTROLES_JOGADOR_2, 3 * largura // 4, piso, virar=True),
    )
    retratos = []
    for jogador in jogadores:
        sprite = jogador.imagens[jogador.direcao_inicial][0]
        largura_sprite, altura_sprite = sprite.get_size()
        altura_cabeca = round(altura_sprite * PROPORCAO_CABECA)
        cabeca = sprite.subsurface((0, 0, largura_sprite, altura_cabeca))

        escala = min(42 / largura_sprite, 42 / altura_cabeca)
        tamanho = (
            round(largura_sprite * escala),
            round(altura_cabeca * escala),
        )
        retratos.append(pygame.transform.scale(cabeca, tamanho))

    #no modo 1P o jogador 2 e controlado pelo computador
    npc = NPC(jogadores[1]) if contra_npc else None
    jogadores_humanos = jogadores[:1] if npc else jogadores
    posicao_inicial_bola = (largura // 2, altura // 3)
    bola = Bola(*posicao_inicial_bola)
    itens = Colecionaveis(contadores_colecionaveis, largura, piso)
    placar = criar_placar()
    fontes = (pygame.font.Font(None, 54), pygame.font.Font(None, 38))

    #paineis de comandos: jogador 1 embaixo na esquerda, jogador 2 embaixo na direita
    icone_chute = carregar_icone(ICONE_CHUTE, 84)
    fonte_tecla = pygame.font.SysFont("arial", 28, bold=True)
    teclas_1 = carregar_icone(TECLAS_JOGADOR_1, 130)
    teclas_2 = carregar_icone(TECLAS_JOGADOR_2, 130)
    painel_jogador_1 = criar_painel_controles(icone_chute, "E", teclas_1, fonte_tecla)
    if contra_npc:
        painel_jogador_2 = criar_painel_npc(fonte_tecla)
    else:
        painel_jogador_2 = criar_painel_controles(icone_chute, "M", teclas_2, fonte_tecla)
    area_painel_1 = painel_jogador_1.get_rect(bottomleft=(20, altura - 20))
    area_painel_2 = painel_jogador_2.get_rect(bottomright=(largura - 20, altura - 20))
    botao_pausa = criar_botao_pausa(largura)

    #efeitos dos colecionaveis: luva que aparece no personagem e texto em cima da cabeca
    imagem_luva = carregar_imagem_colecionavel("luva_de_boxe", 34)
    fonte_efeito = pygame.font.Font(None, 24)

    #sons: a musica para e o apito marca o inicio da partida
    som_apito = pygame.mixer.Sound(SOM_APITO)
    som_colecionavel = pygame.mixer.Sound(SOM_COLECIONAVEL)
    functions.parar_musica()
    functions.tocar_efeito(som_apito)

    inicio = pygame.time.get_ticks()
    bola_liberada_em = inicio
    fim_da_partida = None   #para sabermos quando a partida realmente acabou

    while True:
        dt = min(relogio.tick(60) / 1000, 1 / 30)
        agora = pygame.time.get_ticks()
        segundos = (agora - inicio) // 1000
        tempo_restante = max(0, DURACAO_PARTIDA - segundos)
        em_jogo = tempo_restante > 0
        bola_em_jogo = em_jogo and agora >= bola_liberada_em

        #fim da partida: toca o apito final e, depois de 2 segundos, vai para a tela de resultado
        if not em_jogo:
            if fim_da_partida == None:
                fim_da_partida = agora
                functions.tocar_efeito(som_apito)
            elif agora - fim_da_partida >= ESPERA_FIM_DA_PARTIDA_MS:
                return "fim", placar
            
        #eventos (fechar, pausar, pular e chutar)
        chutes = []
        quer_pausar = False
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair", placar
            if evento.type == pygame.MOUSEBUTTONDOWN and botao_pausa.collidepoint(evento.pos):
                quer_pausar = True
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    quer_pausar = True
                if em_jogo:
                    for jogador in jogadores_humanos:
                        jogador.pular(evento.key, piso, agora)
                        atordoado = efeito_ativo(jogador, "atordoado", agora)
                        if bola_em_jogo and not atordoado and evento.key == jogador.controles["chute"]:
                            chutes.append(jogador)

        #pausa: o tempo da partida e dos efeitos anda junto com a pausa para nao correr enquanto parado
        if quer_pausar:
            pausa, acao = menu_pausa(tela)
            if acao == "continuar":
                inicio += pausa
                bola_liberada_em += pausa
                if fim_da_partida != None:
                    fim_da_partida += pausa
                for jogador in jogadores:
                    for nome in ("invertido", "rapido", "atordoado"):
                        if jogador.efeitos[nome] > 0:
                            jogador.efeitos[nome] += pausa
            else:
                functions.tocar_musica_menu()
                return acao, placar   #"inicial" (sai da partida) ou "sair" (fecha o jogo)

        #jogadores e colecionaveis
        if em_jogo:
            teclas = pygame.key.get_pressed()
            jogadores[0].atualizar(teclas, dt, largura, piso, campo["obstaculos_jogador"], agora)
            if npc is None:
                jogadores[1].atualizar(teclas, dt, largura, piso, campo["obstaculos_jogador"], agora)
            else:
                #o NPC decide as acoes e "aperta" as teclas virtuais dele
                acoes = npc.decidir(bola, itens.ativos, largura, piso, agora)
                pressionadas = {jogadores[1].controles[a] for a in ("esquerda", "direita", "baixo") if acoes[a]}
                jogadores[1].atualizar(TeclasVirtuais(pressionadas), dt, largura, piso, campo["obstaculos_jogador"], agora)
                if acoes["pular"]:
                    jogadores[1].pular(jogadores[1].controles["pular"], piso, agora)
                if acoes["chute"] and bola_em_jogo and not efeito_ativo(jogadores[1], "atordoado", agora):
                    chutes.append(jogadores[1])
            verificar_soco(jogadores, agora)    #antes de separar os dois, para pegar o encostao
            colidir_jogadores(jogadores[0], jogadores[1], largura)
            for jogador, tipo in itens.atualizar(segundos, jogadores):
                aplicar_efeito(jogador, tipo, agora)
                functions.tocar_efeito(som_colecionavel)

        #bola e gols
        if bola_em_jogo:
            posicao_anterior = bola.posicao.copy()
            for jogador in chutes:
                if bola.chutar(jogador):
                    break
            bola.atualizar(dt, largura, piso, jogadores, campo["obstaculos_bola"])
            for linha, sentido, topo, quem_marcou in campo["gols"]:
                if bola.cruzou_linha_do_gol(posicao_anterior, linha, sentido, topo, piso):
                    placar[quem_marcou] += 1
                    bola.reiniciar(*posicao_inicial_bola)
                    for jogador in jogadores:
                        jogador.reiniciar()
                    bola_liberada_em = agora + PAUSA_BOLA_APOS_GOL_MS
                    functions.tocar_efeito(som_apito)
                    break

        #desenho
        tela.blit(campo["fundo"], (0, 0))
        for imagem, area in campo["gols_desenho"]:
            tela.blit(imagem, area)
        desenhar_placar(tela, fontes, placar, tempo_restante, retratos)
        desenhar_botao_pausa(tela, botao_pausa, pygame.mouse.get_pos())
        tela.blit(painel_jogador_1, area_painel_1)
        tela.blit(painel_jogador_2, area_painel_2)
        for jogador in jogadores:
            jogador.desenhar(tela)
            desenhar_efeitos(tela, jogador, agora, imagem_luva, fonte_efeito)
        bola.desenhar(tela)
        itens.desenhar(tela)
        pygame.display.flip()
