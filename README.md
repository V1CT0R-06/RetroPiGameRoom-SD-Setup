# RetroPiGameRoom SD Setup

Prepara uma imagem Batocera com as definições do RetroPiGameRoom para o teu Raspberry Pi. O Pi 3B+ é o modelo recomendado.

## 1. Escolher a imagem

Escolhe o teu modelo. O script descarrega a imagem oficial dessa família e aplica as definições do RetroPiGameRoom. [Modelos suportados pelo Batocera](https://batocera.org/download?group=raspberry-pi)

| Raspberry Pi | Comando |
| --- | --- |
| Pi 1, Zero, Zero W, Zero WH e CM1 | `./prepare.sh --model pi1` |
| Pi 2 Model B | `./prepare.sh --model pi2` |
| Pi 3, Zero 2 W, CM3 e CM3+ | `./prepare.sh --model pi3` |
| Pi 4, Pi 400, CM4 e CM4S | `./prepare.sh --model pi4` |
| Pi 5, Pi 500 e CM5 | `./prepare.sh --model pi5` |

<details>
<summary>Instalar as ferramentas e descarregar o projeto</summary>

Precisas de internet, de pelo menos 25 GB livres e de Python 3.10 ou mais recente. Em Ubuntu ou Debian, corre `sudo apt update` e depois `sudo apt install git curl python3 e2fsprogs mtools 7zip`. Num Mac com Git e Homebrew, corre `brew install python e2fsprogs mtools sevenzip`. No Windows, podes usar o Ubuntu no WSL. [Como instalar o WSL](https://learn.microsoft.com/en-us/windows/wsl/install)

```sh
git clone https://github.com/V1CT0R-06/RetroPiGameRoom-SD-Setup.git
cd RetroPiGameRoom-SD-Setup
```

</details>

Podes incluir jogos antes de preparar a imagem. Copia as ROMs para as pastas da consola em `roms/`, marca os jogos em `config/games.json` e confirma os nomes em `files`. Para títulos fora da lista, ativa `include_unlisted` em `config/library.json`. Coloca as BIOS necessárias em `bios/`.

Corre o comando da tabela. No fim, o terminal mostra o ficheiro `.img` na pasta `cache/master/`. Se usares WSL, abre essa pasta com `cd cache/master && explorer.exe .` e copia a imagem para o Windows.

## 2. Gravar o cartão

Usa um leitor de cartões e um microSD de pelo menos 16 GB. Confirma a capacidade mínima apresentada pelo script se incluíres muitos jogos. Para um Compute Module com eMMC, usa o modo USB do Imager. [Gravar num Compute Module](https://www.raspberrypi.com/documentation/computers/imager.html#write-to-a-compute-module-or-usb-boot-device-rpiboot)

1. Abre o Raspberry Pi Imager e escolhe o modelo do teu Pi. [Descarregar o Raspberry Pi Imager](https://www.raspberrypi.com/software/)
2. Em **OS**, escolhe **Use custom** e abre o ficheiro da imagem.
3. Insere o microSD e escolhe-o em **Storage** pelo nome e pela capacidade. Em caso de dúvida, retira-o e volta a inseri-lo para veres qual aparece na lista.
4. Confirma o cartão e carrega em **Write**. **A gravação apaga tudo no cartão.** Espera pela verificação e ejeta o cartão.

## 3. Configurar o Pi

1. Insere o cartão no Pi, liga o ecrã e um comando USB e liga a alimentação. Espera até aparecer o menu do Batocera.
2. Se precisares de configurar os botões, carrega em **Start** e abre **Controller & Bluetooth Settings → Controller Mapping**. [Configurar um comando](https://wiki.batocera.org/configure_a_controller?do=)
3. Para adicionar jogos aos perfis `pi1`, `pi2`, `pi4` ou `pi5` depois de arrancar, liga o Pi e o computador à mesma rede. Vê o IP do Pi em **Network Settings**. No computador, abre `\\IP_DO_PI\share` no Windows ou `smb://IP_DO_PI/share` no Mac ou Linux. [Aceder à pasta partilhada do Batocera](https://wiki.batocera.org/network_issues#i_can_t_access_the_batocera_network_share_to_add_my_roms)
4. Copia as ROMs para a pasta da consola dentro de `roms` e as BIOS necessárias para `bios`. No Pi, abre **Game Settings → Update Gamelists** e escolhe um jogo. Para o perfil original `pi3`, inclui os jogos ao preparar a imagem. [Adicionar jogos e BIOS](https://www.wiki.batocera.org/add_games_bios)
