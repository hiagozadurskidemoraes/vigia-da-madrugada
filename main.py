import pygame
import sys
import os
import random

pygame.init()
pygame.mixer.init()

LARGURA, ALTURA = 1000, 650
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Vigia da Madrugada")

RELOGIO = pygame.time.Clock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE_DIR, "assets")
PASTA_IMAGENS = os.path.join(ASSETS, "images")
PASTA_SONS = os.path.join(ASSETS, "sounds")


def carregar_imagem(nome_arquivo, tamanho=None):
    caminho = os.path.join(PASTA_IMAGENS, nome_arquivo)
    try:
        img = pygame.image.load(caminho).convert_alpha()
        if tamanho:
            img = pygame.transform.smoothscale(img, tamanho)
        return img
    except (pygame.error, FileNotFoundError):
        print(f"AVISO: não foi possível carregar a imagem '{nome_arquivo}'. Usando cor sólida no lugar.")
        largura_fallback, altura_fallback = tamanho if tamanho else (LARGURA, ALTURA)
        img = pygame.Surface((largura_fallback, altura_fallback))
        img.fill((40, 20, 20))
        return img


def carregar_som(nome_arquivo):
    caminho = os.path.join(PASTA_SONS, nome_arquivo)
    try:
        return pygame.mixer.Sound(caminho)
    except (pygame.error, FileNotFoundError):
        print(f"AVISO: não foi possível carregar o som '{nome_arquivo}'.")
        return None


def tocar_som(som, volume=1.0):
    if som is not None:
        som.set_volume(volume)
        som.play()


IMG_FUNDO_MENU = carregar_imagem("fundo_menu.png", (LARGURA, ALTURA))
IMG_FUNDO_OPCOES = carregar_imagem("fundo_opcoes.png", (LARGURA, ALTURA))
IMG_ESCRITORIO = carregar_imagem("escritorio.png", (LARGURA, ALTURA))
IMG_CAM1_SALAO = carregar_imagem("cam1_salao.png", (LARGURA, ALTURA))
IMG_CAM2_LESTE = carregar_imagem("cam2_corredor_leste.png", (LARGURA, ALTURA))
IMG_CAM3_OESTE = carregar_imagem("cam3_corredor_oeste.png", (LARGURA, ALTURA))
IMG_CAM4_PORTA_ESQ = carregar_imagem("cam4_porta_esq.png", (LARGURA, ALTURA))
IMG_CAM5_PORTA_DIR = carregar_imagem("cam5_porta_dir.png", (LARGURA, ALTURA))
IMG_INIMIGO = carregar_imagem("inimigo.png", (260, 380))
IMG_JUMPSCARE = carregar_imagem("jumpscare.png", (LARGURA, ALTURA))

SOM_MUSICA_MENU = os.path.join(PASTA_SONS, "musica_menu.wav")
SOM_AMBIENTE_JOGO = os.path.join(PASTA_SONS, "ambiente_jogo.wav")
SOM_CLIQUE = carregar_som("clique.wav")
SOM_HOVER = carregar_som("hover.wav")
SOM_PORTA = carregar_som("porta.wav")
SOM_CAMERA = carregar_som("camera.wav")
SOM_ALARME = carregar_som("alarme.wav")
SOM_JUMPSCARE = carregar_som("jumpscare.wav")

MENU = "menu"
OPCOES = "opcoes"
JOGANDO = "jogando"
JUMPSCARE_ATIVO = "jumpscare"
GAMEOVER = "gameover"
VITORIA = "vitoria"

estado_atual = MENU

fonte_titulo = pygame.font.SysFont("arial", 56, bold=True)
fonte_botao = pygame.font.SysFont("arial", 32, bold=True)
fonte_pequena = pygame.font.SysFont("arial", 16)
fonte_hud = pygame.font.SysFont("arial", 22, bold=True)
fonte_hud_pequena = pygame.font.SysFont("arial", 16)
fonte_grande_aviso = pygame.font.SysFont("arial", 48, bold=True)

volume_musica = 0.5
efeitos_ativados = True
tela_cheia = False

mapa_salas = {
    "cam1": {"vizinhas": ["cam2", "cam3"]},
    "cam2": {"vizinhas": ["cam1", "porta_dir"]},
    "cam3": {"vizinhas": ["cam1", "porta_esq"]},
    "porta_esq": {"vizinhas": ["cam3", "office"]},
    "porta_dir": {"vizinhas": ["cam2", "office"]},
}

imagens_por_camera = {
    "cam1": IMG_CAM1_SALAO,
    "cam2": IMG_CAM2_LESTE,
    "cam3": IMG_CAM3_OESTE,
    "porta_esq": IMG_CAM4_PORTA_ESQ,
    "porta_dir": IMG_CAM5_PORTA_DIR,
}

nomes_camera = {
    "cam1": "CÂM. 1 - Salão Principal",
    "cam2": "CÂM. 2 - Corredor Leste",
    "cam3": "CÂM. 3 - Corredor Oeste",
    "porta_esq": "CÂM. 4 - Porta Esquerda",
    "porta_dir": "CÂM. 5 - Porta Direita",
}


class EstadoJogo:
    def __init__(self):
        self.energia = 100.0
        self.hora_atual = 0
        self.tempo_acumulado_hora = 0.0
        self.duracao_hora_segundos = 8.0

        self.porta_esq_fechada = False
        self.porta_dir_fechada = False

        self.camera_aberta = True
        self.camera_selecionada = "cam1"

        self.monstro_sala_atual = "cam1"
        self.monstro_agressividade = 0.15
        self.monstro_tempo_desde_movimento = 0.0
        self.monstro_intervalo_decisao = 4.0

        self.tempo_jumpscare = 0.0

        self.alarme_tocando = False


jogo = EstadoJogo()


def reiniciar_jogo():
    global jogo
    jogo = EstadoJogo()


def atualizar_ia_monstro(dt):
    jogo.monstro_tempo_desde_movimento += dt
    if jogo.monstro_tempo_desde_movimento < jogo.monstro_intervalo_decisao:
        return

    jogo.monstro_tempo_desde_movimento = 0.0

    if random.random() > jogo.monstro_agressividade:
        return

    if jogo.monstro_sala_atual == "porta_esq":
        if not jogo.porta_esq_fechada:
            ativar_jumpscare()
            return
        else:
            if random.random() < 0.5:
                jogo.monstro_sala_atual = random.choice(mapa_salas["porta_esq"]["vizinhas"])
        return

    if jogo.monstro_sala_atual == "porta_dir":
        if not jogo.porta_dir_fechada:
            ativar_jumpscare()
            return
        else:
            if random.random() < 0.5:
                jogo.monstro_sala_atual = random.choice(mapa_salas["porta_dir"]["vizinhas"])
        return

    vizinhas = mapa_salas[jogo.monstro_sala_atual]["vizinhas"]
    jogo.monstro_sala_atual = random.choice(vizinhas)


def ativar_jumpscare():
    global estado_atual
    estado_atual = JUMPSCARE_ATIVO
    jogo.tempo_jumpscare = 0.0
    pygame.mixer.music.stop()
    tocar_som(SOM_JUMPSCARE, volume=1.0)


def custo_energia_por_segundo():
    custo_base = 1.4
    if jogo.camera_aberta:
        custo_base += 1.0
    if jogo.porta_esq_fechada:
        custo_base += 1.1
    if jogo.porta_dir_fechada:
        custo_base += 1.1
    return custo_base


def atualizar_jogo(dt):
    global estado_atual

    jogo.energia -= custo_energia_por_segundo() * dt
    if jogo.energia <= 0:
        jogo.energia = 0
        jogo.porta_esq_fechada = False
        jogo.porta_dir_fechada = False
        jogo.camera_aberta = False
        jogo.monstro_agressividade = min(1.0, jogo.monstro_agressividade + 0.01 * dt)

    if jogo.energia < 20 and not jogo.alarme_tocando:
        jogo.alarme_tocando = True
        if SOM_ALARME and efeitos_ativados:
            SOM_ALARME.set_volume(0.3)
            SOM_ALARME.play(-1)
    elif jogo.energia >= 20 and jogo.alarme_tocando:
        jogo.alarme_tocando = False
        if SOM_ALARME:
            SOM_ALARME.stop()

    jogo.tempo_acumulado_hora += dt
    if jogo.tempo_acumulado_hora >= jogo.duracao_hora_segundos:
        jogo.tempo_acumulado_hora = 0.0
        jogo.hora_atual += 1
        jogo.monstro_agressividade = min(1.0, jogo.monstro_agressividade + 0.05)
        if jogo.hora_atual >= 6:
            if SOM_ALARME:
                SOM_ALARME.stop()
            pygame.mixer.music.stop()
            estado_atual = VITORIA
            return

    atualizar_ia_monstro(dt)


def desenhar_texto_centralizado(texto, fonte, cor, y):
    render = fonte.render(texto, True, cor)
    TELA.blit(render, (LARGURA // 2 - render.get_width() // 2, y))
    return render.get_rect(center=(LARGURA // 2, y + render.get_height() // 2))


class Botao:
    def __init__(self, texto, x, y, largura, altura, fonte):
        self.texto = texto
        self.rect = pygame.Rect(x, y, largura, altura)
        self.fonte = fonte
        self.hover_anterior = False

    def desenhar(self, mouse_pos):
        sobre_mouse = self.rect.collidepoint(mouse_pos)

        if sobre_mouse and not self.hover_anterior:
            tocar_som(SOM_HOVER, volume=0.5)
        self.hover_anterior = sobre_mouse

        cor_fundo = (90, 15, 15) if sobre_mouse else (35, 30, 32)
        cor_texto = (255, 220, 0) if sobre_mouse else (255, 255, 255)

        overlay = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        overlay.fill((*cor_fundo, 200))
        TELA.blit(overlay, self.rect.topleft)
        pygame.draw.rect(TELA, (120, 110, 110), self.rect, 2, border_radius=6)

        render = self.fonte.render(self.texto, True, cor_texto)
        TELA.blit(render, render.get_rect(center=self.rect.center))

    def clicado(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)


botao_jogar = Botao("Jogar", LARGURA // 2 - 140, 320, 280, 55, fonte_botao)
botao_opcoes = Botao("Opções", LARGURA // 2 - 140, 390, 280, 55, fonte_botao)
botao_sair = Botao("Sair", LARGURA // 2 - 140, 460, 280, 55, fonte_botao)

botao_tela_cheia = Botao("Tela Cheia: Desligada", LARGURA // 2 - 160, 220, 320, 50, fonte_pequena)
botao_volume_menos = Botao("Volume -", LARGURA // 2 - 160, 300, 150, 50, fonte_pequena)
botao_volume_mais = Botao("Volume +", LARGURA // 2 + 10, 300, 150, 50, fonte_pequena)
botao_efeitos = Botao("Efeitos: Ligados", LARGURA // 2 - 160, 380, 320, 50, fonte_pequena)
botao_voltar_opcoes = Botao("Voltar", LARGURA // 2 - 100, 480, 200, 50, fonte_botao)

botao_gameover_tentar = Botao("Tentar de Novo", LARGURA // 2 - 160, 380, 320, 55, fonte_botao)
botao_gameover_menu = Botao("Voltar ao Menu", LARGURA // 2 - 160, 450, 320, 55, fonte_botao)

botao_vitoria_jogar = Botao("Jogar de Novo", LARGURA // 2 - 160, 380, 320, 55, fonte_botao)
botao_vitoria_menu = Botao("Voltar ao Menu", LARGURA // 2 - 160, 450, 320, 55, fonte_botao)


def iniciar_musica_menu():
    try:
        pygame.mixer.music.load(SOM_MUSICA_MENU)
        pygame.mixer.music.set_volume(volume_musica)
        pygame.mixer.music.play(-1)
    except pygame.error:
        print("AVISO: não foi possível carregar a música do menu.")


def iniciar_som_ambiente_jogo():
    try:
        pygame.mixer.music.load(SOM_AMBIENTE_JOGO)
        pygame.mixer.music.set_volume(volume_musica * 0.6)
        pygame.mixer.music.play(-1)
    except pygame.error:
        print("AVISO: não foi possível carregar o som ambiente do jogo.")


iniciar_musica_menu()

executando = True
while executando:
    dt = RELOGIO.tick(60) / 1000.0
    mouse_pos = pygame.mouse.get_pos()

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            executando = False

        if evento.type == pygame.KEYDOWN:
            if estado_atual == JOGANDO:
                if evento.key == pygame.K_ESCAPE:
                    estado_atual = MENU
                    iniciar_musica_menu()
                elif evento.key == pygame.K_a:
                    jogo.porta_esq_fechada = not jogo.porta_esq_fechada
                    tocar_som(SOM_PORTA, volume=0.7)
                elif evento.key == pygame.K_d:
                    jogo.porta_dir_fechada = not jogo.porta_dir_fechada
                    tocar_som(SOM_PORTA, volume=0.7)
                elif evento.key == pygame.K_SPACE:
                    jogo.camera_aberta = not jogo.camera_aberta
                    tocar_som(SOM_CAMERA, volume=0.6)
                elif evento.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                    mapa_teclas = {
                        pygame.K_1: "cam1",
                        pygame.K_2: "cam2",
                        pygame.K_3: "cam3",
                        pygame.K_4: "porta_esq",
                        pygame.K_5: "porta_dir",
                    }
                    jogo.camera_selecionada = mapa_teclas[evento.key]
                    jogo.camera_aberta = True
                    tocar_som(SOM_CAMERA, volume=0.6)

            elif estado_atual == GAMEOVER:
                if evento.key == pygame.K_RETURN:
                    reiniciar_jogo()
                    estado_atual = JOGANDO
                    iniciar_som_ambiente_jogo()
                elif evento.key == pygame.K_ESCAPE:
                    estado_atual = MENU
                    iniciar_musica_menu()

            elif estado_atual == VITORIA:
                if evento.key == pygame.K_RETURN:
                    reiniciar_jogo()
                    estado_atual = JOGANDO
                    iniciar_som_ambiente_jogo()
                elif evento.key == pygame.K_ESCAPE:
                    estado_atual = MENU
                    iniciar_musica_menu()

            elif estado_atual == OPCOES:
                if evento.key == pygame.K_ESCAPE:
                    estado_atual = MENU

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if estado_atual == MENU:
                if botao_jogar.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    reiniciar_jogo()
                    estado_atual = JOGANDO
                    iniciar_som_ambiente_jogo()
                elif botao_opcoes.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    estado_atual = OPCOES
                elif botao_sair.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    executando = False

            elif estado_atual == OPCOES:
                if botao_tela_cheia.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    tela_cheia = not tela_cheia
                    if tela_cheia:
                        TELA = pygame.display.set_mode((LARGURA, ALTURA), pygame.FULLSCREEN)
                    else:
                        TELA = pygame.display.set_mode((LARGURA, ALTURA))
                elif botao_volume_menos.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    volume_musica = max(0.0, volume_musica - 0.1)
                    pygame.mixer.music.set_volume(volume_musica)
                elif botao_volume_mais.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    volume_musica = min(1.0, volume_musica + 0.1)
                    pygame.mixer.music.set_volume(volume_musica)
                elif botao_efeitos.clicado(mouse_pos):
                    efeitos_ativados = not efeitos_ativados
                    if efeitos_ativados:
                        tocar_som(SOM_CLIQUE)
                elif botao_voltar_opcoes.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    estado_atual = MENU

            elif estado_atual == GAMEOVER:
                if botao_gameover_tentar.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    reiniciar_jogo()
                    estado_atual = JOGANDO
                    iniciar_som_ambiente_jogo()
                elif botao_gameover_menu.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    estado_atual = MENU
                    iniciar_musica_menu()

            elif estado_atual == VITORIA:
                if botao_vitoria_jogar.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    reiniciar_jogo()
                    estado_atual = JOGANDO
                    iniciar_som_ambiente_jogo()
                elif botao_vitoria_menu.clicado(mouse_pos):
                    tocar_som(SOM_CLIQUE)
                    estado_atual = MENU
                    iniciar_musica_menu()

    if estado_atual == JOGANDO:
        atualizar_jogo(dt)

    elif estado_atual == JUMPSCARE_ATIVO:
        jogo.tempo_jumpscare += dt
        if jogo.tempo_jumpscare > 2.0:
            estado_atual = GAMEOVER

    if estado_atual == MENU:
        TELA.blit(IMG_FUNDO_MENU, (0, 0))
        desenhar_texto_centralizado("VIGIA DA MADRUGADA", fonte_titulo, (220, 30, 30), 130)
        botao_jogar.desenhar(mouse_pos)
        botao_opcoes.desenhar(mouse_pos)
        botao_sair.desenhar(mouse_pos)
        desenhar_texto_centralizado("Criado por Hiago Zadurski de Moraes", fonte_pequena, (180, 180, 180), ALTURA - 30)

    elif estado_atual == OPCOES:
        TELA.blit(IMG_FUNDO_OPCOES, (0, 0))
        overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        TELA.blit(overlay, (0, 0))

        desenhar_texto_centralizado("OPÇÕES", fonte_titulo, (220, 30, 30), 110)

        botao_tela_cheia.texto = f"Tela Cheia: {'Ligada' if tela_cheia else 'Desligada'}"
        botao_tela_cheia.desenhar(mouse_pos)

        botao_volume_menos.desenhar(mouse_pos)
        botao_volume_mais.desenhar(mouse_pos)
        desenhar_texto_centralizado(f"Volume: {int(volume_musica * 100)}%", fonte_pequena, (255, 255, 255), 360)

        botao_efeitos.texto = f"Efeitos: {'Ligados' if efeitos_ativados else 'Desligados'}"
        botao_efeitos.desenhar(mouse_pos)

        botao_voltar_opcoes.desenhar(mouse_pos)

    elif estado_atual == JOGANDO:
        if jogo.camera_aberta:
            imagem_atual = imagens_por_camera[jogo.camera_selecionada]
            TELA.blit(imagem_atual, (0, 0))

            nome_atual = nomes_camera[jogo.camera_selecionada]
            faixa_nome = pygame.Surface((LARGURA, 40), pygame.SRCALPHA)
            faixa_nome.fill((0, 0, 0, 150))
            TELA.blit(faixa_nome, (0, 0))
            render_nome = fonte_hud_pequena.render(nome_atual, True, (200, 230, 200))
            TELA.blit(render_nome, (15, 10))

            if jogo.monstro_sala_atual == jogo.camera_selecionada:
                pos_x = LARGURA - IMG_INIMIGO.get_width() - 60
                pos_y = ALTURA - IMG_INIMIGO.get_height() - 80
                TELA.blit(IMG_INIMIGO, (pos_x, pos_y))

            faixa_botoes = pygame.Surface((LARGURA, 100), pygame.SRCALPHA)
            faixa_botoes.fill((0, 0, 0, 170))
            TELA.blit(faixa_botoes, (0, ALTURA - 100))

            posicoes_mapa = {
                "porta_esq": (90, ALTURA - 50),
                "cam3": (300, ALTURA - 50),
                "cam1": (500, ALTURA - 50),
                "cam2": (700, ALTURA - 50),
                "porta_dir": (910, ALTURA - 50),
            }
            conexoes_mapa = [
                ("porta_esq", "cam3"), ("cam3", "cam1"),
                ("cam1", "cam2"), ("cam2", "porta_dir"),
            ]
            nomes_mapa = {
                "porta_esq": ["4", "Porta Esq."], "cam3": ["3", "Corr. Oeste"],
                "cam1": ["1", "Salão"], "cam2": ["2", "Corr. Leste"],
                "porta_dir": ["5", "Porta Dir."],
            }

            for a, b in conexoes_mapa:
                pygame.draw.line(TELA, (80, 75, 78), posicoes_mapa[a], posicoes_mapa[b], 3)

            for chave, pos in posicoes_mapa.items():
                selecionada = chave == jogo.camera_selecionada
                cor_caixa = (255, 200, 0) if selecionada else (50, 45, 48)
                cor_texto = (20, 20, 20) if selecionada else (220, 220, 220)
                rect = pygame.Rect(pos[0] - 45, pos[1] - 25, 90, 50)
                pygame.draw.rect(TELA, cor_caixa, rect, border_radius=6)
                pygame.draw.rect(TELA, (120, 115, 118), rect, 2, border_radius=6)
                numero, nome = nomes_mapa[chave]
                render_nome = fonte_hud_pequena.render(nome, True, cor_texto)
                TELA.blit(render_nome, (pos[0] - render_nome.get_width() // 2, pos[1] - 8))
        else:
            TELA.blit(IMG_ESCRITORIO, (0, 0))

        if not jogo.camera_aberta:
            faixa_hud = pygame.Surface((LARGURA, 60), pygame.SRCALPHA)
            faixa_hud.fill((0, 0, 0, 160))
            TELA.blit(faixa_hud, (0, 0))

            render_hora = fonte_hud.render(f"{jogo.hora_atual}h / 6h", True, (255, 255, 255))
            TELA.blit(render_hora, (15, 15))

            largura_barra = 200
            pygame.draw.rect(TELA, (60, 60, 60), (LARGURA - largura_barra - 20, 18, largura_barra, 24), border_radius=4)
            cor_energia = (60, 200, 90) if jogo.energia > 40 else (220, 180, 40) if jogo.energia > 20 else (220, 40, 40)
            largura_atual = int((largura_barra - 4) * (jogo.energia / 100))
            pygame.draw.rect(TELA, cor_energia, (LARGURA - largura_barra - 18, 20, max(0, largura_atual), 20), border_radius=4)
            render_energia = fonte_hud_pequena.render(f"{int(jogo.energia)}%", True, (255, 255, 255))
            TELA.blit(render_energia, (LARGURA - largura_barra - 20 + largura_barra // 2 - 15, 22))

            cor_porta_esq = (200, 40, 40) if jogo.porta_esq_fechada else (60, 200, 90)
            cor_porta_dir = (200, 40, 40) if jogo.porta_dir_fechada else (60, 200, 90)
            pygame.draw.circle(TELA, cor_porta_esq, (LARGURA // 2 - 40, 30), 12)
            pygame.draw.circle(TELA, cor_porta_dir, (LARGURA // 2 + 40, 30), 12)
            TELA.blit(fonte_hud_pequena.render("Esq.", True, (255, 255, 255)), (LARGURA // 2 - 65, 45))
            TELA.blit(fonte_hud_pequena.render("Dir.", True, (255, 255, 255)), (LARGURA // 2 + 25, 45))

            faixa_instrucoes = pygame.Surface((LARGURA, 26), pygame.SRCALPHA)
            faixa_instrucoes.fill((0, 0, 0, 160))
            TELA.blit(faixa_instrucoes, (0, ALTURA - 26))
            desenhar_texto_centralizado(
                "[1-5] Câmeras   [A] Porta Esq.   [D] Porta Dir.   [ESPAÇO] Câmeras On/Off   [ESC] Menu",
                fonte_pequena, (220, 220, 220), ALTURA - 22
            )

    elif estado_atual == JUMPSCARE_ATIVO:
        deslocamento_x = random.randint(-15, 15)
        deslocamento_y = random.randint(-15, 15)
        TELA.fill((0, 0, 0))
        TELA.blit(IMG_JUMPSCARE, (deslocamento_x, deslocamento_y))

    elif estado_atual == GAMEOVER:
        TELA.fill((10, 5, 5))
        desenhar_texto_centralizado("VOCÊ FOI PEGO", fonte_grande_aviso, (220, 30, 30), 180)
        desenhar_texto_centralizado(f"Você não sobreviveu além da hora {jogo.hora_atual}h", fonte_pequena, (200, 200, 200), 250)
        botao_gameover_tentar.desenhar(mouse_pos)
        botao_gameover_menu.desenhar(mouse_pos)

    elif estado_atual == VITORIA:
        TELA.fill((5, 12, 8))
        desenhar_texto_centralizado("VOCÊ SOBREVIVEU ATÉ O AMANHECER", fonte_grande_aviso, (60, 220, 100), 160)
        botao_vitoria_jogar.desenhar(mouse_pos)
        botao_vitoria_menu.desenhar(mouse_pos)

    pygame.display.flip()

pygame.quit()
sys.exit()