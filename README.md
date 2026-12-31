# marinhaOS: Ocean Edition

Tema escuro de fundo do mar com tinta escorrendo, para KDE Plasma 6 (feito e testado no 6.8.4, base Arch).
Inspirado na interface de Splatoon; todos os desenhos daqui são originais.

![Recife neon](docs/recife.png)
![Porto pirata](docs/porto.png)
![Abissal](docs/abissal.png)

## Instalar no CachyOS

```sh
sudo pacman -S --needed git kvantum matugen
git clone https://github.com/wizo-zizo/marinhaOS ~/marinhaOS
cd ~/marinhaOS
./install.sh --aplicar            # ou: ./install.sh --aplicar abissal
```

Depois saia da sessão e entre de novo uma vez, para a fonte do título das janelas valer.
Guarde a pasta: é por ela que o tema se atualiza.
`./install.sh --desinstalar` remove tudo e devolve o visual de antes. Nada usa `sudo` nem sai da pasta do usuário.

**Cursor:** em Configurações, Cores e temas, Ponteiros, baixe o pacote "Splatoon 3". Depois rode
`./install.sh --aplicar` de novo: cada paleta passa a usar a variante que combina
(ciano em Recife e Porto, amarelo em Abissal). A preferência fica em `CURSOR`, em `geradores/ocean_edition.py`.

## Atualizar

```sh
ocean-tema atualizar
```

Baixa o que mudou no repositório, mostra a lista e reaplica. Sua paleta e seu papel de parede continuam.
Se `ocean-tema` não for encontrado, use `~/.local/bin/ocean-tema` ou `./install.sh --atualizar`.
Mudanças na moldura das janelas podem pedir sair e entrar na sessão.

## Usar

| Comando | |
|---|---|
| `ocean-tema recife` / `abissal` / `porto` | troca a paleta de tudo; também há atalhos no menu |
| `ocean-tema fundo FOTO` | põe um papel de parede seu e aproxima as duas tintas dele, de leve, com o Matugen |
| `ocean-tema fundo --padrao` | volta ao papel de parede e às tintas do tema |

O Matugen só muda o matiz das tintas A e B (até 15° e 8°). Neutros, claridade e contraste não mudam.

## O que tem

- **Janelas:** moldura com tinta escorrendo, também para fora nos cantos de baixo. Abrem como respingo e fecham como bolha.
- **Notificações:** caem como pingos e escorrem. Prazo em volta do "fechar", botões de ação, resposta e progresso de cópias. Clique do meio na gota do painel liga "Não perturbe".
- **Relógio das marés:** calendário com feriados nacionais (Brasil ou Portugal), fase da lua e força da maré, sem internet. A maré é a regra geral de lua nova e cheia; não serve para navegar.
- **Apps, painel, menus e ícones** no mesmo desenho.
- **Terminal:** Konsole já configurado. Para os outros, inclua o arquivo da paleta em uso, em `~/.local/share/ocean-edition/cores/atual/`:
  - kitty: `include ~/.local/share/ocean-edition/cores/atual/kitty.conf`
  - Alacritty: `general.import = ["~/.local/share/ocean-edition/cores/atual/alacritty.toml"]`
  - Ghostty: `config-file = ~/.local/share/ocean-edition/cores/atual/ghostty`
  - foot: `include=~/.local/share/ocean-edition/cores/atual/foot.ini`
  - btop: copie `btop.theme` para `~/.config/btop/themes/`
  - qualquer outro programa: `cores.json`

## Limites

- Programas abertos só mudam o estilo dos botões quando são reabertos.
- A moldura combina com borda e botões de tamanho Normal.
- Steam, Firefox com barra própria e Flatpaks seguem o tema só em parte.

## Mexer no tema

As cores ficam só em `PALETAS`, em `geradores/ocean_edition.py`. Edite e rode `./install.sh --aplicar` (sem dizer a paleta, ele mantém a atual).
`geradores/ocean_fundos.py` refaz os papéis de parede (precisa do `rsvg-convert`).
