#---------------- NPC (adversario controlado pelo computador) ----------------
#o NPC joga como o jogador 2: defende o gol da direita e ataca o da esquerda

DISTANCIA_CHUTE_NPC = 100       #distancia maxima para tentar o chute
ALCANCE_PULO_NPC = 135          #distancia horizontal para tentar cabecear
PAUSA_ENTRE_PULOS_MS = 350      #espera entre um pulo e outro
FOLGA_ATRAS_DA_BOLA = 42        #o NPC fica um pouco a direita da bola para chutar para a esquerda
ZONA_MORTA = 12                 #nao anda se ja estiver perto do alvo


class TeclasVirtuais:
    #finge ser o resultado de pygame.key.get_pressed() para as teclas do NPC
    def __init__(self, pressionadas):
        self.pressionadas = pressionadas

    def __getitem__(self, tecla):
        return tecla in self.pressionadas


class NPC:
    def __init__(self, jogador):
        self.jogador = jogador
        self.ultimo_pulo = -PAUSA_ENTRE_PULOS_MS

    def decidir(self, bola, colecionaveis_ativos, largura, piso, agora):
        """Devolve as acoes que o NPC quer fazer neste frame."""
        acoes = {"esquerda": False, "direita": False, "baixo": False,
                 "pular": False, "chute": False}
        jogador = self.jogador

        #antecipa um pouco para onde a bola esta indo
        bola_x = bola.posicao.x + bola.velocidade.x * 0.3
        bola_x = max(bola.raio, min(largura - bola.raio, bola_x))

        if bola_x <= largura * 0.4 and bola.velocidade.x <= 60:
            #bola longe e indo para o outro lado: fica entre a bola e o proprio gol
            alvo_x = bola_x + (largura - bola_x) * 0.55
        else:
            #vai para tras da bola (lado direito) para chutar para a esquerda
            alvo_x = bola_x + FOLGA_ATRAS_DA_BOLA
            #se a bola esta muito longe, aproveita para pegar o colecionavel mais perto
            if colecionaveis_ativos and bola_x < jogador.x - 300:
                area_item = min(colecionaveis_ativos,
                                key=lambda item: abs(item[2].centerx - jogador.x))[2]
                alvo_x = area_item.centerx

        #anda ate o alvo (a zona morta evita o personagem ficar tremendo)
        if alvo_x < jogador.x - ZONA_MORTA:
            acoes["esquerda"] = True
        elif alvo_x > jogador.x + ZONA_MORTA:
            acoes["direita"] = True

        no_chao = jogador.y >= piso or jogador.apoiado_em_obstaculo
        distancia_bola = bola.posicao.x - jogador.x      #>0: bola entre o NPC e o gol dele
        distancia_frente = distancia_bola * jogador.direcao

        #bola colada atras dele: anda na direcao dela para virar de frente, senao ele trava parado
        bola_perto = abs(distancia_bola) < DISTANCIA_CHUTE_NPC + FOLGA_ATRAS_DA_BOLA
        if bola_perto and distancia_frente < 0:
            acoes["esquerda"] = distancia_bola < 0
            acoes["direita"] = distancia_bola > 0
            #se a bola esta entre ele e o gol dele, pula por cima para nao empurrar para dentro
            if distancia_bola > 0 and no_chao and agora - self.ultimo_pulo >= PAUSA_ENTRE_PULOS_MS:
                acoes["pular"] = True
                self.ultimo_pulo = agora

        #pula para cabecear quando a bola esta alta e perto
        bola_alta = bola.posicao.y < jogador.y - 50
        perto_x = abs(distancia_bola) < ALCANCE_PULO_NPC
        if no_chao and bola_alta and perto_x and agora - self.ultimo_pulo >= PAUSA_ENTRE_PULOS_MS:
            acoes["pular"] = True
            self.ultimo_pulo = agora

        #chuta quando a bola esta na frente e na altura do pe (mesmo chute do jogador)
        altura_bola = jogador.y - bola.posicao.y
        if 0 <= distancia_frente <= DISTANCIA_CHUTE_NPC and -30 <= altura_bola <= 80:
            acoes["chute"] = True

        return acoes
