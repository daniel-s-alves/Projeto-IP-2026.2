import pygame
import functions
from random import choice
from functions import carregar_cabeca, carregar_cadeado, carregar_icone, carregar_fundo
from functions import criar_silhueta
from button import desenhar_botao_seta, criar_botoes_iniciais

#cores que serao utilizadas
branco = (255, 255, 255)
azul_escuro = (18, 35, 91)
vermelho_nome = (200, 30, 30)
cores_jogadores = [(40, 110, 230), (220, 60, 60)] # cor vermelha para o jogador 1 e cor azul pro jogador 2

#IMAGENS
arquivo_fundo = "cenarios/fundo_escolha_personagens.png"
arquivo_cadeado = "icones_telas/cadeado.png"
arquivo_seta_voltar = "voltar.png"
arquivo_seta_avancar = "avancar.png"
arquivo_som_ligado = "audio_ligado.png"
arquivo_som_desligado = "audio_desligado.png"

aumento = 1.12     #efeito de a cabeça crescer quando o mouse passar em cima

#lista personagens
#cada personagem terá um numero no final que diz quantos % aparecera do personagem 
lista_personagens = [
    ("personagem_base_1", False, 0.70),
    ("personagem_base_2", False, 0.63),
    ("personagem_base_3", False, 0.62),
    ("personagem_base_4", False, 0.63),
    ("personagem_base_5", False, 0.63),
    ("bolsonaro", True, 0.74),
    ("claude", True, 0.73),
    ("duque", True, 0.73),
    ("elon_musk", True, 0.76),
    ("jane", True, 0.73),
    ("lalo", True, 0.73),
    ("lula", True, 0.80),
    ("manuel_gomes", True, 0.79),
    ("papai_noel", True, 0.73),
]
nomes_na_tela = {
    "personagem_base_1": "Um cara qualquer 1",
    "personagem_base_2": "Um cara qualquer 2",
    "personagem_base_3": "Um cara qualquer 3",
    "personagem_base_4": "Um cara qualquer 4",
    "personagem_base_5": "Um cara qualquer 5",
    "bolsonaro": "Bolsonaro",
    "claude": "Claude",
    "duque": "Duque",
    "elon_musk": "Elon Musk",
    "jane": "Patrick Jane",
    "lalo": "Lalo",
    "lula": "Lula",
    "manuel_gomes": "Manuel Gomes",
    "papai_noel": "Papai Noel",
}

def sortear_adversario(cartas, nome_jogador):
    #escolhe um personagem desbloqueado e diferente do jogador para ser o NPC
    disponiveis = [carta["nome"] for carta in cartas if not carta["bloqueado"] and carta["nome"] != nome_jogador]
    return choice(disponiveis or [nome_jogador])

def tela_personagem(tela, skins_compradas, modo_1p=False):
    largura = tela.get_width()
    altura = tela.get_height()
    relogio = pygame.time.Clock()

    #fontes
    fonte_titulo = pygame.font.SysFont("arial", 38, bold=True)
    fonte_nome = pygame.font.SysFont("arial", 16, bold=True)
    fonte_jogador = pygame.font.SysFont("arial", 18, bold=True)

    #botoes
    botao_voltar = pygame.Rect(23, 21, 80, 80)
    botao_avancar = pygame.Rect(0, 0, 80, 80)
    botao_avancar.center = (largura // 2, altura - 70)
    botao_jogar, botao_loja, botao_som = criar_botoes_iniciais(largura)

    #IMAGENS:
    fundo = carregar_fundo(arquivo_fundo, largura, altura)
    cadeado = carregar_cadeado(arquivo_cadeado, 50)
    seta_voltar = carregar_icone(arquivo_seta_voltar, 45)
    seta_avancar = carregar_icone(arquivo_seta_avancar, 45)
    icone_som_ligado = carregar_icone(arquivo_som_ligado, 50)
    icone_som_desligado = carregar_icone(arquivo_som_desligado, 50)

    #titulos:
    if modo_1p:
        meta_escolhas = 1   #no modo 1P so o jogador escolhe; o outro e o NPC
        titulos = [
            fonte_titulo.render("ESCOLHA SEU PERSONAGEM", True, azul_escuro),
            fonte_titulo.render("PRONTO PARA JOGAR!", True, azul_escuro),
        ]
    else:
        meta_escolhas = 2
        titulos = [
            fonte_titulo.render("ESCOLHA PERSONAGEM 1", True, azul_escuro),
            fonte_titulo.render("ESCOLHA PERSONAGEM 2", True, azul_escuro),
            fonte_titulo.render("PRONTO PARA JOGAR!", True, azul_escuro),
        ]

    #etiqueta J1 e J2 na escolha de personagens:
    etiquetas = [
        fonte_jogador.render("J1", True, branco),
        fonte_jogador.render("J2", True, branco),
    ]

    # Cria uma "carta" para cada personagem - vai servoir para termos as informações daquela carta
    cartas = []
    for numero in range(len(lista_personagens)):
        nome = lista_personagens[numero][0]
        bloqueado = lista_personagens[numero][1]
        if nome in skins_compradas:     #skin comprada na loja fica desbloqueada
            bloqueado = False
        parte_de_cima = lista_personagens[numero][2]

        # Posição: 7 por linha para ficar centralizado na tela
        coluna = numero % 7
        linha = numero // 7
        x = 127 + 171 * coluna
        y = 282 + 274 * linha

        #imagem da cabeca e o nome - os bloqueados ficam pretos e com o nome cinza
        imagem = carregar_cabeca(nome + ".png", parte_de_cima, 170, 137)
        if bloqueado:
            imagem = criar_silhueta(imagem)
            texto = fonte_nome.render(nomes_na_tela[nome], True, vermelho_nome)
        else:
            texto = fonte_nome.render(nomes_na_tela[nome], True, azul_escuro)

        # Cabeça um pouco maior, usada quando o mouse está em cima
        nova_largura = int(imagem.get_width() * aumento)
        nova_altura = int(imagem.get_height() * aumento)
        imagem_grande = pygame.transform.smoothscale(imagem, (nova_largura, nova_altura))

        # Área onde o mouse pode clicar
        area = pygame.Rect(0, 0, 170, 137)
        area.center = (x, y)

        carta = {
            "nome": nome,
            "bloqueado": bloqueado,
            "imagem": imagem,
            "imagem_grande": imagem_grande,
            "texto": texto,
            "area": area,
        }
        cartas.append(carta)

    escolhidos = []
    while True:     #sempre vai se repetir ate a pessoa sair do jogo
        mouse = pygame.mouse.get_pos()

        # Eventos
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return "sair", None

            if evento.type == pygame.MOUSEBUTTONDOWN:
                if botao_som.collidepoint(evento.pos):
                    functions.alternar_musica()

                elif botao_voltar.collidepoint(evento.pos):
                    # Se já escolheram alguém, desfaz a última escolha
                    if len(escolhidos) == 0:
                        return "voltar", None
                    escolhidos.pop()

                elif len(escolhidos) == meta_escolhas:  #se todos tiverem sido escolhidos
                    if botao_avancar.collidepoint(evento.pos):
                        if modo_1p:
                            return "pronto", (escolhidos[0], sortear_adversario(cartas, escolhidos[0]))
                        return "pronto", (escolhidos[0], escolhidos[1])

                else:   #se ainda nao tiverem os dois sido escolhidos
                    for carta in cartas:
                        if carta["area"].collidepoint(evento.pos) and not carta["bloqueado"]:
                            escolhidos.append(carta["nome"])
                            break

        #fundo e titulo
        tela.blit(fundo, (0, 0))
        titulo = titulos[len(escolhidos)]
        tela.blit(titulo, titulo.get_rect(center=(largura // 2, 45)))

        # Botão de voltar
        desenhar_botao_seta(tela, botao_voltar, mouse, seta_voltar)

        #botao de som: mostra o icone de ligado ou desligado
        if functions.musica_ligada:
            icone_som = icone_som_ligado
        else:
            icone_som = icone_som_desligado

        desenhar_botao_seta(tela, botao_som, mouse, icone_som)

        #personagens:
        for carta in cartas:
            area = carta["area"]
            figura = carta["imagem"]    #usa a cebca maior se o mouse estiver em cima
            if area.collidepoint(mouse) and not carta["bloqueado"] and len(escolhidos) < meta_escolhas:
                figura = carta["imagem_grande"]

            tela.blit(figura, figura.get_rect(center=area.center))

            # Cadeado e nome
            if carta["bloqueado"]:
                tela.blit(cadeado, cadeado.get_rect(center=(area.centerx, area.centery + 5)))
            tela.blit(carta["texto"], carta["texto"].get_rect(center=(area.centerx, area.centery + 103)))

            # Moldura colorida no personagem que cada jogador escolheu
            for jogador in range(len(escolhidos)):
                if escolhidos[jogador] == carta["nome"]:
                    moldura = area.inflate(-10 - 12 * jogador, -12 * jogador)
                    pygame.draw.rect(tela, cores_jogadores[jogador], moldura, 4, border_radius=14)

                    etiqueta = etiquetas[jogador]

                    fundo_etiqueta = etiqueta.get_rect(topleft=(moldura.left + 8 + jogador * 40, moldura.top + 6))
                    pygame.draw.rect(tela, cores_jogadores[jogador], fundo_etiqueta.inflate(10, 4), border_radius=6)
                    tela.blit(etiqueta, fundo_etiqueta)

        #Seta para continuar so aparece depois de escolher todos os personagens
        if len(escolhidos) == meta_escolhas:
            desenhar_botao_seta(tela, botao_avancar, mouse, seta_avancar)

        pygame.display.update()
        relogio.tick(60)