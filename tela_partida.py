from collections import deque
from math import cos, sin, sqrt, tau
from random import choice, randint, randrange, shuffle

import pygame

from counters import DURACAO_PARTIDA, criar_placar
from functions import CONTROLES_JOGADOR_1, CONTROLES_JOGADOR_2, carregar_fundo, carregar_personagem


GRAVIDADE = 1300
GRAVIDADE_PULO = GRAVIDADE * 1.25
VELOCIDADE_JOGADOR = 258
ALTURA_JOGADOR = 96
ALTURA_JOGADOR_AGACHADO = 63
# O pulo anterior atingia 113,1 pixels a 60 quadros por segundo.
ALTURA_MAXIMA_PULO = 113.1 * 1.10
VELOCIDADE_PULO = sqrt(2 * GRAVIDADE_PULO * ALTURA_MAXIMA_PULO)
ALTURA_GOL = round(ALTURA_JOGADOR + ALTURA_MAXIMA_PULO)
DISTANCIA_CICLO_CAMINHADA = 83
QUADROS_CAMINHADA = 8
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

# A posição do piso acompanha a linha da frente do campo em cada imagem.
CENARIOS_PARTIDA = {
    "aflitos": ("objetos_partida/mapa_nautico_jogo.png", 612 / 768),
    "cin": ("objetos_partida/mapa_cin_jogo.png", 739 / 941),
    "raiz": ("objetos_partida/mapa_rua_jogo.png", 605 / 768),
}


class Obstaculo:
    def __init__(self, area):
        cantos = (area.topleft, area.topright, area.bottomright, area.bottomleft)
        self.vertices = tuple(pygame.Vector2(canto) for canto in cantos)
        self.projecoes = (
            (pygame.Vector2(1, 0), area.left, area.right),
            (pygame.Vector2(0, 1), area.top, area.bottom),
        )

    def projetar(self, eixo):
        pontos = [vertice.dot(eixo) for vertice in self.vertices]
        return eixo, min(pontos), max(pontos)

    def contato(self, centro, metade, limites, circular=False):
        projecoes = self.projecoes
        if circular:
            # Para a bola, também testa a direção entre o centro e o canto mais próximo.
            vertice = min(self.vertices, key=centro.distance_squared_to)
            canto = centro - vertice
            if canto:
                projecoes += (self.projetar(canto.normalize()),)

        menor = float("inf")
        normal = None
        for eixo, inicio, fim in projecoes:
            alcance = metade.x if circular else abs(eixo.x) * metade.x + abs(eixo.y) * metade.y
            posicao = centro.dot(eixo)
            para_tras = posicao + alcance - inicio
            para_frente = fim - (posicao - alcance)
            if para_tras <= 0 or para_frente <= 0:
                return None

            # Nas bordas, usa a saída que mantém o objeto dentro do campo.
            for direcao, distancia in ((-eixo, para_tras), (eixo, para_frente)):
                if distancia < menor:
                    destino = centro + direcao * distancia
                    if (
                        limites.left <= destino.x <= limites.right
                        and limites.top <= destino.y <= limites.bottom
                    ):
                        menor = distancia
                        normal = direcao
        if normal is not None:
            return normal, menor


def criar_quadros_caminhada(imagem):
    largura, altura = imagem.get_size()
    altura_pes = round(altura * 0.13)
    topo_pes = altura - altura_pes
    corpo = imagem.subsurface((0, 0, largura, topo_pes))
    pes = imagem.subsurface((0, topo_pes, largura, altura_pes))
    meio = pes.get_bounding_rect().centerx
    pe_esquerdo = pes.subsurface((0, 0, meio, altura_pes))
    pe_direito = pes.subsurface((meio, 0, largura - meio, altura_pes))

    quadros = []
    for indice in range(QUADROS_CAMINHADA):
        fase = indice * tau / QUADROS_CAMINHADA
        oscilacao = round(2 * abs(sin(fase)))
        quadro = pygame.Surface(imagem.get_size(), pygame.SRCALPHA)
        quadro.blit(corpo, (0, oscilacao))

        for pe, x, fase_pe in ((pe_esquerdo, 0, fase), (pe_direito, meio, fase + tau / 2)):
            passo = 5 * sin(fase_pe)
            elevacao = round(4 * max(0, cos(fase_pe)))
            altura_quadro = altura_pes - oscilacao - elevacao
            pe = pygame.transform.scale(pe, (pe.get_width(), altura_quadro))
            # A parte de cima do pé fica presa ao corpo enquanto a sola avança.
            for linha in range(altura_quadro):
                deslocamento = round(passo * linha / (altura_quadro - 1))
                quadro.blit(
                    pe, (x + deslocamento, topo_pes + oscilacao + linha),
                    (0, linha, pe.get_width(), 1),
                )
        quadros.append(quadro)
    return quadros


class Jogador:
    def __init__(self, nome, controles, x, piso, virar):
        self.imagem = carregar_personagem(nome + ".png", ALTURA_JOGADOR, False, alpha_minimo=128)
        imagem_agachada = pygame.transform.smoothscale(
            self.imagem, (self.imagem.get_width(), ALTURA_JOGADOR_AGACHADO)
        )
        self.imagens = {
            1: (self.imagem, imagem_agachada),
            -1: (
                pygame.transform.flip(self.imagem, True, False),
                pygame.transform.flip(imagem_agachada, True, False),
            ),
        }
        quadros = criar_quadros_caminhada(self.imagem)
        self.quadros_caminhada = {
            1: quadros,
            -1: [pygame.transform.flip(quadro, True, False) for quadro in quadros],
        }
        self.areas_corpo = {}
        for direcao, imagens in self.imagens.items():
            for imagem in (*imagens, *self.quadros_caminhada[direcao]):
                largura, altura = imagem.get_size()
                topo = round(altura * PROPORCAO_CABECA)
                corpo = imagem.subsurface((0, topo, largura, altura - topo))
                self.areas_corpo[imagem] = corpo.get_bounding_rect(128).move(0, topo)
        self.controles = controles
        self.posicao_inicial = (x, piso)
        self.direcao_inicial = -1 if virar else 1
        self.reiniciar()

    def reiniciar(self):
        self.x, self.y = self.posicao_inicial
        self.direcao = self.direcao_inicial
        self.distancia_caminhada = None
        self.velocidade_x = 0
        self.velocidade_y = 0
        self.descendo = False
        self.apoiado_em_obstaculo = False
        self.agachado = False

    def pular(self, tecla, piso):
        if tecla == self.controles["pular"] and (self.y == piso or self.apoiado_em_obstaculo):
            self.velocidade_y = -VELOCIDADE_PULO
            self.apoiado_em_obstaculo = False

    def atualizar(self, teclas, dt, largura, piso, obstaculos=()):
        direcao = int(teclas[self.controles["direita"]]) - int(teclas[self.controles["esquerda"]])
        if direcao:
            self.direcao = direcao
        margem = self.imagem.get_width() // 2
        novo_x = self.x + direcao * VELOCIDADE_JOGADOR * dt
        novo_x = max(margem, min(largura - margem, novo_x))
        x_anterior = self.x
        self.velocidade_x = (novo_x - x_anterior) / dt if dt > 0 else 0
        self.x = novo_x

        deslocamento_y = self.velocidade_y * dt + GRAVIDADE_PULO * dt ** 2 / 2
        self.velocidade_y += GRAVIDADE_PULO * dt
        self.descendo = self.y < piso and self.velocidade_y > 0 and not self.apoiado_em_obstaculo
        self.y += deslocamento_y
        if self.y >= piso:
            self.y = piso
            self.velocidade_y = 0
        self.apoiado_em_obstaculo = False
        self.agachado = self.y == piso and teclas[self.controles["baixo"]]
        if obstaculos:
            self.colidir_com_cenario(obstaculos, margem, largura, piso)
        deslocamento_x = self.x - x_anterior
        if self.y == piso and not self.agachado and deslocamento_x:
            distancia = (self.distancia_caminhada or 0) + abs(deslocamento_x)
            self.distancia_caminhada = distancia % DISTANCIA_CICLO_CAMINHADA
        else:
            self.distancia_caminhada = None

    def colidir_com_cenario(self, obstaculos, margem, largura, piso):
        imagem = self.imagens[self.direcao][int(self.agachado)]
        metade = pygame.Vector2(imagem.get_size()) / 2
        centro = pygame.Vector2(self.x, max(metade.y, self.y - metade.y))
        limites = pygame.Rect(margem, metade.y, largura - 2 * margem, piso - 2 * metade.y)
        velocidade = pygame.Vector2(self.velocidade_x, self.velocidade_y)
        for obstaculo in obstaculos:
            contato = obstaculo.contato(centro, metade, limites)
            if contato is None:
                continue
            normal, profundidade = contato
            centro += normal * profundidade
            aproximacao = velocidade.dot(normal)
            if aproximacao < 0:
                velocidade -= normal * aproximacao
            if normal.y < -0.5:
                self.apoiado_em_obstaculo = True
        self.x, self.y = centro.x, centro.y + metade.y
        self.velocidade_x, self.velocidade_y = velocidade

    @property
    def imagem_atual(self):
        if self.distancia_caminhada is not None:
            quadros = self.quadros_caminhada[self.direcao]
            indice = int(self.distancia_caminhada * len(quadros) / DISTANCIA_CICLO_CAMINHADA)
            return quadros[indice]
        imagem, imagem_agachada = self.imagens[self.direcao]
        return imagem_agachada if self.agachado else imagem

    def retangulo(self):
        return self.imagem_atual.get_rect(midbottom=(round(self.x), round(self.y)))

    def retangulo_corpo(self):
        area = self.retangulo()
        return self.areas_corpo[self.imagem_atual].move(area.x, area.y)

    def desenhar(self, tela):
        tela.blit(self.imagem_atual, self.retangulo())


class Bola:
    def __init__(self, x, y):
        imagem = pygame.image.load("objetos_partida/bola_jogo.png").convert_alpha()
        imagem = imagem.subsurface(imagem.get_bounding_rect())
        self.imagem = pygame.transform.smoothscale(imagem, (DIAMETRO_BOLA, DIAMETRO_BOLA))
        self.raio = self.imagem.get_width() / 2
        self.posicao = pygame.Vector2()
        self.velocidade = pygame.Vector2()
        self.reiniciar(x, y)

    def reiniciar(self, x, y):
        self.posicao.update(x, y - self.raio)
        self.velocidade.update(0, 0)

    def cruzou_linha_do_gol(self, anterior, linha, sentido, topo, piso):
        # O centro cruza este limite quando a borda traseira passa pela linha do gol.
        limite = linha + sentido * self.raio
        if not sentido * (anterior.x - limite) <= 0 < sentido * (self.posicao.x - limite):
            return False
        fracao = (limite - anterior.x) / (self.posicao.x - anterior.x)
        altura = anterior.y + fracao * (self.posicao.y - anterior.y)
        return topo + self.raio <= altura <= piso - self.raio

    def chutar(self, jogador):
        area = jogador.retangulo()
        distancia_frente = (self.posicao.x - jogador.x) * jogador.direcao
        altura_bola = jogador.y - self.posicao.y
        alcance = area.width / 2 + self.raio + ALCANCE_CHUTE
        if not (0 <= distancia_frente <= alcance):
            return False
        if not (-self.raio <= altura_bola <= area.height / 3 + self.raio):
            return False
        # Quando a bola já está sobreposta ao jogador, o chute sai pela frente do pé.
        self.posicao.x = jogador.x + jogador.direcao * max(distancia_frente, area.width / 2)
        self.velocidade.update(jogador.direcao * VELOCIDADE_CHUTE_X, -VELOCIDADE_CHUTE_Y)
        return True

    def colidir_cabeca(self, jogador):
        area = jogador.retangulo()
        # Aproxima a cabeça por uma elipse e amplia seu contorno pelo raio da bola.
        altura_cabeca = area.height * PROPORCAO_CABECA
        centro = pygame.Vector2(area.centerx, area.top + altura_cabeca / 2)
        raio_x = area.width / 2 + self.raio
        raio_y = altura_cabeca / 2 + self.raio
        deslocamento = self.posicao - centro
        distancia = pygame.Vector2(deslocamento.x / raio_x, deslocamento.y / raio_y).length()
        if distancia >= 1:
            return

        # Reposiciona a bola no contorno, inclusive se os centros coincidirem.
        contato = deslocamento / distancia if distancia else pygame.Vector2(0, -raio_y)
        self.posicao = centro + contato
        normal = pygame.Vector2(contato.x / raio_x ** 2, contato.y / raio_y ** 2).normalize()
        self.rebater(jogador, normal, RESTITUICAO_CABECA, VELOCIDADE_MINIMA_CABECEIO)

    def colidir_corpo(self, jogador, limites):
        area = jogador.retangulo_corpo()
        ponto = pygame.Vector2(
            max(area.left, min(area.right, self.posicao.x)),
            max(area.top, min(area.bottom, self.posicao.y)),
        )
        deslocamento = self.posicao - ponto
        distancia = deslocamento.length()
        if distancia >= self.raio:
            return

        if jogador.descendo and self.velocidade.x and self.posicao.y >= area.bottom - self.raio:
            # A bola sai pelo lado de onde veio para não ficar presa sob os pés.
            direcao = -1 if self.velocidade.x > 0 else 1
            borda = area.left if direcao < 0 else area.right
            destino_x = borda + direcao * self.raio
            if limites.left <= destino_x <= limites.right:
                self.posicao.x = destino_x
                velocidade_rebote = max(VELOCIDADE_MINIMA_REBOTE_PES, abs(self.velocidade.x) * RESTITUICAO_PES)
                self.velocidade.x = direcao * velocidade_rebote
                self.velocidade.y = max(0, self.velocidade.y)
                return

        if distancia:
            normal = deslocamento / distancia
            destino = ponto + normal * self.raio
            if limites.left <= destino.x <= limites.right and limites.top <= destino.y <= limites.bottom:
                self.posicao = destino
                self.rebater(jogador, normal, RESTITUICAO_CORPO)
                return

        # Se o centro entrou no corpo ou o piso bloqueou a saída, procura o lado livre mais próximo.
        x = max(limites.left, min(limites.right, self.posicao.x))
        y = max(limites.top, min(limites.bottom, self.posicao.y))
        saidas = (
            (pygame.Vector2(area.left - self.raio, y), (-1, 0)),
            (pygame.Vector2(area.right + self.raio, y), (1, 0)),
            (pygame.Vector2(x, area.top - self.raio), (0, -1)),
            (pygame.Vector2(x, area.bottom + self.raio), (0, 1)),
        )
        livres = (
            (destino, normal) for destino, normal in saidas
            if limites.left <= destino.x <= limites.right and limites.top <= destino.y <= limites.bottom
        )
        saida = min(livres, key=lambda opcao: self.posicao.distance_squared_to(opcao[0]), default=None)
        if saida is not None:
            self.posicao, normal = saida
            self.rebater(jogador, pygame.Vector2(normal), RESTITUICAO_CORPO)

    def rebater(self, jogador, normal, restituicao, velocidade_minima=0):
        velocidade_jogador = pygame.Vector2(jogador.velocidade_x, jogador.velocidade_y)
        velocidade_normal = (self.velocidade - velocidade_jogador).dot(normal)
        if velocidade_normal < 0:
            rebote = max(velocidade_minima, -velocidade_normal * restituicao)
            self.velocidade += normal * (rebote - velocidade_normal)
            if self.velocidade.length_squared() > VELOCIDADE_MAXIMA_BOLA ** 2:
                self.velocidade.scale_to_length(VELOCIDADE_MAXIMA_BOLA)

    def atualizar(self, dt, largura, piso, jogadores, obstaculos=()):
        limite_piso = piso - self.raio
        if self.posicao.y < limite_piso or self.velocidade.y < 0:
            self.posicao.y += self.velocidade.y * dt + GRAVIDADE * dt ** 2 / 2
            self.velocidade.y += GRAVIDADE * dt
        self.posicao.x += self.velocidade.x * dt
        limite_direita = largura - self.raio
        limites = pygame.Rect(
            self.raio, self.raio, limite_direita - self.raio, limite_piso - self.raio
        )
        for jogador in jogadores:
            self.colidir_cabeca(jogador)
            self.colidir_corpo(jogador, limites)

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
        elif self.posicao.y >= limite_piso:
            self.posicao.y = limite_piso
            if self.velocidade.y > 0:
                quique = self.velocidade.y * RESTITUICAO_BOLA
                self.velocidade.y = -quique if quique >= VELOCIDADE_MINIMA_QUIQUE else 0
            self.velocidade.x *= 1 - ATRITO_PISO * dt
            if abs(self.velocidade.x) < 12:
                self.velocidade.x = 0

        metade = pygame.Vector2(self.raio, self.raio)
        for obstaculo in obstaculos:
            contato = obstaculo.contato(self.posicao, metade, limites, circular=True)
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


class ColecionaveisPartida:
    def __init__(self, contadores, largura, piso, altura_jogador):
        self.contadores = contadores
        self.ativos = []
        self.agendados = deque()

        tipos = list(contadores)
        imagens = {tipo: self.carregar_imagem(tipo) for tipo in tipos}
        if randint(3, 4) == 4:
            tipos.append(choice(tipos))
        shuffle(tipos)

        limite_superior = max(0, piso - altura_jogador - int(ALTURA_MAXIMA_PULO))
        faixa = (DURACAO_PARTIDA - 10) // len(tipos)

        for indice, tipo in enumerate(tipos):
            segundo = randrange(5 + indice * faixa, 5 + (indice + 1) * faixa)
            imagem = imagens[tipo]
            area = imagem.get_rect(
                x=randint(0, largura - imagem.get_width()),
                y=randint(limite_superior, piso - imagem.get_height()),
            )
            self.agendados.append((segundo, tipo, imagem, area))

    @staticmethod
    def carregar_imagem(tipo):
        imagem = pygame.image.load(f"colecionaveis/imagens/{tipo}.png").convert_alpha()
        imagem = imagem.subsurface(imagem.get_bounding_rect(128))
        escala = TAMANHO_COLECIONAVEL / max(imagem.get_size())
        return pygame.transform.scale_by(imagem, escala)

    def atualizar(self, segundos_decorridos, jogadores):
        while self.agendados and self.agendados[0][0] <= segundos_decorridos:
            _, tipo, imagem, area = self.agendados.popleft()
            self.ativos.append((tipo, imagem, area))

        areas_jogadores = [jogador.retangulo() for jogador in jogadores]
        restantes = []
        for tipo, imagem, area in self.ativos:
            if area.collidelist(areas_jogadores) >= 0:
                self.contadores[tipo] += 1
            else:
                restantes.append((tipo, imagem, area))
        self.ativos = restantes

    def desenhar(self, tela):
        for _, imagem, area in self.ativos:
            tela.blit(imagem, area)


def tela_partida(tela, jogador1, jogador2, mapa_escolhido, contadores_colecionaveis):
    largura, altura = tela.get_size()
    arquivo_fundo, altura_relativa_piso = CENARIOS_PARTIDA[mapa_escolhido]
    fundo = carregar_fundo(arquivo_fundo, largura, altura)
    piso = round(altura * altura_relativa_piso)
    imagem_gol = pygame.image.load("objetos_partida/barra_jogo.png").convert_alpha()
    imagem_gol = imagem_gol.subsurface(imagem_gol.get_bounding_rect())
    largura_gol = round(imagem_gol.get_width() * ALTURA_GOL / imagem_gol.get_height())
    gol_esquerdo = pygame.transform.smoothscale(imagem_gol, (largura_gol, ALTURA_GOL))
    gol_direito = pygame.transform.flip(gol_esquerdo, True, False)
    posicao_gol_esquerdo = gol_esquerdo.get_rect(bottomleft=(0, piso))
    posicao_gol_direito = gol_direito.get_rect(bottomright=(largura, piso))
    # Recorta a faixa horizontal no topo da imagem do gol, já sem a margem transparente.
    inicio_travessao = round(largura_gol * 80 / imagem_gol.get_width())
    espessura_travessao = round(ALTURA_GOL * 20 / imagem_gol.get_height())
    largura_travessao = largura_gol - inicio_travessao
    travessao_esquerdo = pygame.Rect(
        inicio_travessao, posicao_gol_esquerdo.top, largura_travessao, espessura_travessao
    )
    travessao_direito = pygame.Rect(
        posicao_gol_direito.left, posicao_gol_direito.top, largura_travessao, espessura_travessao
    )
    obstaculos = (
        Obstaculo(travessao_esquerdo),
        Obstaculo(travessao_direito),
    )
    # Na imagem recortada, a borda interna da barra vertical começa em x = 156.
    linha_gol = round(largura_gol * 156 / imagem_gol.get_width())
    gols = (
        (posicao_gol_esquerdo.left + linha_gol, -1, travessao_esquerdo.bottom, "jogador_2"),
        (posicao_gol_direito.right - linha_gol, 1, travessao_direito.bottom, "jogador_1"),
    )
    relogio = pygame.time.Clock()

    jogadores = (
        Jogador(jogador1, CONTROLES_JOGADOR_1, largura // 4, piso, virar=False),
        Jogador(jogador2, CONTROLES_JOGADOR_2, 3 * largura // 4, piso, virar=True),
    )
    posicao_inicial_bola = (largura // 2, altura // 3)
    bola = Bola(*posicao_inicial_bola)
    itens = ColecionaveisPartida(contadores_colecionaveis, largura, piso, jogadores[0].imagem.get_height())
    placar = criar_placar()
    fonte_placar = pygame.font.Font(None, 54)
    fonte_tempo = pygame.font.Font(None, 38)
    texto_placar = None
    fundo_placar = pygame.Rect(0, 0, 152, 88)
    fundo_placar.midtop = (largura // 2, 18)
    inicio = pygame.time.get_ticks()
    bola_liberada_em = inicio

    while True:
        dt = min(relogio.tick(60) / 1000, 1 / 30)
        agora = pygame.time.get_ticks()
        segundos_decorridos = (agora - inicio) // 1000
        tempo_restante = max(0, DURACAO_PARTIDA - segundos_decorridos)
        bola_em_jogo = agora >= bola_liberada_em

        chutes = []
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair"
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    return "mapas"
                if tempo_restante > 0:
                    for jogador in jogadores:
                        jogador.pular(evento.key, piso)
                        if bola_em_jogo and evento.key == jogador.controles["chute"]:
                            chutes.append(jogador)

        if tempo_restante > 0:
            teclas = pygame.key.get_pressed()
            for jogador in jogadores:
                jogador.atualizar(teclas, dt, largura, piso, obstaculos)
            itens.atualizar(segundos_decorridos, jogadores)

        if tempo_restante > 0 and bola_em_jogo:
            posicao_anterior = bola.posicao.copy()
            for jogador in chutes:
                if bola.chutar(jogador):
                    break
            bola.atualizar(dt, largura, piso, jogadores, obstaculos)
            for linha, sentido, topo, jogador_ponto in gols:
                if bola.cruzou_linha_do_gol(posicao_anterior, linha, sentido, topo, piso):
                    placar[jogador_ponto] += 1
                    bola.reiniciar(*posicao_inicial_bola)
                    bola_liberada_em = agora + PAUSA_BOLA_APOS_GOL_MS
                    for jogador in jogadores:
                        jogador.reiniciar()
                    texto_placar = None
                    break

        tela.blit(fundo, (0, 0))
        tela.blit(gol_esquerdo, posicao_gol_esquerdo)
        tela.blit(gol_direito, posicao_gol_direito)
        pygame.draw.rect(tela, (25, 25, 25), fundo_placar, border_radius=8)
        if texto_placar is None:
            texto_placar = fonte_placar.render(
                f"{placar['jogador_1']} a {placar['jogador_2']}", True, (255, 255, 255)
            )
            posicao_placar = texto_placar.get_rect(
                midtop=(fundo_placar.centerx, fundo_placar.top + 8)
            )
        tela.blit(texto_placar, posicao_placar)
        texto_tempo = fonte_tempo.render(f"{tempo_restante:02d}s", True, (255, 210, 90))
        posicao_tempo = texto_tempo.get_rect(midbottom=(fundo_placar.centerx, fundo_placar.bottom - 8))
        tela.blit(texto_tempo, posicao_tempo)
        for jogador in jogadores:
            jogador.desenhar(tela)
        bola.desenhar(tela)
        itens.desenhar(tela)
        pygame.display.flip()
