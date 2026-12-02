import pygame
import random
import os

pygame.init()

# ENTREGA 1: tela
# tela
LARGURA = 1920
ALTURA = 1080
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Samurai Destiny")
relogio = pygame.time.Clock()

# ENTREGA 2: fundos e troca gradiente (dia, por do sol, noite)
#fundos (dia, por do sol e noite)
fundo_dia = pygame.image.load("Samurai Destiny/Fundo/fundo_dia.png").convert()
fundo_tarde = pygame.image.load("Samurai Destiny/Fundo/fundo_tarde.png").convert()
fundo_noite = pygame.image.load("Samurai Destiny/Fundo/fundo_noite.png").convert()
fundos = [fundo_dia, fundo_tarde, fundo_noite]

fundo_atual = 0               # posicao na lista: 0 = dia, 1 = tarde, 2 = noite
tempo_fundo = 0               # conta as voltas do loop desde o ultimo fundo
DURACAO_FUNDO = 60 * 30       # cada fundo fica 30 segundos (60 voltas = 1 segundo)
DURACAO_TROCA = 60 * 3        # a troca gradiente demora 3 segundos


# ENTREGA 2: cenario animado (nuvens, arvores, lanternas, petalas)
# Recorta uma sprite sheet com quadros lado a lado (sem aumentar o tamanho)
def cortar_sprite(caminho, largura, altura):
    imagem = pygame.image.load(caminho).convert_alpha()
    quantidade = imagem.get_width() // largura
    quadros = []
    for i in range(quantidade):
        quadro = imagem.subsurface((i * largura, 0, largura, altura)).copy()
        quadros.append(quadro)
    return quadros


# NUVENS: uma faixa para cada horario (1920x240), vai deslizar pelo ceu
nuvens = [pygame.image.load("Samurai Destiny/Fundo/nuvens_dia.png").convert_alpha(),
          pygame.image.load("Samurai Destiny/Fundo/nuvens_tarde.png").convert_alpha(),
          pygame.image.load("Samurai Destiny/Fundo/nuvens_noite.png").convert_alpha()]

# ARVORES balancando (4 quadros de 1920x600), desenhadas a partir do y = 480
arvores = [cortar_sprite("Samurai Destiny/Fundo/arvores_dia.png", 1920, 600),
           cortar_sprite("Samurai Destiny/Fundo/arvores_tarde.png", 1920, 600),
           cortar_sprite("Samurai Destiny/Fundo/arvores_noite.png", 1920, 600)]

# LANTERNAS balancando (6 quadros de 1920x384)
lanternas = [cortar_sprite("Samurai Destiny/Fundo/lanternas_dia.png", 1920, 384),
             cortar_sprite("Samurai Destiny/Fundo/lanternas_tarde.png", 1920, 384),
             cortar_sprite("Samurai Destiny/Fundo/lanternas_noite.png", 1920, 384)]

# PETALA girando (6 quadros de 24x24), uma cor para cada horario
petala_cores = [cortar_sprite("Samurai Destiny/Fundo/petala_dia.png", 24, 24),
                cortar_sprite("Samurai Destiny/Fundo/petala_tarde.png", 24, 24),
                cortar_sprite("Samurai Destiny/Fundo/petala_noite.png", 24, 24)]

# Controle das animacoes do cenario
nuvem_x = 0          # posicao das nuvens (vai diminuindo: andam para a esquerda)
quadro_arvore = 0
contador_arvore = 0
quadro_lanterna = 0
contador_lanterna = 0

# cada petala e uma lista: [x, y, velocidade, quadro]
petalas = []
for i in range(70):
    x = random.randint(0, LARGURA)
    y = random.randint(0, ALTURA)
    velocidade_petala = random.randint(3, 6)
    quadro_petala = random.randint(0, 5)
    petalas.append([x, y, velocidade_petala, quadro_petala])
contador_petala = 0

# ENTREGA 2: mapa em matriz (mapa.txt)
TAMANHO_TILE = 96   # cada bloco do mapa tem 96x96 pixels (20 colunas x 12 linhas)

# um tileset para cada horario, para o chao mudar de cor junto com o cenario
tilesets = [pygame.image.load("Samurai Destiny/Mapa/tileset_dia.png").convert_alpha(),
            pygame.image.load("Samurai Destiny/Mapa/tileset_tarde.png").convert_alpha(),
            pygame.image.load("Samurai Destiny/Mapa/tileset_noite.png").convert_alpha()]

# onde cada letra fica dentro do tileset (x, y, largura, altura)
cortes = {
    "G": (0, 0, 96, 96),     # grama com caminho de pedra
    "T": (96, 0, 96, 96),    # terra
    "F": (192, 0, 96, 96),   # flores (enfeite)
    "L": (288, 0, 96, 96),   # lanterna de pedra (enfeite)
}
solidos = ["G", "T"]   # letras que o samurai nao atravessa

# recorto as imagens de cada letra, para cada horario
imagens_tiles = []
for tileset in tilesets:
    pedacos = {}
    for letra in cortes:
        pedacos[letra] = tileset.subsurface(cortes[letra])
    imagens_tiles.append(pedacos)

# leio o mapa do arquivo txt
arquivo = open("Samurai Destiny/Mapa/mapa.txt", "r")
linhas = arquivo.readlines()
arquivo.close()

tiles = []     # cada tile e uma lista: [letra, x, y]
paredes = []   # retangulos dos blocos solidos (para a colisao)
for linha in range(len(linhas)):
    texto_linha = linhas[linha].strip()
    for coluna in range(len(texto_linha)):
        letra = texto_linha[coluna]
        if letra in cortes:
            x = coluna * TAMANHO_TILE
            y = linha * TAMANHO_TILE
            tiles.append([letra, x, y])
            if letra in solidos:
                paredes.append(pygame.Rect(x, y, TAMANHO_TILE, TAMANHO_TILE))

# ENTREGA 2: desenho do cenario e camada da troca
# Superficie extra onde desenho o cenario do proximo horario durante a troca
camada_troca = pygame.Surface((LARGURA, ALTURA))


# Desenha o cenario inteiro de um horario (0 = dia, 1 = tarde, 2 = noite) no "destino"
def desenhar_cenario(destino, horario):
    destino.blit(fundos[horario], (0, 0))
    # as nuvens sao desenhadas 2 vezes, uma do lado da outra, para nunca acabar
    destino.blit(nuvens[horario], (int(nuvem_x), 0))
    destino.blit(nuvens[horario], (int(nuvem_x) + LARGURA, 0))
    destino.blit(arvores[horario][quadro_arvore], (0, 480))
    # blocos do mapa
    for tile in tiles:
        destino.blit(imagens_tiles[horario][tile[0]], (tile[1], tile[2]))
    destino.blit(lanternas[horario][quadro_lanterna], (0, 0))

# ENTREGA 1: sprites e animacoes do samurai
# sprite samurai cada quadro
TAMANHO_QUADRO = 96
# aumentei o samurai em 3 vzs
ESCALA = 3


# lista de recorte com os sprites e sheets ( 10 cortes , 960/96 = 10)
def cortar_quadros(caminho):
    imagem = pygame.image.load(caminho).convert_alpha()
    # descubro quantos quadros tem dividindo a largura da imagem por 96
    quantidade = imagem.get_width() // TAMANHO_QUADRO
    quadros = []
    for i in range(quantidade):
        x = i * TAMANHO_QUADRO
        #reCORTO CADA UM QUADRO E GUARDO NUMA LISTA (subsurface)
        quadro = imagem.subsurface((x, 0, TAMANHO_QUADRO, TAMANHO_QUADRO))
        # reajuste do quadro para o tamanho da tela 
        quadro = pygame.transform.scale(quadro, (TAMANHO_QUADRO * ESCALA, TAMANHO_QUADRO * ESCALA))
        quadros.append(quadro)
    return quadros


#animacoes 
parado = cortar_quadros("Samurai Destiny/Samurai/IDLE.png")
correndo = cortar_quadros("Samurai Destiny/Samurai/RUN.png")
# ENTREGA 2: animacoes de ataque
ataque = cortar_quadros("Samurai Destiny/Samurai/ATTACK 1.png")
ataque_cima = cortar_quadros("Samurai Destiny/Samurai/ATTACK UP.png")


# ENTREGA 2: corpo do samurai (retangulo para colisao com o mapa)
# Retangulo do corpo do samurai (usado na colisao com o mapa)
# o desenho tem 288x288, mas o corpo dele ocupa so 60x87 no meio da imagem
samurai = pygame.Rect(800, 873, 60, 87)   # 873 = chao (960) - altura do corpo (87)
samurai_vel_y = 0        # velocidade de queda (gravidade)
# ENTREGA 1: movimento
velocidade = 8           # quantos pixels ele anda a cada volta do loop
olhando_direita = True   # para saber se preciso espelhar a imagem
# ENTREGA 2: ataque
atacando = False   # True enquanto o samurai esta no meio do ataque
ataque_para_cima = False   # True se o ataque atual for para cima (para acertar o Tengu)

# ENTREGA 1: controle da animacao
# Controle da animacao
animacao = parado        # qual lista de quadros esta sendo mostrada
quadro_atual = 0         # qual quadro da lista aparece agora
contador = 0             # conta as voltas do loop para trocar de quadro

# ENTREGA 3: sprites dos inimigos
# Recorta a sprite sheet de um inimigo e aumenta cada quadro "escala" vezes
def cortar_inimigo(caminho, largura, altura, escala):
    imagem = pygame.image.load(caminho).convert_alpha()
    quantidade = imagem.get_width() // largura
    quadros = []
    for i in range(quantidade):
        quadro = imagem.subsurface((i * largura, 0, largura, altura))
        quadro = pygame.transform.scale(quadro, (largura * escala, altura * escala))
        quadros.append(quadro)
    return quadros


kitsune_andar = cortar_inimigo("Samurai Destiny/Mobs/Kitsune/kitsune walk with outline.png", 48, 32, 4)
kitsune_ataque = cortar_inimigo("Samurai Destiny/Mobs/Kitsune/kitsune attack with outline.png", 48, 32, 4)
kitsune_morte = cortar_inimigo("Samurai Destiny/Mobs/Kitsune/kitsune death with outline.png", 48, 32, 4)

oni_parado = cortar_inimigo("Samurai Destiny/Mobs/Oni/Sprites/with_outline/oni_idle.png", 96, 88, 3)
oni_andar = cortar_inimigo("Samurai Destiny/Mobs/Oni/Sprites/with_outline/oni_walk.png", 96, 88, 3)
oni_ataque = cortar_inimigo("Samurai Destiny/Mobs/Oni/Sprites/with_outline/oni_attack.png", 96, 88, 3)
oni_dano = cortar_inimigo("Samurai Destiny/Mobs/Oni/Sprites/with_outline/oni_hurt.png", 96, 88, 3)
oni_morte = cortar_inimigo("Samurai Destiny/Mobs/Oni/Sprites/with_outline/oni_death.png", 96, 88, 3)

tengu_voar = cortar_inimigo("Samurai Destiny/Mobs/Tengu/FLYING.png", 81, 71, 3)
tengu_ataque = cortar_inimigo("Samurai Destiny/Mobs/Tengu/ATTACK.png", 81, 71, 3)
tengu_morte = cortar_inimigo("Samurai Destiny/Mobs/Tengu/DEATH.png", 81, 71, 3)

# ENTREGA 3: informacoes de cada tipo de inimigo
# - parado, andar, ataque, dano, morte: listas de quadros (None = nao tem essa animacao)
# - vida: quantos golpes precisa para morrer
# - largura, altura: tamanho do corpo (retangulo da colisao)
# - ajuste_x, ajuste_y: onde o corpo fica dentro da imagem (a imagem e maior que o corpo)
# - largura_imagem: largura do quadro ja aumentado
# - olha_direita: para qual lado o desenho original olha
# - alcance: distancia do samurai em que ele comeca a atacar
# - quadro_golpe: quadro do ataque em que o golpe acerta o samurai
# - pontos: quantos pontos o jogador ganha ao matar (G3)
TIPOS = {
    "kitsune": {"parado": None, "andar": kitsune_andar, "ataque": kitsune_ataque, "dano": None, "morte": kitsune_morte,
                "vida": 1, "velocidade": 4, "largura": 76, "altura": 72,
                "ajuste_x": 64, "ajuste_y": 28, "largura_imagem": 192, "olha_direita": True,
                "alcance": 100, "quadro_golpe": 3, "pontos": 10},
    "oni": {"parado": oni_parado, "andar": oni_andar, "ataque": oni_ataque, "dano": oni_dano, "morte": oni_morte,
            "vida": 2, "velocidade": 2, "largura": 84, "altura": 135,
            "ajuste_x": 66, "ajuste_y": 126, "largura_imagem": 288, "olha_direita": True,
            "alcance": 150, "quadro_golpe": 5, "pontos": 20},
    "tengu": {"parado": None, "andar": tengu_voar, "ataque": tengu_ataque, "dano": None, "morte": tengu_morte,
              "vida": 1, "velocidade": 3, "largura": 90, "altura": 135,
              "ajuste_x": 75, "ajuste_y": 45, "largura_imagem": 243, "olha_direita": False,
              "alcance": 60, "quadro_golpe": 5, "pontos": 15},
}

CHAO_Y = 10 * TAMANHO_TILE   # o chao do mapa comeca na linha 10 (y = 960)


# ENTREGA 3: cria um inimigo novo (fora da tela) e devolve um dicionario com os dados dele
def criar_inimigo(tipo):
    dados = TIPOS[tipo]
    corpo = pygame.Rect(0, 0, dados["largura"], dados["altura"])
    if tipo == "tengu":
        # o tengu aparece em cima, numa posicao aleatoria
        corpo.centerx = random.randint(200, LARGURA - 200)
        corpo.bottom = 0
    else:
        # kitsune e oni aparecem no chao, pela esquerda ou pela direita
        corpo.bottom = CHAO_Y
        if random.randint(0, 1) == 0:
            corpo.right = 0
        else:
            corpo.left = LARGURA
    inimigo = {"tipo": tipo, "corpo": corpo, "estado": "andando", "vida": dados["vida"],
               "quadro": 0, "contador": 0, "olhando_direita": True, "remover": False}
    return inimigo


# ENTREGA 3: lista de inimigos e sistema de ondas
inimigos = []              # inimigos que estao na tela
onda = 1                   # onda atual (o jogo tem 5 ondas)
inimigos_para_criar = 4    # quantos inimigos ainda vao aparecer nesta onda
tempo_criar = 0            # conta as voltas do loop para criar o proximo inimigo

# ENTREGA 3: perdeu o jogo (vira True quando um inimigo acerta o samurai)
game_over = False

# G3: telas do jogo
# "titulo" = tela inicial, "jogando" = partida, "nome" = digitar o nome no fim, "ranking" = mostra o ranking
estado_jogo = "titulo"
vitoria = False          # True se sobreviveu as 5 ondas
tela_final = None        # copia da tela no momento em que o jogo acabou (fica no fundo da tela de fim)

# G3: pontuacao
pontos = 0

# G3: fontes (Yuji Syuku)
CAMINHO_FONTE = "Samurai Destiny/Fonte/Yuji_Syuku/YujiSyuku-Regular.ttf"
fonte_titulo = pygame.font.Font(CAMINHO_FONTE, 170)
fonte_media = pygame.font.Font(CAMINHO_FONTE, 70)
fonte_pequena = pygame.font.Font(CAMINHO_FONTE, 48)
fonte_credito = pygame.font.Font(CAMINHO_FONTE, 30)

VERMELHO = (200, 16, 46)
BRANCO = (255, 255, 255)
DOURADO = (255, 214, 120)
PRETO = (0, 0, 0)


# G3: escreve um texto com sombra preta atras (para aparecer em cima de qualquer fundo)
# se x for None, o texto fica centralizado
def escrever(texto, fonte, cor, x, y):
    imagem = fonte.render(texto, True, cor)
    sombra = fonte.render(texto, True, PRETO)
    if x == None:
        x = LARGURA // 2 - imagem.get_width() // 2
    tela.blit(sombra, (x + 4, y + 4))
    tela.blit(imagem, (x, y))


# G3: ranking salvo no ranking.txt (cada linha: nome;pontos)
ARQUIVO_RANKING = "Samurai Destiny/ranking.txt"
LETRAS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 "   # letras que pode digitar no nome
nome_jogador = ""


def ler_ranking():
    ranking = []
    if os.path.exists(ARQUIVO_RANKING):
        arquivo = open(ARQUIVO_RANKING, "r")
        for linha in arquivo.readlines():
            partes = linha.strip().split(";")
            if len(partes) == 2:
                ranking.append([int(partes[1]), partes[0]])   # [pontos, nome]
        arquivo.close()
    ranking.sort(reverse=True)    # maior pontuacao primeiro
    return ranking


def salvar_no_ranking(nome, pontos_jogador):
    arquivo = open(ARQUIVO_RANKING, "a")    # "a" = acrescenta no fim do arquivo
    arquivo.write(nome + ";" + str(pontos_jogador) + "\n")
    arquivo.close()

#Jogo em si 
rodando = True
while rodando:

    # ENTREGA 1: fechar o jogo
    # Esq = fechar janela
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                rodando = False

            # G3: na tela de titulo, ENTER comeca o jogo
            if estado_jogo == "titulo" and evento.key == pygame.K_RETURN:
                estado_jogo = "jogando"

            # G3: no fim do jogo, digito o nome (ENTER salva no ranking)
            elif estado_jogo == "nome":
                if evento.key == pygame.K_RETURN and nome_jogador != "":
                    salvar_no_ranking(nome_jogador, pontos)
                    estado_jogo = "ranking"
                elif evento.key == pygame.K_BACKSPACE:
                    nome_jogador = nome_jogador[:-1]      # apaga a ultima letra
                elif evento.unicode in LETRAS and evento.unicode != "" and len(nome_jogador) < 12:
                    nome_jogador = nome_jogador + evento.unicode

            # G3: na tela do ranking, R reinicia o jogo (volta tudo para o comeco)
            elif estado_jogo == "ranking" and evento.key == pygame.K_r:
                samurai.x = 800
                samurai.y = 873
                samurai_vel_y = 0
                olhando_direita = True
                atacando = False
                animacao = parado
                quadro_atual = 0
                contador = 0
                inimigos = []
                onda = 1
                inimigos_para_criar = 4
                tempo_criar = 0
                pontos = 0
                game_over = False
                vitoria = False
                nome_jogador = ""
                fundo_atual = 0
                tempo_fundo = 0
                estado_jogo = "jogando"
            # ENTREGA 2: ataques (espaco, clique, seta para cima ou W)
 #Espaco: comeca o ataque (se ja nao estiver atacando)
            if evento.key == pygame.K_SPACE and not atacando and estado_jogo == "jogando":
                atacando = True
                ataque_para_cima = False
            # Seta para cima ou W: ataque para cima
            if (evento.key == pygame.K_UP or evento.key == pygame.K_w) and not atacando and estado_jogo == "jogando":
                atacando = True
                ataque_para_cima = True
        # Clique com o botao esquerdo do mouse tambem ataca
        if evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1 and not atacando and estado_jogo == "jogando":
                atacando = True
                ataque_para_cima = False

    # G3: tela de titulo (o cenario continua animado no fundo)
    if estado_jogo == "titulo":
        nuvem_x = nuvem_x - 0.4
        if nuvem_x <= -LARGURA:
            nuvem_x = nuvem_x + LARGURA
        desenhar_cenario(tela, 0)
        escrever("Samurai Destiny", fonte_titulo, VERMELHO, None, 260)
        escrever("Aperte ENTER", fonte_media, BRANCO, None, 560)
        escrever("A/D: andar    ESPACO ou clique: golpe    W ou seta para cima: golpe para cima",
                 fonte_credito, BRANCO, None, 700)
        escrever("Creditos: samurai e tengu - Mattz Art | kitsune - hanguyen-lisa | fonte Yuji Syuku (Google Fonts)",
                 fonte_credito, BRANCO, None, 1010)
        pygame.display.update()
        relogio.tick(60)
        continue   # pula o resto do loop

    # ENTREGA 3 + G3: se perdeu ou venceu, guardo a tela e vou para a tela de fim
    if estado_jogo == "jogando" and (game_over or vitoria):
        tela_final = tela.copy()
        estado_jogo = "nome"

    # G3: telas de fim (digitar o nome e ranking)
    if estado_jogo == "nome" or estado_jogo == "ranking":
        tela.blit(tela_final, (0, 0))
        escuro = pygame.Surface((LARGURA, ALTURA))
        escuro.set_alpha(150)               # camada preta meio transparente por cima do jogo
        tela.blit(escuro, (0, 0))
        if vitoria:
            escrever("VITORIA!", fonte_titulo, DOURADO, None, 90)
        else:
            escrever("GAME OVER", fonte_titulo, VERMELHO, None, 90)
        escrever("Pontos: " + str(pontos), fonte_media, BRANCO, None, 320)

        if estado_jogo == "nome":
            escrever("Digite seu nome e aperte ENTER:", fonte_pequena, BRANCO, None, 480)
            escrever(nome_jogador + "_", fonte_media, DOURADO, None, 560)
        else:
            escrever("RANKING", fonte_media, DOURADO, None, 440)
            ranking = ler_ranking()
            for i in range(len(ranking)):
                if i < 5:                    # mostro so os 5 melhores
                    linha_texto = str(i + 1) + ".  " + ranking[i][1] + "  -  " + str(ranking[i][0])
                    escrever(linha_texto, fonte_pequena, BRANCO, None, 540 + i * 70)
            escrever("Aperte R para jogar de novo", fonte_pequena, BRANCO, None, 950)
        pygame.display.update()
        relogio.tick(60)
        continue   # pula o resto do loop

    # ENTREGA 1: movimento (A/D ou setas)
    # teclas apertadas A D 
    teclas = pygame.key.get_pressed()
    andando = False

    samurai_vel_x = 0

    # ENTREGA 2: nao andar enquanto ataca
    # Enquanto ataca, o samurai nao anda
    if not atacando:
        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            samurai_vel_x = -velocidade
            olhando_direita = False
            andando = True

        elif teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            samurai_vel_x = velocidade
            olhando_direita = True
            andando = True

    # ENTREGA 2: colisao com os blocos do mapa
    # Movo na horizontal e vejo se bateu em algum bloco solido
    samurai.x = samurai.x + samurai_vel_x
    for parede in paredes:
        if samurai.colliderect(parede):
            if samurai_vel_x > 0:
                samurai.right = parede.left
            if samurai_vel_x < 0:
                samurai.left = parede.right

    # ENTREGA 1: limitar o samurai na tela
    # limitar a tela
    if samurai.left < 0:
        samurai.left = 0
    if samurai.right > LARGURA:
        samurai.right = LARGURA

    # ENTREGA 2: gravidade e colisao com o chao
    # Gravidade: a velocidade de queda aumenta um pouco a cada volta
    samurai_vel_y = samurai_vel_y + 1
    if samurai_vel_y > 15:
        samurai_vel_y = 15
    samurai.y = samurai.y + samurai_vel_y

    # Se encostou no chao, para em cima dele
    for parede in paredes:
        if samurai.colliderect(parede):
            if samurai_vel_y > 0:
                samurai.bottom = parede.top
            if samurai_vel_y < 0:
                samurai.top = parede.bottom
            samurai_vel_y = 0

    # ENTREGA 1: animacao do samurai (ataque entrou na ENTREGA 2)
     # Escolho a animacao certa (o ataque tem prioridade)
    if atacando:
        if ataque_para_cima:
            nova_animacao = ataque_cima
        else:
            nova_animacao = ataque
    elif andando:
        nova_animacao = correndo
    else:
        nova_animacao = parado  

    # Se mudou de animacao, comeco do primeiro quadro
    if nova_animacao != animacao:
        animacao = nova_animacao
        quadro_atual = 0
        contador = 0

    # ENTREGA 2: ataque mais rapido
    # O ataque troca de quadro mais rapido que as outras animacoes
    if atacando:
        tempo_quadro = 2
    else:
        tempo_quadro = 5
    # ENTREGA 1: passar os quadros da animacao
    # A cada "tempo_quadro" voltas do loop passo para o proximo quadro
    contador = contador + 1
    if contador >= tempo_quadro:
        contador = 0
        quadro_atual = quadro_atual + 1
        if quadro_atual >= len(animacao):
            quadro_atual = 0
            # Se era o ataque, ele acabou: volta ao normal
            if atacando:
                atacando = False
            
    # ENTREGA 3: ondas - crio um inimigo novo de tempos em tempos
    tempo_criar = tempo_criar + 1
    intervalo = 150 - onda * 20      # a cada onda, os inimigos aparecem mais rapido
    if inimigos_para_criar > 0 and tempo_criar >= intervalo:
        tempo_criar = 0
        inimigos_para_criar = inimigos_para_criar - 1
        # sorteio o tipo (o tengu so aparece a partir da onda 2)
        if onda >= 2 and random.randint(1, 4) == 1:
            tipo = "tengu"
        elif random.randint(1, 3) == 1:
            tipo = "oni"
        else:
            tipo = "kitsune"
        inimigos.append(criar_inimigo(tipo))

    # Quando todos os inimigos da onda apareceram e morreram, passo para a proxima
    if inimigos_para_criar == 0 and len(inimigos) == 0:
        if onda == 5:
            vitoria = True                        # G3: sobreviveu as 5 ondas
        else:
            onda = onda + 1
            inimigos_para_criar = 2 + onda * 2    # cada onda tem mais inimigos

    # ENTREGA 3: movimento, ataque e animacao de cada inimigo
    for inimigo in inimigos:
        dados = TIPOS[inimigo["tipo"]]
        corpo = inimigo["corpo"]
        velocidade_inimigo = dados["velocidade"] + (onda - 1) // 2   # mais rapido nas ondas finais
        distancia = abs(samurai.centerx - corpo.centerx)              # distancia ate o samurai

        if inimigo["estado"] == "andando":
            # olha para o lado do samurai e anda (ou voa) ate ele
            inimigo["olhando_direita"] = samurai.centerx > corpo.centerx
            if corpo.centerx < samurai.centerx - 10:
                corpo.x = corpo.x + velocidade_inimigo
            elif corpo.centerx > samurai.centerx + 10:
                corpo.x = corpo.x - velocidade_inimigo

            if inimigo["tipo"] == "tengu":
                # o tengu desce ate ficar na altura da cabeca do samurai
                altura_alvo = samurai.top + 20
                if corpo.bottom < altura_alvo:
                    corpo.y = corpo.y + velocidade_inimigo
                chegou = distancia < dados["alcance"] and corpo.bottom >= altura_alvo - 5
            else:
                chegou = distancia < dados["alcance"]

            # chegou perto: comeca a atacar
            if chegou:
                inimigo["estado"] = "atacando"
                inimigo["quadro"] = 0
                inimigo["contador"] = 0

        # ENTREGA 3: colisao do inimigo com o samurai - no quadro do golpe, se estiver perto, perdeu
        if inimigo["estado"] == "atacando" and inimigo["quadro"] == dados["quadro_golpe"]:
            if distancia < dados["alcance"] + 20:
                game_over = True

        # escolho a animacao de acordo com o estado
        if inimigo["estado"] == "andando":
            lista = dados["andar"]
        elif inimigo["estado"] == "atacando":
            lista = dados["ataque"]
        elif inimigo["estado"] == "dano":
            lista = dados["dano"]
        elif inimigo["estado"] == "parado":
            lista = dados["parado"]
        else:
            lista = dados["morte"]

        # passo para o proximo quadro a cada 6 voltas do loop
        inimigo["contador"] = inimigo["contador"] + 1
        if inimigo["contador"] >= 6:
            inimigo["contador"] = 0
            inimigo["quadro"] = inimigo["quadro"] + 1
            if inimigo["quadro"] >= len(lista):
                if inimigo["estado"] == "andando":
                    inimigo["quadro"] = 0                 # andar fica repetindo
                elif inimigo["estado"] == "morrendo":
                    inimigo["quadro"] = len(lista) - 1
                    inimigo["remover"] = True             # acabou a morte: sai do jogo
                elif inimigo["estado"] == "atacando" and dados["parado"] != None:
                    inimigo["estado"] = "parado"          # oni: descansa um pouco depois de atacar
                    inimigo["quadro"] = 0
                else:
                    inimigo["estado"] = "andando"         # acabou o ataque, o dano ou o descanso: volta a andar
                    inimigo["quadro"] = 0

    # ENTREGA 2: animacoes do cenario
    # Nuvens andam devagar para a esquerda; quando andam uma tela inteira, voltam
    nuvem_x = nuvem_x - 0.4
    if nuvem_x <= -LARGURA:
        nuvem_x = nuvem_x + LARGURA

    # Arvores: troco de quadro a cada 12 voltas do loop
    contador_arvore = contador_arvore + 1
    if contador_arvore >= 12:
        contador_arvore = 0
        quadro_arvore = quadro_arvore + 1
        if quadro_arvore >= 4:
            quadro_arvore = 0

    # Lanternas: troco de quadro a cada 14 voltas do loop (mais devagar)
    contador_lanterna = contador_lanterna + 1
    if contador_lanterna >= 14:
        contador_lanterna = 0
        quadro_lanterna = quadro_lanterna + 1
        if quadro_lanterna >= 6:
            quadro_lanterna = 0

    # ENTREGA 1: desenhar o cenario
    # desenho do cenario primeiro dps o samurai
    desenhar_cenario(tela, fundo_atual)

    # ENTREGA 2: troca gradiente
    # Troca gradiente: depois do tempo, o proximo horario aparece aos poucos por cima
    tempo_fundo = tempo_fundo + 1
    if fundo_atual < len(fundos) - 1 and tempo_fundo > DURACAO_FUNDO:
        progresso = tempo_fundo - DURACAO_FUNDO          # quanto tempo de troca ja passou
        transparencia = progresso * 255 // DURACAO_TROCA  # vai de 0 (invisivel) ate 255 (visivel)
        if transparencia > 255:
            transparencia = 255
        desenhar_cenario(camada_troca, fundo_atual + 1)  # desenho o proximo horario na camada extra
        camada_troca.set_alpha(transparencia)
        tela.blit(camada_troca, (0, 0))
        # Quando o novo horario ficou totalmente visivel, ele vira o atual
        if progresso >= DURACAO_TROCA:
            fundo_atual = fundo_atual + 1
            tempo_fundo = 0

    # ENTREGA 1: desenhar o samurai
    imagem_samurai = animacao[quadro_atual]
    # O desenho e maior que o corpo: calculo onde a imagem fica em relacao ao retangulo
    desenho_y = samurai.y - 156
    if olhando_direita:
        desenho_x = samurai.x - 111
    else:
        # Espelho a imagem para ele olhar para a esquerda (o corpo muda de lugar na imagem)
        imagem_samurai = pygame.transform.flip(imagem_samurai, True, False)
        desenho_x = samurai.x - 117
    tela.blit(imagem_samurai, (desenho_x, desenho_y))

    # ENTREGA 2: area do golpe
    # Area do golpe: retangulo onde a espada acerta (so existe durante o ataque)
    if atacando:
        meio_x = desenho_x + TAMANHO_QUADRO * ESCALA // 2   # meio da imagem do samurai
        if ataque_para_cima and olhando_direita:
            area_golpe = pygame.Rect(meio_x - 50, desenho_y + 100, 160, 80)
        elif ataque_para_cima:
            area_golpe = pygame.Rect(meio_x - 110, desenho_y + 100, 160, 80)
        elif olhando_direita:
            area_golpe = pygame.Rect(meio_x + 40, desenho_y + 150, 100, 90)
        else:
            area_golpe = pygame.Rect(meio_x - 140, desenho_y + 150, 100, 90)

        # ENTREGA 3: colisao do golpe com o inimigo
        # G3 (bug corrigido): o golpe so acerta a partir do quadro 4, quando a espada corta de verdade
        # (antes acertava ja nos quadros em que o samurai so esta se preparando)
        for inimigo in inimigos:
            pode_levar_golpe = inimigo["estado"] == "andando" or inimigo["estado"] == "atacando" or inimigo["estado"] == "parado"
            # o tengu so morre com o golpe para cima; kitsune e oni so com o golpe para o lado
            if inimigo["tipo"] == "tengu":
                golpe_certo = ataque_para_cima
            else:
                golpe_certo = not ataque_para_cima
            if quadro_atual >= 4 and pode_levar_golpe and golpe_certo and area_golpe.colliderect(inimigo["corpo"]):
                inimigo["vida"] = inimigo["vida"] - 1
                inimigo["quadro"] = 0
                inimigo["contador"] = 0
                if inimigo["vida"] > 0:
                    inimigo["estado"] = "dano"            # oni: primeiro golpe
                else:
                    inimigo["estado"] = "morrendo"        # toca a animacao de morte e depois sai do jogo
                    pontos = pontos + TIPOS[inimigo["tipo"]]["pontos"]   # G3: ganha os pontos do inimigo

    # ENTREGA 3: tiro da lista os inimigos que morreram
    inimigos_vivos = []
    for inimigo in inimigos:
        if not inimigo["remover"]:
            inimigos_vivos.append(inimigo)
    inimigos = inimigos_vivos

    # ENTREGA 3: desenhar os inimigos
    for inimigo in inimigos:
        dados = TIPOS[inimigo["tipo"]]
        if inimigo["estado"] == "andando":
            lista = dados["andar"]
        elif inimigo["estado"] == "atacando":
            lista = dados["ataque"]
        elif inimigo["estado"] == "dano":
            lista = dados["dano"]
        elif inimigo["estado"] == "parado":
            lista = dados["parado"]
        else:
            lista = dados["morte"]
        imagem = lista[inimigo["quadro"]]
        ajuste_x = dados["ajuste_x"]
        # se ele olha para o lado contrario do desenho original, espelho a imagem
        if inimigo["olhando_direita"] != dados["olha_direita"]:
            imagem = pygame.transform.flip(imagem, True, False)
            ajuste_x = dados["largura_imagem"] - dados["ajuste_x"] - dados["largura"]
        tela.blit(imagem, (inimigo["corpo"].x - ajuste_x, inimigo["corpo"].y - dados["ajuste_y"]))

    # ENTREGA 2: petalas caindo
    # Petalas caindo (desenho por ultimo, para ficarem na frente de tudo)
    contador_petala = contador_petala + 1
    for p in petalas:
        p[1] = p[1] + p[2]      # cai
        p[0] = p[0] - 2         # vento para a esquerda
        if p[1] > ALTURA:       # saiu por baixo: volta para cima
            p[1] = -24
            p[0] = random.randint(0, LARGURA + 400)
        if contador_petala >= 6:   # gira a petala
            p[3] = p[3] + 1
            if p[3] >= 6:
                p[3] = 0
        tela.blit(petala_cores[fundo_atual][p[3]], (p[0], p[1]))
    if contador_petala >= 6:
        contador_petala = 0

    # G3: pontuacao e onda na tela
    escrever("Pontos: " + str(pontos), fonte_pequena, BRANCO, 40, 24)
    escrever("Onda " + str(onda) + "/5", fonte_pequena, BRANCO, LARGURA - 320, 24)

    pygame.display.update()
    relogio.tick(60)   # o jogo roda a 60 quadros por segundo

pygame.quit()
