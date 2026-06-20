# 🌙 Vigia da Madrugada

Jogo de terror e sobrevivência em estilo *point-and-click*, inspirado na mecânica clássica de jogos de vigia noturno. Desenvolvido em **Python + PyGame**.

![Menu do jogo](screenshots/menu.png)

## 🎮 Sobre o jogo

Você é o vigia noturno de um estabelecimento abandonado. Sua missão: sobreviver até as 6 da manhã, gerenciando câmeras de segurança, portas e um sistema de energia limitado — enquanto algo se move pelos corredores.

- 🎥 Sistema de câmeras com 5 visualizações diferentes
- 🚪 Controle de portas esquerda e direita
- 🔋 Gerenciamento de energia com risco progressivo
- 👹 IA do inimigo com agressividade crescente
- 😱 Jumpscare com efeito visual e sonoro
- 🖼️ Cenários gerados com IA, sem uso de assets de terceiros
- 🔊 Trilha sonora e efeitos sonoros originais

![Gameplay](screenshots/gameplay.png)

## 🛠️ Tecnologias

- Python 3.12
- [PyGame](https://www.pygame.org/) 2.6
- PyInstaller (para geração do executável)

## ▶️ Como jogar

### Opção 1 — Executável (Windows)

Baixe a última versão em [Releases](../../releases) e execute o `VigiaDaMadrugada.exe`. Não requer Python instalado.

> ⚠️ O Windows pode exibir um aviso do SmartScreen, já que o executável não possui certificado digital. Clique em "Mais informações" → "Executar assim mesmo".

### Opção 2 — Rodando o código fonte

```bash
git clone  https://github.com/hiagozadurskidemoraes/vigia-da-madrugada.git
cd vigia-da-madrugada
pip install pygame
python main.py
```

## 🕹️ Controles

| Tecla | Ação |
|---|---|
| `1` a `5` | Trocar câmera |
| `A` | Abrir/fechar porta esquerda |
| `D` | Abrir/fechar porta direita |
| `ESPAÇO` | Alternar entre câmeras e escritório |
| `ESC` | Voltar ao menu |

## 📁 Estrutura do projeto
vigia-da-madrugada/

├── main.py

├── assets/

│   ├── images/

│   └── sounds/

└── README.md

## ✍️ Autor

Desenvolvido por **Hiago Zadurski de Moraes**.

Projeto criado originalmente como atividade acadêmica (TDE de Raciocínio Algorítmico — PUC-PR), expandido posteriormente como projeto de portfólio.