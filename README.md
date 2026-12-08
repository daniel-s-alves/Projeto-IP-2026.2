# ⚽ CInCabeçada! 🥅

## 1.📖 Sinopse:

**Bola rolando no Centro de Informática! CInCabeçada! é um jogo de futebol 2D no estilo "cabeção", em que dois jogadores de cabeça gigante se enfrentam em partidas de 90 segundos. Dá pra jogar contra um amigo no mesmo teclado ou encarar o NPC no modo 1 jogador. Escolha seu personagem, escolha o campo (dos Aflitos ao CIn, passando por uma quadra de rua bem raiz) e use chute, pulo e cabeçada pra balançar a rede. No meio da partida aparecem três colecionáveis bem pernambucanos: uma lata de Pitu que deixa quem pegou "bêbado" e com os controles trocados, um Red Bull que dobra a velocidade e uma luva de boxe que deixa o outro tonto. E o que você junta nas partidas serve pra comprar skins novas na loja. Vai encarar ?**

## 2.🚹 Participantes:
* Guilherme Madruga Batista Nobrega
* Heitor Soares Andrade de Fonseca Ximenes
* Luis Felipe Tavares Lira Costa
* Pedro de Barros Correia Maciel
* Pedro Ohashi Ramos
* Vinicius Daniel Souza Alves

## 3.🧱 Arquitetura do Projeto:

O jogo foi feito em Python com a biblioteca Pygame. A gente decidiu deixar todos os arquivos .py na raiz do projeto, um para cada tela, e separar só os assets em pastas. Assim ficou fácil de importar uma tela dentro da outra e cada um conseguia mexer no seu arquivo sem atrapalhar o resto. A estrutura ficou assim:

```text
Projeto-IP-2026.2
├── cenarios
│   ├── fundo_escolha_personagens.png   # Fundo da tela de seleção de personagens
│   ├── imagem_fundo_tela_inicial.png   # Fundo da tela inicial, dos mapas e da loja
│   ├── imagem_resultado.png            # Fundo da tela de vitória/empate
│   ├── mapa_cin.png                    # Imagem de fundo do mapa Centro de Informática
│   ├── mapa_nautico.png                # Imagem de fundo do mapa Estádio dos Aflitos
│   └── mapa_rua.png                    # Imagem de fundo do mapa Futebol Raiz
├── colecionaveis
│   └── imagens
│       ├── lata_de_pitu.png            # Imagem do colecionável que inverte os controles
│       ├── luva_de_boxe.png            # Imagem do colecionável que deixa o adversário tonto
│       └── redbull.png                 # Imagem do colecionável que dá turbo
├── icones_telas                        # Ícones dos botões (áudio, voltar, avançar, loja, cadeado, WASD, setas, chute...)
│   ├── audio_desligado.png
│   ├── audio_ligado.png
│   ├── avancar.png
│   ├── cadeado.png
│   ├── chute.png
│   ├── fundo_personagem.png
│   ├── jogar.png
│   ├── loja.png
│   ├── setas_jogo.png
│   ├── voltar.png
│   └── wasd.png
├── music
│   ├── apito_bola.mp3                  # Apito de início, gol e fim de partida
│   ├── coletar_colecionavel.mp3        # Som ao pegar um colecionável
│   ├── musica_menu.mp3                 # M;usica principal que estará sempre tocando
│   └── musica_resultado.mp3            # Musiquinha na tela final de comemoração
├── objetos_partida
│   ├── barra_jogo.png                  # Imagem do gol
│   ├── bola_jogo.png                   # Bola
│   ├── mapa_cin_jogo.png               # Cenário do CIn usado na partida
│   ├── mapa_nautico_jogo.png           # Cenário dos Aflitos usado na partida
│   └── mapa_rua_jogo.png               # Cenário da quadra de rua usado na partida
├── personagens                         # 5 personagens base + 9 skins compráveis
│   ├── bolsonaro.png
│   ├── claude.png
│   ├── duque.png
│   ├── elon_musk.png
│   ├── jane.png
│   ├── lalo.png
│   ├── lula.png
│   ├── manuel_gomes.png
│   ├── papai_noel.png
│   ├── personagem_base_1.png
│   ├── personagem_base_2.png
│   ├── personagem_base_3.png
│   ├── personagem_base_4.png
│   └── personagem_base_5.png
├── main.py
├── tela_inicial.py
├── tela_escolha_personagens.py
├── tela_escolha_mapas.py
├── tela_partida.py
├── tela_loja.py
├── tela_resultado.py
├── aplicar_efeitos_colecionaveis.py
├── npc.py
├── counters.py
├── button.py
└── functions.py
```

* **main.py:** Abre a janela de 1280x800 e controla qual tela está aparecendo. Ele guarda os personagens e o mapa escolhidos, o modo de jogo (1 ou 2 jogadores), o placar da última partida e as skins que já foram compradas.
* **tela_inicial.py:** Tela de abertura com o título, os botões 1 JOGADOR, 2 JOGADORES e LOJA e o botão de ligar/desligar o som.
* **tela_escolha_personagens.py:** Mostra os 14 personagens. Os que ainda não foram comprados aparecem como silhueta preta com cadeado. No modo 1 jogador, o personagem do NPC é sorteado entre os desbloqueados.
* **tela_escolha_mapas.py:** Escolha entre Estádio dos Aflitos, Centro de Informática e Futebol Raiz, ou um mapa aleatório.
* **tela_partida.py:** O principal do jogo. Tem as classes `Jogador`, `Bola` e `Colecionaveis`, toda a física (gravidade, pulo, quique, chute, cabeçada), as colisões, a detecção de gol, o placar, o cronômetro e o menu de pausa.
* **aplicar_efeitos_colecionaveis.py:** Define o efeito de cada colecionável, quanto tempo ele dura e desenha os avisos (TONTO, BEBADO, TURBO) em cima da cabeça do personagem.
* **npc.py:** A "inteligência" do adversário no modo 1 jogador, que decide a cada frame se anda, pula ou chuta.
* **tela_loja.py:** Loja de skins, com o preço de cada uma em colecionáveis e o pop-up de compra.
* **tela_resultado.py:** Tela final que mostra quem ganhou (ou os dois lado a lado, se der empate), com os botões JOGAR NOVAMENTE e TELA INICIAL.
* **counters.py:** Guarda a duração da partida (90 s) e cria os contadores de colecionáveis e o placar.
* **button.py:** Cria e desenha os botões de todas as telas, com o efeito de escurecer quando o mouse passa em cima.
* **functions.py:** Funções reaproveitadas em várias telas, como carregar imagens, criar textos com contorno, tocar música, montar as cartas da loja e descobrir o vencedor.

## 4.📸 Capturas de Tela:
**Tela Inicial:**

<img width="1390" height="868" alt="image" src="https://github.com/user-attachments/assets/7e7e726c-aa4f-4ed4-a313-9b15f9ebf1db" />

**Escolha de Personagens (1 jogador):**

<img width="1390" height="868" alt="image" src="https://github.com/user-attachments/assets/d9cfeaa6-b324-4399-9394-a1db45779661" />

**Escolha de Personagens (2 jogadores):**

<img width="1388" height="868" alt="image" src="https://github.com/user-attachments/assets/4632eb0e-9df8-4ad7-9792-89007cba99cb" />

**Escolha de Mapa:**

<img width="1390" height="868" alt="image" src="https://github.com/user-attachments/assets/4aeb9e1b-fd0a-4bc6-a38c-d703315ec1f6" />

**Gameplay:**

<img width="1391" height="868" alt="image" src="https://github.com/user-attachments/assets/f63dfec9-3622-4872-8566-c0bb19759ef2" />

**Menu de Pausa:**

<img width="1389" height="868" alt="image" src="https://github.com/user-attachments/assets/000daa96-4b3d-4956-a62d-831411fd8dc3" />

**Loja de Skins:**

<img width="1389" height="868" alt="image" src="https://github.com/user-attachments/assets/7837637e-65ab-4772-a891-43d0a09ea505" />

<img width="1387" height="868" alt="image" src="https://github.com/user-attachments/assets/582e4a92-f28f-4ef0-82d1-628872768dab" />

**Tela de Vitória:**

<img width="1390" height="868" alt="image" src="https://github.com/user-attachments/assets/5362881e-91ea-467f-9c89-7d3a5b253407" />

**Tela de Empate:**

<img width="1393" height="868" alt="image" src="https://github.com/user-attachments/assets/81558feb-3288-4c14-a5ca-53662b5a8ff3" />

## 5.🛠 Ferramentas, bibliotecas e frameworks utilizados:
* **Python 3.**
* **Pygame:** A biblioteca principal do jogo. Usamos pra criar a janela e o loop principal, ler teclado e mouse, desenhar as imagens e formas na tela, tocar as músicas e os efeitos sonoros e fazer as colisões com `pygame.Rect` e `pygame.Vector2`.
* **Math:** Usamos `sqrt` pra calcular a velocidade do pulo a partir da altura máxima, e `cos` e `sin` para as etrelas que rodam na cabeça do adversário quando ele esta nocauteado. Basicamente é através da biblioteca math que conseguimos montar a física do jogo, e como funciona os chutes e a trajetoria da bola
* **Random:** Sorteia em que momento e em que lugar os colecionáveis aparecem, o mapa aleatório e o personagem do NPC.
* **Time:** Usado no `counters.py` na primeira versão do cronômetro da partida.
* **VS Code:** Editor que a equipe toda usou. A integração com o Git dentro dele ajudou muito a fazer commit e resolver conflito sem sair do editor.
* **Git e GitHub:** Versionamento do código, com branches e Pull Requests pra juntar o trabalho de todo mundo.
* **Discord:** Onde a gente fazia as ligações durante a semana pra alinhar o que cada um ia fazer e programar junto quando alguém travava.
* **WhatsApp:** Usado pra organizar o dia a dia do trabalho, marcar as calls e avisar quando subia alguma coisa no repositório.
* **Google Imagens + ChatGPT:** As imagens dos personagens e dos colecionáveis partiram de fotos que achamos no Google, e depois usamos o ChatGPT pra transformar elas no estilo pixel art do jogo, no formato que a gente queria.

## 6.📝 Divisão de trabalho:
* **Guilherme Madruga Batista Nobrega:** Tela inicial, tela de vitória/empate e mecânicas de som.
* **Heitor Soares Andrade de Fonseca Ximenes:** Tela de escolha de personagens, tela de compra de skins e slides da apresentação.
* **Luis Felipe Tavares Lira Costa:** Tela inicial, tela de vitória/empate e mecânica de som.
* **Pedro de Barros Correia Maciel:** Tela inicial, tela de escolha de mapas e slides da apresentação.
* **Pedro Ohashi Ramos:** Tela inicial, tela de escolha de personagens, mecânica dos colecionáveis e tela de compra de skins.
* **Vinicius Daniel Souza Alves:** Tela inicial, mecânica de 1 jogador (NPC) e mecânica de pausa.

## 7.📚 Conceitos de Programação utilizados:
Boa parte do que vimos na cadeira apareceu no projeto, e algumas coisas a gente teve que aprender no caminho pra conseguir fazer o jogo funcionar:
* **Comandos Condicionais:** `if/elif/else` está em todo canto. O exemplo mais claro é o `main.py`, que decide qual tela abrir de acordo com o valor de `tela_atual`. Também aparece em `aplicar_efeito()`, que trata cada colecionável de um jeito, e em `descobrir_vencedor()`, que devolve 1, 2 ou 0 (empate).
* **Laços de repetição:** Cada tela roda dentro de um `while True` que só termina quando o jogador clica em algum botão, e o próprio `main.py` roda num `while tela_atual != "sair"`. Os `for` percorrem os eventos do Pygame, os jogadores, os obstáculos e as cartas da loja.
* **Funções:** Separamos tudo que se repetia em funções no `functions.py` e no `button.py`, como `carregar_personagem()`, `criar_texto_contorno()` e `desenhar_botao_resultado()`. Cada tela também é uma função (`tela_inicial()`, `tela_loja()`...) que devolve uma string dizendo pra onde o jogo deve ir.
* **Listas:** Guardam as skins compradas (`skins_compradas`), os personagens da tela de seleção, os colecionáveis ativos e os que ainda vão aparecer na partida.
* **Tuplas:** Usadas pras cores em RGB, pros mapas (`(id, nome, arquivo)`) e pros preços das skins, que são listas de tuplas `(colecionável, quantidade)`.
* **Dicionários:** Os controles de cada jogador (`CONTROLES_JOGADOR_1`), o placar, os contadores de colecionáveis e os efeitos ativos em cada jogador são todos dicionários.
* **Programação Orientada a Objetos (POO):** Criamos as classes `Jogador`, `Bola`, `Colecionaveis`, `NPC` e `TeclasVirtuais`, cada uma com seus atributos e métodos (por exemplo, `Bola.chutar()`, `Bola.colidir_cabeca()` e `Jogador.pular()`).
* **Física e vetores:** Usamos `pygame.Vector2` pra posição e velocidade da bola e equações de movimento com gravidade, atrito no chão e velocidade máxima.
* **Colisões:** A cabeça do personagem é tratada como uma elipse, o corpo como um retângulo e a bola como um círculo. A função `sair_do_retangulo()` calcula pra onde empurrar um objeto pra ele não ficar dentro do outro.
* **Tempo e delta time:** O movimento é multiplicado pelo `dt` (tempo entre um frame e outro), pra o jogo andar na mesma velocidade em qualquer computador. Os efeitos dos colecionáveis guardam até que milissegundo valem, e a pausa empurra esses tempos pra frente pra nada acabar enquanto o jogo está parado.
* **Algoritmo de decisão (NPC):** O NPC olha onde a bola está e pra onde ela vai, e escolhe entre defender, ir pra trás da bola, pegar um colecionável, pular pra cabecear ou chutar.

## 8.📈 Aprendizados e Desafios:
* **Qual foi o maior erro cometido durante o projeto? Como vocês lidaram com ele?**
   * O maior erro cometido ao longo do projeto, foi que inicialmente nós tinhamos pensado em rimeiro realizar todo o design, e depois disso realizar todo o código do jogo, mas o professor nos aconselhou a mudarmos isso, a fazermos concomitantemente o design e o código para depois não termos coisas atravessando umas as outras, e se nós não tivesseos tido esse conselho, teriamos tido vários outros problemas em relação ao projeto, depois desse conselho nós focamos em dividir bem as etapas e cada um desenvolver o design e o código da sua parte responsável sempre pedindo ajuda caso necessário.

* **Qual foi o maior desafio enfrentado durante o projeto? Como vocês lidaram com ele?**
   * As telas de menu fluíram bem. Nelas o trabalho era mais desenhar os botões, posicionar as imagens e fazer umas animações, como a cabeça do personagem crescendo quando o mouse passa em cima. O desafio de verdade foi a tela da partida e, principalmente, a física da bola. Fazer a bola quicar de um jeito que parecesse natural, rebater certo na cabeça e no corpo do personagem, não atravessar ninguém e não ficar presa embaixo do pé de quem pula em cima dela deu muito trabalho e muito teste. Outro ponto difícil foi o modo 1 jogador. Pra ele funcionar a gente precisou pensar num algoritmo pro NPC jogar sozinho contra o usuário: ele tenta prever pra onde a bola vai, decide se defende ou ataca, se posiciona atrás da bola pra chutar pro gol certo e pula quando a bola vem alta. Teve muita versão em que o NPC ficava tremendo parado ou empurrava a bola pro próprio gol até ficar jogável. Pra dar conta disso, fizemos várias ligações no Discord durante as semanas pra alinhar os pontos e programar junto, porém no fim conseguimos fazer dar certo, ainda não ficou perfeito, mas já está de um jeito jogável, outra parte que tivemos dificuldade foi em relação a bola as vezes ficar presa atrás do gol e para resolvermos isso tivemos que utilizar de paredes invisíveis a cima do gol.

* **Quais as lições aprendidas durante o projeto?**
   * A maior lição foi que planejar e conversar antes de sair programando economiza muito tempo. Quando cada tela devolvia uma string combinada pro `main.py`, juntar o trabalho de todo mundo ficou bem mais simples. Também aprendemos a usar Git e GitHub de verdade em equipe, com branches e Pull Requests, e tivemos nosso primeiro contato mais sério com o Pygame. E percebemos que o acompanhamento do professor e dos monitores foi de extrema importância, já que sem isso muitos momentos teriamos ficado sem saber o que fazer e como prosseguir, os monitores ajudaram bastante dando dicas e recomendando lugares para pesquisar e estudar sobre o jogo, a maior lição que fica desse projeto é definitivamente o aprendizado, podemos aprender muito com todo o projeto.

## 9.🎮 Como jogar:
* **Requisitos:**
    * Python 3.x instalado.
    * Pygame instalado (rode `pip install pygame` no terminal).

* **Instruções:**

    **Instalação:**
    ```bash
    # Clone o repositório
    git clone https://github.com/daniel-s-alves/Projeto-IP-2026.2.git

    # Acesse a pasta do projeto
    cd Projeto-IP-2026.2

    # Instale o Pygame
    pip install pygame

    # Inicie o jogo
    python main.py
    ```

* **Mecânicas do jogo**

  * Na tela inicial você escolhe entre 1 JOGADOR (contra o NPC) e 2 JOGADORES (os dois no mesmo teclado). Depois escolhe o personagem, o mapa, e a partida começa com o apito. Cada partida dura 90 segundos e ganha quem fizer mais gols; se der igual, é empate. O botão de pausa (ou a tecla ESC) congela a partida e abre as opções CONTINUAR e SAIR.

    | Ação | Jogador 1 | Jogador 2 |
    | :---: | :---: | :---: |
    | Andar | A / D | ← / → |
    | Pular | W | ↑ |
    | Agachar | S | ↓ |
    | Chutar | E | M |

  ### 🕹️ Elementos do Jogo

    #### 🟩 Colecionáveis

    Durante a partida aparecem colecionáveis em pontos e momentos aleatórios do campo. Quem encostar primeiro pega o item, ganha o efeito e ainda soma 1 no contador daquele colecionável, que depois vira moeda na loja.

    | Item | Nome | Efeito / Descrição |
    | :---: | :--- | :--- |
    | <img src="colecionaveis/imagens/lata_de_pitu.png" width="40" alt="Lata de Pitu"> | **Lata de Pitu** | Quem pega fica "BEBADO" por 8 segundos: inverte os botões. |
    | <img src="colecionaveis/imagens/redbull.png" width="40" alt="Red Bull"> | **Red Bull** | Quem pega ganha TURBO e anda com o dobro da velocidade por 10 segundos. |
    | <img src="colecionaveis/imagens/luva_de_boxe.png" width="40" alt="Luva de Boxe"> | **Luva de Boxe** | A luva fica na mão de quem pegou. Ao encostar no adversário, ele fica TONTO por 5 segundos e não consegue andar, pular nem chutar. |

    #### 🛒 Loja de Skins

    O jogo começa com 5 personagens liberados. Os outros 9 ficam bloqueados e podem ser comprados na loja com os colecionáveis juntados nas partidas:

    | Skin | Preço |
    | :--- | :--- |
    | <img src="personagens/manuel_gomes.png" width="40"> **Manoel Gomes** | 1 Pitu |
    | <img src="personagens/lula.png" width="40"> **Lula** | 13 Pitus |
    | <img src="personagens/claude.png" width="40"> **Claude** | 10 Red Bulls, 3 Pitus e 3 luvas |
    | <img src="personagens/papai_noel.png" width="40"> **Papai Noel** | 12 Red Bulls e 12 luvas |
    | <img src="personagens/lalo.png" width="40"> **Lalo** | 15 luvas e 5 Red Bulls |
    | <img src="personagens/bolsonaro.png" width="40"> **Bolsonaro** | 22 Pitus |
    | <img src="personagens/jane.png" width="40"> **Patrick Jane** | 20 Pitus e 12 Red Bulls |
    | <img src="personagens/duque.png" width="40"> **Duque** | 20 Pitus, 20 Red Bulls e 20 luvas |
    | <img src="personagens/elon_musk.png" width="40"> **Elon Musk** | 50 Pitus, 50 Red Bulls e 50 luvas |

   * Aproveite os colecionáveis com estratégia, junte o máximo que conseguir e libere todas as skins!

# BOM JOGO E BOAS CABEÇADAS! 🏆
