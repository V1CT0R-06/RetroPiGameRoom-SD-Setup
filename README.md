# RetroPiGameRoom SD Setup

Build and flash the Batocera 43.1 setup used for the GLUA RetroPiGameRoom on Raspberry Pi 3B+.

## Requirements

- Raspberry Pi 3B+, power supply, HDMI display and USB controller.
- A 16 GB or larger microSD card and a reader that macOS sees as removable.
- A Mac (Intel or Apple Silicon) with an administrator account, Git, Homebrew, internet access and at least 25 GB of free space for the base image. Allow more space for games.
- Python 3.10 or later, `curl`, `e2fsprogs`, `mtools` and 7-Zip. Install the Homebrew packages with `brew install python e2fsprogs mtools sevenzip`.

## Download

```sh
git clone https://github.com/V1CT0R-06/RetroPiGameRoom-SD-Setup.git
cd RetroPiGameRoom-SD-Setup
```

## Flash the microSD card

1. Add your games as described below, then run `./prepare.sh`. Check the image size and minimum card capacity in `build/READINESS.txt`.
2. Insert the card and run `./flash.sh --dry-run` to list eligible disks.
3. Run `./flash.sh` and enter the card's disk ID. Check the name and size, then type the confirmation shown (for example, `APAGAR disk4`). This erases the entire card. Wait for verification and eject to finish.

Use `./flash.sh --fill-card` in step 3 to use the card's extra space. This needs more than three times the card's capacity in free space on the Mac.

## Boot and play

Insert the card in the Pi, connect HDMI and a USB controller, then power it on. Choose a system and a game in Batocera. If needed, use **Controller & Bluetooth Settings** to map the controller. Press **Hotkey + Start** to return to the menu. The supplied profiles use **Select** as the hotkey when a Select button is available.

## Add games

Copy ROMs you can legally use into the matching folders in `roms/`. In `config/games.json`, set `selected` to `true` for the games you want and match any filenames in their `files` lists. For unlisted titles, set `include_unlisted` to `true` in `config/library.json`.

For PlayStation games, put a BIOS dump listed in `config/bios.json` in `bios/` and keep any `.cue` files with their tracks. For arcade games, put compatible FBNeo ZIPs in `roms/arcade/` and add their filenames to `validated_files` in `config/arcade.json`.

Run `./prepare.sh` again after changing the library. Check `build/LIBRARY.md` to see which games will be included. Back up your saves before reflashing a card you have used.
