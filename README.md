# RetroPiGameRoom SD Setup

Configuração Batocera 43.1 do RetroPiGameRoom para Raspberry Pi 3B+.

## Gravar o cartão no Windows ou Linux

Precisas de um cartão microSD de 16 GB ou mais, de um leitor de cartões e do ficheiro `glua-arcade-pi3bplus.img`. Se ainda não tens a imagem, vê como a preparar abaixo.

1. Instala e abre o Raspberry Pi Imager. [Descarregar](https://www.raspberrypi.com/software/)
2. Escolhe **Raspberry Pi 3**. Na lista de sistemas, escolhe **Use custom** e abre o ficheiro `.img`.
3. Insere o microSD. Em **Storage**, escolhe o cartão pelo nome e pela capacidade. Se tiveres dúvidas, retira o cartão e volta a inseri-lo para veres qual aparece na lista.
4. Carrega em **Next**, revê o cartão escolhido e carrega em **Write**. **Isto apaga tudo no cartão.** Espera que a gravação e a verificação terminem antes de ejetar o cartão.

Coloca o cartão no Raspberry Pi, liga o ecrã e o comando e liga a alimentação.

## Preparar a imagem

Precisas de internet e de pelo menos 25 GB livres. Podes preparar a imagem em macOS, Linux ou Ubuntu no WSL. [Instalar o WSL no Windows](https://learn.microsoft.com/en-us/windows/wsl/install)

- Em Ubuntu ou Debian, corre `sudo apt update` e depois `sudo apt install git curl python3 e2fsprogs mtools 7zip`.
- Num Mac com Git e Homebrew, corre `brew install python e2fsprogs mtools sevenzip`.

```sh
git clone https://github.com/V1CT0R-06/RetroPiGameRoom-SD-Setup.git
cd RetroPiGameRoom-SD-Setup
```

Para adicionar jogos, põe as tuas ROMs nas pastas da consola em `roms/`. Em `config/games.json`, marca os jogos com `"selected": true` e usa os nomes indicados em `files`. Para jogos fora da lista, usa `"include_unlisted": true` em `config/library.json`. Para PlayStation, põe uma BIOS indicada em `config/bios.json` na pasta `bios/`. Para arcade, põe os ZIPs FBNeo em `roms/arcade/` e indica os nomes em `validated_files` no `config/arcade.json`.

Corre `./prepare.sh` com Python 3.10 ou mais recente. A imagem fica em `cache/master/glua-arcade-pi3bplus.img`. Se usares o WSL, abre a pasta da imagem no Explorador com `cd cache/master && explorer.exe .`. Usa o `.img` no Raspberry Pi Imager. O `./flash.sh` do projeto só funciona em macOS.
