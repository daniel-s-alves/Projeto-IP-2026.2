import pygame

CONTROLES_JOGADOR_1 = {
    "pular": pygame.K_w,
    "esquerda": pygame.K_a,
    "direita": pygame.K_d,
    "baixo": pygame.K_s,
    "chute": pygame.K_e,
}

CONTROLES_JOGADOR_2 = {
    "pular": pygame.K_UP,
    "esquerda": pygame.K_LEFT,
    "direita": pygame.K_RIGHT,
    "baixo": pygame.K_DOWN,
    "chute": pygame.K_m,
}

def carregar_personagem(arquivo, altura, virar, alpha_minimo=1):
    imagem = pygame.image.load("personagens/" + arquivo).convert_alpha()

    #corta o espaço vazio em volta da imagem:
    imagem = imagem.subsurface(imagem.get_bounding_rect(alpha_minimo)).copy()

    #vira o personagem de lado:
    if virar:
        imagem = pygame.transform.flip(imagem, True, False)

    #muda o tamanho da imagem
    largura = int(imagem.get_width() * altura / imagem.get_height())
    imagem = pygame.transform.smoothscale(imagem, (largura, altura))
    return imagem

def carregar_icone(arquivo, tamanho):
    imagem = pygame.image.load("icones_telas/" + arquivo).convert_alpha()

    #corta o espaço vazio:
    imagem = imagem.subsurface(imagem.get_bounding_rect()).copy()

    #muda o tamanho sem deformar:
    proporcao = tamanho / max(imagem.get_width(), imagem.get_height())
    nova_largura = int(imagem.get_width() * proporcao)
    nova_altura = int(imagem.get_height() * proporcao)
    imagem = pygame.transform.smoothscale(imagem, (nova_largura, nova_altura))
    return imagem

#-------------- FUNCOES TELA 2-----------------------
def carregar_cabeca(arquivo, parte_de_cima, largura_caixa, altura_caixa):
    imagem = pygame.image.load("personagens/" + arquivo).convert_alpha()

    #corta o espaço vazio
    imagem = imagem.subsurface(imagem.get_bounding_rect(128)).copy()

    #fica so com a cabeca
    corte = int(imagem.get_height() * parte_de_cima)
    imagem = imagem.subsurface((0, 0, imagem.get_width(), corte)).copy()
    imagem = imagem.subsurface(imagem.get_bounding_rect(128)).copy()

    #muda o tamanho sem deformar:
    proporcao = min(largura_caixa / imagem.get_width(), altura_caixa / imagem.get_height())
    nova_largura = int(imagem.get_width() * proporcao)
    nova_altura = int(imagem.get_height() * proporcao)
    imagem = pygame.transform.smoothscale(imagem, (nova_largura, nova_altura))
    return imagem

#serve para personagens ainda nao desbloqueados
def criar_silhueta(imagem):
    # pinta de preto tudo o que não é transparente  
    mascara = pygame.mask.from_surface(imagem)
    silhueta = mascara.to_surface(setcolor=(0, 0, 0, 255), unsetcolor=(0, 0, 0, 0))
    return silhueta

def carregar_fundo(caminho, largura, altura):
    imagem = pygame.image.load(caminho).convert()

    # ajusta a imagem para o tamanho da tela
    imagem = pygame.transform.smoothscale(imagem, (largura, altura))
    return imagem

def carregar_cadeado(caminho, altura):
    imagem = pygame.image.load(caminho).convert_alpha()

    # corta o espaço vazio em volta
    imagem = imagem.subsurface(imagem.get_bounding_rect()).copy()

    # muda o tamanho sem deformar
    largura = int(imagem.get_width() * altura / imagem.get_height())
    imagem = pygame.transform.smoothscale(imagem, (largura, altura))
    return imagem

#-------------FUNCOES TELA 3--------------------
#carta dos mapas
branco = (255, 255, 255)
azul_escuro = (25, 25, 100)
dourado = (240, 190, 50)
cinza_claro = (240, 240, 250)
cinza_hover = (140, 140, 170)

#carta sera usada para termos as informações de cada mapa, como imagem, texto, moldura e rotulo
def criar_carta_mapa(numero, id_mapa, nome, arquivo, fonte):
    x = 52 + 400 * numero
    moldura = pygame.Rect(x, 262, 376, 220) #imagem
    rotulo = pygame.Rect(x, 494, 376, 54)   #nome do mapa

    #imagem do mapa
    imagem = carregar_fundo(arquivo, 364, 208)
    texto = fonte.render(nome, True, azul_escuro)

    #versao mais escura da imagem (usada quando o mouse esta em cima)
    imagem_escura = imagem.copy()
    imagem_escura.fill((150, 150, 150), special_flags=pygame.BLEND_RGB_MULT)

    carta = {
        "id": id_mapa,
        "imagem": imagem,
        "imagem_escura": imagem_escura,
        "texto": texto,
        "moldura": moldura,
        "rotulo": rotulo,
    }
    return carta

#e a desenhar_carta_mapa ira servir para desenharmos na tela um do lado do outro
def desenhar_carta_mapa(tela, carta, escolhido, mouse):
    imagem = carta["imagem"]
    if escolhido:
        cor_moldura = dourado
        cor_rotulo = dourado
    elif carta["moldura"].collidepoint(mouse) or carta["rotulo"].collidepoint(mouse):
        cor_moldura = cinza_hover
        cor_rotulo = cinza_hover
        imagem = carta["imagem_escura"]
    else:
        cor_moldura = branco
        cor_rotulo = cinza_claro

    #imagem do mapa
    pygame.draw.rect(tela, cor_moldura, carta["moldura"], border_radius=15)
    tela.blit(imagem, imagem.get_rect(center=carta["moldura"].center))
    pygame.draw.rect(tela, azul_escuro, carta["moldura"], 5, border_radius=15)

    #nome do mapa
    pygame.draw.rect(tela, cor_rotulo, carta["rotulo"], border_radius=15)
    pygame.draw.rect(tela, azul_escuro, carta["rotulo"], 4, border_radius=15)
    tela.blit(carta["texto"], carta["texto"].get_rect(center=carta["rotulo"].center))

#--------------FUNCOES LOJA-----------------
#cores que serao utilizadas na loja
azul_noite = (25, 28, 60)
preto_borda = (30, 30, 45)
verde_texto = (30, 140, 60)
vermelho_texto = (200, 40, 40)
cinza_texto = (120, 120, 130)

#colecionaveis que existem no jogo (mesmos nomes do counters.py)
tipos_colecionaveis = ["lata_de_pitu", "redbull", "luva_de_boxe"]

#serve para personagens e colecionaveis: corta o espaço vazio e cabe dentro da caixa
def carregar_imagem_caixa(caminho, largura_caixa, altura_caixa):
    imagem = pygame.image.load(caminho).convert_alpha()
    imagem = imagem.subsurface(imagem.get_bounding_rect(128)).copy()

    proporcao = min(largura_caixa / imagem.get_width(), altura_caixa / imagem.get_height())
    nova_largura = int(imagem.get_width() * proporcao)
    nova_altura = int(imagem.get_height() * proporcao)
    return pygame.transform.smoothscale(imagem, (nova_largura, nova_altura))

def criar_texto_contorno(texto, fonte, cor, cor_contorno, espessura):
    texto_cor = fonte.render(texto, True, cor)
    texto_contorno = fonte.render(texto, True, cor_contorno)

    #desenha o texto do contorno do texto "loja de skins"
    imagem = pygame.Surface((texto_cor.get_width() + espessura * 2, texto_cor.get_height() + espessura * 2), pygame.SRCALPHA)
    for x in range(espessura * 2 + 1):
        for y in range(espessura * 2 + 1):
            imagem.blit(texto_contorno, (x, y))
    imagem.blit(texto_cor, (espessura, espessura))
    return imagem

def pode_comprar(custo, contadores):
    #so pode comprar se tiver todos os colecionaveis do custo
    for tipo, quantidade in custo:
        if contadores[tipo] < quantidade:
            return False
    return True

def comprar_skin(custo, contadores):
    #tira do contador o que a skin custou
    for tipo, quantidade in custo:
        contadores[tipo] = contadores[tipo] - quantidade

def desenhar_custos(superficie, custo, icones, fonte, centro_x, centro_y, espaco):
    #desenha os custos lado a lado (icone + numero), centralizados em centro_x
    textos = []
    largura_total = espaco * (len(custo) - 1)
    for tipo, quantidade in custo:
        texto = fonte.render(str(quantidade), True, preto_borda)
        textos.append(texto)
        largura_total = largura_total + icones[tipo].get_width() + 4 + texto.get_width()

    x = centro_x - largura_total // 2
    for numero in range(len(custo)):
        icone = icones[custo[numero][0]]
        superficie.blit(icone, icone.get_rect(midleft=(x, centro_y)))
        x = x + icone.get_width() + 4
        superficie.blit(textos[numero], textos[numero].get_rect(midleft=(x, centro_y)))
        x = x + textos[numero].get_width() + espaco

#monta o que sera exibido na tela o card com o personagem e o preço de cada skin
def montar_card(fundo_card, largura, altura, id_skin, nome, fonte_nome):
    #usa a imagem do fundo do card (528x868) em qualquer tamanho e coloca o personagem e o nome
    fator_x = largura / 528
    fator_y = altura / 868
    card = pygame.transform.smoothscale(fundo_card, (largura, altura))

    #carrega os personagens
    personagem = carregar_imagem_caixa("personagens/" + id_skin + ".png", int(420 * fator_x), int(390 * fator_y))
    card.blit(personagem, personagem.get_rect(midbottom=(largura // 2, int(446 * fator_y))))

    texto_nome = fonte_nome.render(nome, True, preto_borda)
    card.blit(texto_nome, texto_nome.get_rect(center=(largura // 2, int(534 * fator_y))))
    return card

#a "carta" guarda as informacoes de cada skin: imagem do card, versao escura, area do mouse...
def criar_carta_skin(numero, id_skin, nome, custo, comprada, fundo_card, fontes, icones):
    #primeira linha com 5 cards e segunda com 4 (centralizados)
    if numero < 5:
        area = pygame.Rect(60 + 237 * numero, 122, 214, 296)
    else:
        area = pygame.Rect(178 + 237 * (numero - 5), 446, 214, 296)

    #card pequeno e card grande (o que abre ao clicar)
    imagem = montar_card(fundo_card, 214, 296, id_skin, nome, fontes["nome_carta"])
    imagem_popup = montar_card(fundo_card, 412, 682, id_skin, nome, fontes["nome_popup"])

    #custos (ou "COMPRADA") no card pequeno
    if comprada:
        texto = fontes["custo_carta"].render("COMPRADA", True, verde_texto)
        imagem.blit(texto, texto.get_rect(center=(107, 249)))
    else:
        desenhar_custos(imagem, custo, icones, fontes["custo_carta"], 107, 249, 10)

    #versao mais escura do card (usada quando o mouse esta em cima)
    imagem_escura = imagem.copy()
    imagem_escura.fill((170, 170, 170), special_flags=pygame.BLEND_RGB_MULT)

    #informacoes de cada carta de cada personagem
    carta = {
        "id": id_skin,
        "nome": nome,
        "custo": custo,
        "imagem": imagem,
        "imagem_escura": imagem_escura,
        "imagem_popup": imagem_popup,
        "area": area,
    }
    return carta

#desenha como aparecera a skin quando o mouse assar por cima, clara se nao passar por cima, escura se passar por cima
def desenhar_carta_skin(tela, carta, mouse):
    if carta["area"].collidepoint(mouse):
        tela.blit(carta["imagem_escura"], carta["area"])
    else:
        tela.blit(carta["imagem"], carta["area"])

#iremos utilizar para desenhar os contadores no canto duperior direito
def desenhar_contadores(tela, contadores, icones, fonte):
    #os tres contadores do canto superior direito
    for numero in range(len(tipos_colecionaveis)):
        tipo = tipos_colecionaveis[numero]
        x = 838 + 144 * numero
        pilula = pygame.Rect(x, 26, 131, 59)
        pygame.draw.rect(tela, azul_noite, pilula, border_radius=30)
        pygame.draw.rect(tela, cinza_claro, pilula, 3, border_radius=30)

        tela.blit(icones[tipo], icones[tipo].get_rect(center=(x + 33, 56)))
        texto = fonte.render(str(contadores[tipo]), True, branco)
        tela.blit(texto, texto.get_rect(center=(x + 92, 56)))

def criar_fundo_borrado(tela):
    #tira uma "foto" da tela, borra (diminui e aumenta de novo) e escurece
    largura = tela.get_width()
    altura = tela.get_height()
    pequena = pygame.transform.smoothscale(tela.copy(), (largura // 10, altura // 10))
    borrada = pygame.transform.smoothscale(pequena, (largura, altura))
    borrada.fill((130, 130, 130), special_flags=pygame.BLEND_RGB_MULT)
    return borrada

def desenhar_popup_skin(tela, area, carta, comprada, pode, fontes, icones):
    #card grande que aparece quando clica em uma skin
    tela.blit(carta["imagem_popup"], area)

    #aviso em cima dos custos
    if comprada:
        aviso = "JÁ COMPRADA"
        cor = verde_texto
    elif not pode:
        aviso = "COLECIONÁVEIS INSUFICIENTES"
        cor = vermelho_texto
    else:
        aviso = "CUSTO"
        cor = cinza_texto
    texto_aviso = fontes["aviso"].render(aviso, True, cor)
    tela.blit(texto_aviso, texto_aviso.get_rect(center=(area.centerx, area.y + 482)))

    desenhar_custos(tela, carta["custo"], icones, fontes["custo_popup"], area.centerx, area.y + 534, 24)

#---------------SOM------------------
musica_ligada = True
VOLUME_MUSICA = 0.5

def aplicar_volume():
    if musica_ligada:
        pygame.mixer.music.set_volume(VOLUME_MUSICA)
    else:
        pygame.mixer.music.set_volume(0)

def alternar_musica():
    global musica_ligada
    musica_ligada = not musica_ligada
    aplicar_volume()

def parar_musica():
    #para a musica de fundo quando inicia a partida
    pygame.mixer.music.stop()

def tocar_musica_menu():
    #volta a tocar a musica do menu após partidas
    pygame.mixer.music.load("music/musica_menu.mp3")
    pygame.mixer.music.play(-1)
    aplicar_volume()

def tocar_musica_resultado(arquivo):
    pygame.mixer.music.load(arquivo)
    pygame.mixer.music.play(-1)
    aplicar_volume()

def tocar_efeito(som):
    #toca um efeito sonoro, a nao ser que o som esteja desligado
    if musica_ligada:
        som.play()

#--------------FUNCOES PARTIDA-----------------
def carregar_gol(altura):
    #carrega a imagem do gol, corta o espaco vazio e muda o tamanho sem deformar
    imagem = pygame.image.load("objetos_partida/barra_jogo.png").convert_alpha()
    imagem = imagem.subsurface(imagem.get_bounding_rect())
    largura = round(imagem.get_width() * altura / imagem.get_height())
    return pygame.transform.smoothscale(imagem, (largura, altura))

def carregar_imagem_colecionavel(tipo, tamanho):
    #carrega o colecionavel
    imagem = pygame.image.load("colecionaveis/imagens/" + tipo + ".png").convert_alpha()
    imagem = imagem.subsurface(imagem.get_bounding_rect(128))
    escala = tamanho / max(imagem.get_size())
    return pygame.transform.scale_by(imagem, escala)

#painel com os comandos de cada jogador, instrucoes durante a partida
#cores do painel de comandos
preto_tecla = (17, 17, 17)
fundo_painel = (255, 255, 255, 215)   #branco quase sem transparencia, para o desenho preto aparecer bem

def desenhar_tecla(superficie, area, letra, fonte):
    #tecla com borda preta que sera a tecla de chute, o personagem da esquerda "E" e o da direita "M"
    pygame.draw.rect(superficie, branco, area, border_radius=10)
    pygame.draw.rect(superficie, preto_tecla, area, 4, border_radius=10)
    texto = fonte.render(letra, True, preto_tecla)
    superficie.blit(texto, texto.get_rect(center=area.center))

def criar_painel_controles(icone_chute, tecla_chute, imagem_movimento, fonte):
    painel = pygame.Surface((330, 112), pygame.SRCALPHA)

    #caixa da esquerda: icone do chute + tecla do chute
    caixa_chute = pygame.Rect(0, 0, 160, 112)
    pygame.draw.rect(painel, fundo_painel, caixa_chute, border_radius=16)
    pygame.draw.rect(painel, azul_escuro, caixa_chute, 3, border_radius=16)
    painel.blit(icone_chute, icone_chute.get_rect(center=(48, 56)))
    desenhar_tecla(painel, pygame.Rect(98, 34, 44, 44), tecla_chute, fonte)

    #caixa da direita: imagem com as teclas de movimento
    caixa_movimento = pygame.Rect(172, 0, 158, 112)
    pygame.draw.rect(painel, fundo_painel, caixa_movimento, border_radius=16)
    pygame.draw.rect(painel, azul_escuro, caixa_movimento, 3, border_radius=16)
    painel.blit(imagem_movimento, imagem_movimento.get_rect(center=caixa_movimento.center))
    return painel

def criar_painel_npc(fonte):
    #placa pequena no lugar do painel de controles quando o jogador 2 e o computador
    painel = pygame.Surface((120, 56), pygame.SRCALPHA)
    retangulo = painel.get_rect()
    pygame.draw.rect(painel, fundo_painel, retangulo, border_radius=16)
    pygame.draw.rect(painel, azul_escuro, retangulo, 3, border_radius=16)
    texto = fonte.render("NPC", True, azul_escuro)
    painel.blit(texto, texto.get_rect(center=retangulo.center))
    return painel

#---------FUNCOES TELA RESULTADO-----------
amarelo_faixa = (255, 215, 0)   #cor que sera utilizada

def descobrir_vencedor(placar):
    #devolve 1 se o jogador 1 ganhou, 2 se o jogador 2 ganhou e 0 se empatou
    if placar["jogador_1"] > placar["jogador_2"]:
        return 1
    elif placar["jogador_2"] > placar["jogador_1"]:
        return 2
    else:
        return 0

def desenhar_faixa(tela, centro, largura, texto):
    #faixa amarela com borda preta embaixo do personagem ("CAMPEAO", "JOGADOR 1"...)
    faixa = pygame.Rect(0, 0, largura, 48)
    faixa.center = centro
    pygame.draw.rect(tela, preto_borda, faixa.move(0, 4), border_radius=10)
    pygame.draw.rect(tela, amarelo_faixa, faixa, border_radius=10)
    pygame.draw.rect(tela, preto_borda, faixa, 4, border_radius=10)
    tela.blit(texto, texto.get_rect(center=faixa.center))
