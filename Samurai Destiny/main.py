import pygame
import random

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
            # ENTREGA 2: ataques (espaco, clique, seta para cima ou W)
 #Espaco: comeca o ataque (se ja nao estiver atacando)
            if evento.key == pygame.K_SPACE and not atacando:
                atacando = True
                ataque_para_cima = False
            # Seta para cima ou W: ataque para cima
            if (evento.key == pygame.K_UP or evento.key == pygame.K_w) and not atacando:
                atacando = True
                ataque_para_cima = True
        # Clique com o botao esquerdo do mouse tambem ataca
        if evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1 and not atacando:
                atacando = True
                ataque_para_cima = False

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

    pygame.display.update()
    relogio.tick(60)   # o jogo roda a 60 quadros por segundo

pygame.quit()