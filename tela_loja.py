import pygame
import functions
from functions import carregar_fundo, carregar_icone, carregar_imagem_caixa, criar_texto_contorno
from functions import criar_carta_skin, desenhar_carta_skin, desenhar_contadores, desenhar_popup_skin
from functions import criar_fundo_borrado, pode_comprar, comprar_skin, tipos_colecionaveis
from button import criar_botoes_loja, desenhar_botao_seta, desenhar_botao_fechar, desenhar_botao_comprar

#cores que serao utilizadas na loja:
branco = (255, 255, 255)
amarelo = (255, 215, 0)
preto_borda = (30, 30, 45)

#IMAGENS
arquivo_fundo = "cenarios/imagem_fundo_tela_inicial.png"
arquivo_seta_voltar = "voltar.png"
arquivo_card = "icones_telas/fundo_personagem.png"

#quanto cada skin vai custar:
lista_skins = [
    ("lula", "LULA", [("lata_de_pitu", 13)]),
    ("bolsonaro", "BOLSONARO", [("lata_de_pitu", 22)]),
    ("manuel_gomes", "MANOEL GOMES", [("lata_de_pitu", 1)]),
    ("claude", "CLAUDE", [("redbull", 10), ("lata_de_pitu", 3), ("luva_de_boxe", 3)]),
    ("lalo", "LALO", [("luva_de_boxe", 15), ("redbull", 5)]),
    ("duque", "DUQUE", [("lata_de_pitu", 20), ("redbull", 20), ("luva_de_boxe", 20)]),
    ("jane", "PATRICK JANE", [("lata_de_pitu", 20), ("redbull", 12)]),
    ("elon_musk", "ELON MUSK", [("lata_de_pitu", 50), ("luva_de_boxe", 50), ("redbull", 50)]),
    ("papai_noel", "PAPAI NOEL", [("redbull", 12), ("luva_de_boxe", 12)]),
]

def tela_loja(tela, contadores, skins_compradas):
    largura = tela.get_width()
    altura = tela.get_height()
    relogio = pygame.time.Clock()

    #fontes
    fontes = {
        "titulo": pygame.font.SysFont("arial", 56, bold=True),
        "contador": pygame.font.SysFont("arial", 34, bold=True),
        "nome_carta": pygame.font.SysFont("arial", 18, bold=True),
        "custo_carta": pygame.font.SysFont("arial", 22, bold=True),
        "nome_popup": pygame.font.SysFont("arial", 44, bold=True),
        "aviso": pygame.font.SysFont("arial", 20, bold=True),
        "custo_popup": pygame.font.SysFont("arial", 42, bold=True),
        "comprar": pygame.font.SysFont("arial", 44, bold=True),
    }

    #botoes
    botao_voltar, botao_fechar, botao_comprar, area_popup = criar_botoes_loja(largura, altura)

    #imagens
    fundo = carregar_fundo(arquivo_fundo, largura, altura)
    seta_voltar = carregar_icone(arquivo_seta_voltar, 45)
    fundo_card = pygame.image.load(arquivo_card).convert_alpha()

    #icones dos colecionaveis em tres tamanhos (contador, card pequeno e card grande)
    icones_contador = {}
    icones_carta = {}
    icones_popup = {}
    for tipo in tipos_colecionaveis:
        caminho = "colecionaveis/imagens/" + tipo + ".png"
        icones_contador[tipo] = carregar_imagem_caixa(caminho, 46, 46)
        icones_carta[tipo] = carregar_imagem_caixa(caminho, 34, 34)
        icones_popup[tipo] = carregar_imagem_caixa(caminho, 64, 64)

    #textos
    texto_titulo = criar_texto_contorno("LOJA DE SKINS", fontes["titulo"], amarelo, preto_borda, 4)
    texto_comprar = criar_texto_contorno("COMPRAR", fontes["comprar"], branco, preto_borda, 3)
    texto_comprada = criar_texto_contorno("COMPRADA", fontes["comprar"], branco, preto_borda, 3)

    #cria uma "carta" para cada skin
    cartas = []
    for numero in range(len(lista_skins)):
        id_skin = lista_skins[numero][0]
        nome = lista_skins[numero][1]
        custo = lista_skins[numero][2]
        comprada = id_skin in skins_compradas
        cartas.append(criar_carta_skin(numero, id_skin, nome, custo, comprada, fundo_card, fontes, icones_carta))

    aberta = None   #a skin que for aberta vai ser armazenada para que possamos contabilizar a compra

    fundo_borrado = None    #o fundo ira se borrar quando alguem clicar em uma skin para comprar

    while True:     #eventos e cliques
        mouse = pygame.mouse.get_pos()

        #eventos
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair"

            if evento.type == pygame.MOUSEBUTTONDOWN:
                if aberta == None:
                    #nenhum card aberto: voltar ou abrir uma skin
                    if botao_voltar.collidepoint(evento.pos):
                        return "voltar"

                    for numero in range(len(cartas)):
                        if cartas[numero]["area"].collidepoint(evento.pos):
                            aberta = numero

                else:
                    #card grande aberto
                    carta = cartas[aberta]
                    comprada = carta["id"] in skins_compradas
                    pode = pode_comprar(carta["custo"], contadores)

                    if botao_fechar.collidepoint(evento.pos):       #fechou o card da skin, o fundo volta ao normal e nao tem mais nada aberto
                        aberta = None
                        fundo_borrado = None

                    elif botao_comprar.collidepoint(evento.pos):     #comprou a skin
                        if pode and not comprada:
                            comprar_skin(carta["custo"], contadores)
                            skins_compradas.append(carta["id"])
                            #cria a carta de novo para mostrar "COMPRADA"

                            cartas[aberta] = criar_carta_skin(aberta, carta["id"], carta["nome"], carta["custo"], True, fundo_card, fontes, icones_carta)
                            fundo_borrado = None

                    elif not area_popup.collidepoint(evento.pos):   #se clicar no botao de x ou fora do card os dois cotam para fechar
                        #clicou fora do card grande: fecha
                        aberta = None
                        fundo_borrado = None

        #com o card aberto, o mouse nao deve escurecer o que esta atras
        if aberta == None:
            mouse_fundo = mouse
        else:
            mouse_fundo = (-1, -1)

        #fundo e titulo
        tela.blit(fundo, (0, 0))
        tela.blit(texto_titulo, texto_titulo.get_rect(midleft=(132, 64)))
        desenhar_botao_seta(tela, botao_voltar, mouse_fundo, seta_voltar)

        #cards das skins
        for numero in range(len(cartas)):
            desenhar_carta_skin(tela, cartas[numero], mouse_fundo)

        #se tem um card aberto, borra e escurece o que esta atras
        if aberta != None:
            if fundo_borrado == None:
                fundo_borrado = criar_fundo_borrado(tela)
            tela.blit(fundo_borrado, (0, 0))

        #contadores de colecionaveis (ficam por cima, sem escurecer)
        desenhar_contadores(tela, contadores, icones_contador, fontes["contador"])

        #card grande com o botao de comprar
        if aberta != None:
            carta = cartas[aberta]
            comprada = carta["id"] in skins_compradas
            pode = pode_comprar(carta["custo"], contadores)

            desenhar_popup_skin(tela, area_popup, carta, comprada, pode, fontes, icones_popup)
            desenhar_botao_fechar(tela, botao_fechar, mouse)

            if comprada:
                desenhar_botao_comprar(tela, botao_comprar, mouse, texto_comprada, False)
            else:
                desenhar_botao_comprar(tela, botao_comprar, mouse, texto_comprar, pode)

        pygame.display.update()
        relogio.tick(60)