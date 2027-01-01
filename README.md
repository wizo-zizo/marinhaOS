# marinhaOS: Ocean Edition

Tema escuro de fundo do mar com tinta escorrendo, para KDE Plasma 6 (feito e testado no 6.8.4, base Arch).
Inspirado na interface de Splatoon; todos os desenhos daqui são originais.

![Recife neon](docs/recife.png)
![Porto pirata](docs/porto.png)
![Abissal](docs/abissal.png)
![Maré urbana](docs/cidade.png)
![Duelo de tinta, com os widgets](docs/widgets.png)

## Instalar no CachyOS

```sh
sudo pacman -S --needed git union rofi matugen
git clone https://github.com/wizo-zizo/marinhaOS ~/marinhaOS
cd ~/marinhaOS
./install.sh --aplicar            # ou abissal, porto, cidade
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

**Veio da versão com Kvantum?** Antes de atualizar: `sudo pacman -S --needed union rofi`.

## Usar sem terminal

![Lançador](docs/lancador.png)

- **Alt+Espaço** (ou Alt+F2) abre o lançador, no lugar do KRunner. As abas são Programas, Temas e Papel de parede. O mesmo atalho fecha.
- **Paleta na bandeja**, perto do relógio: troca o tema com um clique e abre os papéis de parede.
- **Área de trabalho:** ícones "Trocar tema" e "Trocar papel de parede". Se apagar, não voltam.
- **Duelo de tinta:** a aba Papel de parede traz, em cada tema, uma segunda imagem com as duas tintas brigando.
- **Widgets na área de trabalho:** na paleta da bandeja, aba "Área de trabalho", ligue ou desligue Splatoon Archives, Grizzco Bulletin e Fresh Gear. Segure com o mouse para mudar de lugar.
- **Imagens do jogo nos widgets:** passe o mouse na figura; a lupa abre a ficha na Inkipedia, e é só arrastar a imagem do navegador para cima do widget. Para pôr muitas de uma vez, jogue os arquivos em `Imagens/Splatoon Archives`, com o nome com que foram baixados. O `LEIA-ME.txt` da pasta explica. As imagens ficam só no seu computador.
- **Seus papéis de parede:** ponha as imagens em `Imagens/Wallpapers`. Elas aparecem com prévia, e as tintas se ajustam de leve à escolhida (Matugen). Cada tema lembra a sua imagem.

| Tema | Papel de parede | |
|---|---|---|
| Recife neon | recife de corais | ciano e coral |
| Abissal | criatura do abismo | violeta e verde, bem escuro |
| Porto pirata | porto ao entardecer, sem azul | âmbar e ferrugem, bom para a noite |
| Maré urbana | cidade com duas tintas brigando | limão e índigo |

## Usar pelo terminal

| Comando | |
|---|---|
| `ocean-tema recife` / `abissal` / `porto` / `cidade` | troca a paleta de tudo; também há atalhos no menu |
| `ocean-tema fundo FOTO` | põe um papel de parede seu e aproxima as duas tintas dele, de leve, com o Matugen |
| `ocean-tema fundo --duelo` | o papel de parede de disputa de tinta |
| `ocean-tema mesa arquivos sim` | liga um widget da área de trabalho (`arquivos`, `grizz` ou `roupa`; `nao` desliga) |
| `ocean-tema fundo --padrao` | volta ao papel de parede e às tintas do tema |

O Matugen só muda o matiz das tintas A e B (até 15° e 8°). Neutros, claridade e contraste não mudam.

## Boot (opcional, pede sudo)

![Menu do GRUB](docs/boot.png)

Do abismo à superfície: o menu do GRUB fica a 4000 m, a animação sobe enquanto o sistema liga (e desce ao desligar) e a tela de entrada fica na água rasa.

```sh
sudo pacman -S --needed plymouth os-prober     # os-prober é para o Windows aparecer no menu
sudo ./boot/instalar-boot.sh                   # ou só uma parte: grub, plymouth, login
sudo ./boot/instalar-boot.sh --desfazer
```

- Tudo que muda é guardado em `/var/lib/ocean-edition`. O menu novo só substitui o atual depois de conferido.
- O sistema aparece no menu como "MarinhaOS". Para outro nome, ponha `OCEAN_NOME="..."` em `/etc/default/grub`.
- O menu travou ou reiniciou? `sudo ./boot/instalar-boot.sh --diagnostico` grava um relatório na sua pasta pessoal.
- O Windows vira a segunda opção, com o nome "Windows 11". Para outro nome, ponha `OCEAN_WINDOWS="Windows 10"` em `/etc/default/grub`.
- Só mexe no menu se o computador usar GRUB. Com systemd-boot, Limine ou rEFInd, ele avisa e pula.
- A tela de entrada completa é para o SDDM. O Plasma Login não aceita temas: nele entra só o fundo, ou use `login --usar-sddm` para trocar.
- Tenha um pendrive de instalação à mão antes de mexer no boot, como em qualquer mudança dessas.

## O que tem

![Som e redes](docs/paineis.png)

- **Janelas:** moldura com tinta escorrendo, também para fora nos cantos de baixo. Abrem como respingo e fecham como bolha.
- **Notificações:** caem como pingos e escorrem. Prazo em volta do "fechar", botões de ação, resposta e progresso de cópias. Clique do meio na gota do painel liga "Não perturbe".
- **Relógio das marés:** calendário com feriados nacionais (Brasil ou Portugal), fase da lua e força da maré. A maré é a regra geral de lua nova e cheia; não serve para navegar.
- **Previsão do tempo** dentro do calendário. Escolha a cidade ali mesmo; só então ele usa a internet, com os dados do [Open-Meteo](https://open-meteo.com) (CC BY 4.0, uso não comercial). Substitui o widget de tempo da bandeja.
- **Som e redes** em painéis próprios: saídas, entradas e volume de cada programa; Wi-Fi, cabo e VPN, com senha, detalhes e "esquecer".
- **Tela de bloqueio** no desenho da tela de entrada. Vale para o Plasma 6.8; em outra versão, volta sozinha à tela padrão até ser testada.
- **Splatoon Archives, Grizzco Bulletin e Fresh Gear:** widgets com armas, personagens, recados e uma peça de roupa por dia. Os textos estão em `widgets/org.oceanedition.*/contents/dados/*.json`; edite e reinstale.
- **Botões, seletores, controles, dicas e menus** no mesmo desenho, pelo Union. Trocam de cor com os programas abertos.
- **Ícones** da bandeja, das Configurações e dos programas comuns. Navegadores são bússolas de cores diferentes.
- **Firefox, Chrome e parentes** usam a moldura do sistema; programas GTK ganham a barra de tinta. Feche o navegador antes de instalar.
- **Terminal:** Konsole já configurado. Para os outros, inclua o arquivo da paleta em uso, em `~/.local/share/ocean-edition/cores/atual/`:
  - kitty: `include ~/.local/share/ocean-edition/cores/atual/kitty.conf`
  - Alacritty: `general.import = ["~/.local/share/ocean-edition/cores/atual/alacritty.toml"]`
  - Ghostty: `config-file = ~/.local/share/ocean-edition/cores/atual/ghostty`
  - foot: `include=~/.local/share/ocean-edition/cores/atual/foot.ini`
  - btop: copie `btop.theme` para `~/.config/btop/themes/`
  - qualquer outro programa: `cores.json`

## Limites

- Firefox, Chrome e programas GTK mudam de cor quando são reabertos.
- A moldura combina com borda e botões de tamanho Normal.
- Steam, Discord e outros que desenham a própria janela não usam a moldura. Flatpaks seguem o tema só em parte.
- Splatoon e os nomes de armas, personagens e marcas são da Nintendo. Este é um projeto de fã, sem ligação com ela, e não inclui artes do jogo.

## Mexer no tema

As cores ficam só em `PALETAS`, em `geradores/ocean_edition.py`. Edite e rode `./install.sh --aplicar` (sem dizer a paleta, ele mantém a atual).
`geradores/ocean_fundos.py` refaz os papéis de parede e `geradores/ocean_boot.py`, as imagens do boot (precisam de `rsvg-convert`; o boot também de `grub-mkfont`, ImageMagick e fonttools).
