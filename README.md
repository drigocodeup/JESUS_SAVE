Estrutura para o Projeto

D:\PROJETOS_NO_GIT\Game - JesusEscape\
├── main.py
├── src\
│   ├── __init__.py (vazio)
│   ├── game.py
│   ├── player.py (player humano)
│   ├── items.py
│   ├── map.py
│   ├── ai_enemy.py (inimiga que persegue)
│   ├── ai_friend.py (Jesus, aliada)
│   └── utils.py (carregar imagens com fallback)
├── assets\
│   ├── characters\
│   │   ├── user.png (player humano - renomeie se necessário)
│   │   ├── jesus.png (para AI amiga - crie placeholder azul se não tiver)
│   │   └── ai_enemy.png (inimiga)
│   └── items\
│       ├── apple.png (vermelho)
│       ├── heart.png (rosa - placeholder se não tiver)
│       ├── question-mark.png (? cinza)
│       ├── cross.png (+ preto)
│       └── coin.png (amarelo)
├── data\
│   └── map1.txt (veja abaixo)
└── high_scores.json (criado auto)