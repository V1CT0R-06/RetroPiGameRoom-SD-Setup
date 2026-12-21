import gzip
import hashlib
import json
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import images
import library
import master


class BoardImageTests(unittest.TestCase):
    def test_board_catalog_preserves_original_image(self):
        configs = {
            model: images.image_config(model, master.ROOT)
            for model in images.model_configs(master.ROOT)
        }
        self.assertEqual(
            {model: config['architecture'] for model, config in configs.items()},
            {'pi1': 'bcm2835', 'pi2': 'bcm2836', 'pi3': 'bcm2837',
             'pi4': 'bcm2711', 'pi5': 'bcm2712'},
        )
        self.assertEqual(configs['pi3']['version'], '43.1')
        for config in configs.values():
            self.assertIn(f"/{config['architecture']}/stable/{config['version']}/", config['url'])

    def test_build_and_verify_32_and_64_bit_images(self):
        tools = ('mformat', 'mcopy', 'mtype', 'mke2fs', 'e2fsck', 'debugfs', '7z', 'mksquashfs')
        try:
            for name in tools:
                master.tool(name)
        except ValueError as error:
            self.skipTest(str(error))

        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            shutil.copytree(master.ROOT/'config', root/'config')
            shutil.copytree(master.ROOT/'scripts', root/'scripts', ignore=shutil.ignore_patterns('__pycache__'))
            (root/'config/master.json').write_text(json.dumps({
                'userdata_min_mib': 256, 'userdata_free_mib': 256, 'autoresize': False,
            }))
            (root/'config/library.json').write_text('{"include_unlisted": true}')
            (root/'roms/snes').mkdir(parents=True)
            (root/'roms/snes/Test.sfc').write_bytes(b'Synthetic ROM fixture')
            for model in ('pi1', 'pi2', 'pi4', 'pi5'):
                with self.subTest(model=model):
                    config = images.image_config(model, root)
                    source = self.make_source(root, model, config)
                    images.download(config, source, verify_only=True)
                    with patch.object(master, 'ROOT', root), patch.object(library, 'ROOT', root):
                        with patch.object(sys, 'argv', ['master.py', '--model', model]):
                            master.main()
                        with patch.object(sys, 'argv', ['master.py', '--model', model, '--verify-only']):
                            master.main()
                        image = root/f'cache/master/retropigameroom-{model}.img'
                        boot, _ = master.partitions(image)
                        self.assertEqual(master.fat_read(image, boot['start'], 'boot/batocera.board').strip(), config['architecture'])
                        with self.assertRaisesRegex(ValueError, 'modelo escolhido'):
                            master.runtime(image, dict(config, architecture='invalid'), root/'mismatch', False)
                    build = root/f'build/{model}/shared'
                    settings = (build/'system/batocera.conf').read_text()
                    self.assertIn('global.video_threaded=1', settings)
                    self.assertNotIn('snes.core=snes9x_next', settings)
                    self.assertTrue((build/'roms/snes/Test.sfc').is_file())
                    controllers = (build/'system/configs/emulationstation/es_input.cfg').read_text()
                    self.assertIn('name="hotkey"', controllers)
                    menu = (build/'system/configs/emulationstation/es_settings.cfg').read_text()
                    self.assertIn('name="ParseGamelistOnly" value="false"', menu)

    def make_source(self, root, model, config):
        work = root/model
        squashfs = work/'rootfs'
        fixture = {
            'etc/init.d/S02resize': 'autoresize format-internal mkfs.ext4',
            'etc/init.d/S12populateshare': 'system/batocera.conf [ ! -e "${OUT}/${FILE}" ]',
            'etc/init.d/S08connman': 'Autoconnect=true wifi${X}.ssid',
            'usr/share/batocera/batocera.version': f'{config["version"]} 2000/01/01',
            'usr/share/batocera/datainit/system/batocera.conf': '# Synthetic configuration\n',
            'usr/share/emulationstation/es_systems.cfg': (
                '<systemList><system><name>snes</name><emulators><emulator name="libretro">'
                '<cores><core>snes9x</core></cores></emulator></emulators></system></systemList>'
            ),
            'usr/share/emulationstation/es_input.cfg': (
                '<inputList><inputConfig type="joystick"><input name="select" '
                'type="button" id="1" value="1"/></inputConfig></inputList>'
            ),
        }
        for name, value in fixture.items():
            file = squashfs/name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(value)
        files = work/'files'
        (files/'boot').mkdir(parents=True)
        mode = 'arm_64bit=1\n' if model in ('pi4', 'pi5') else ''
        (files/'config.txt').write_text(mode+'kernel=boot/linux\ninitramfs boot/initrd.lz4\n')
        (files/'cmdline.txt').write_text('dev=LABEL=BATOCERA\n')
        (files/'batocera-boot.conf').write_text('autoresize=true\n')
        (files/'boot/batocera.board').write_text(config['architecture']+'\n')
        for name in ('linux', 'initrd.lz4', 'rufomaculata'):
            (files/'boot'/name).write_text('Synthetic '+name)
        master.run([master.tool('mksquashfs'), squashfs, files/'boot/batocera',
                    '-processors', '1', '-noappend', '-quiet'])
        base = work/'base.img'
        header = bytearray(512)
        header[-2:] = b'\x55\xaa'
        struct.pack_into('<B3sB3sII', header, 446, 0, bytes(3), 0x0c, bytes(3), 2048, 64*2048)
        struct.pack_into('<B3sB3sII', header, 462, 0, bytes(3), 0x83, bytes(3), 65*2048, 4*2048)
        with base.open('wb') as stream:
            stream.write(header)
            stream.truncate(69*master.MIB)
        fat = f'{base}@@{master.MIB}'
        master.run([master.tool('mformat'), '-F', '-T', str(64*2048), '-v', 'BATOCERA', '-i', fat, '::'])
        master.run([master.tool('mcopy'), '-s', '-i', fat, *sorted(files.iterdir()), '::/'])
        archive = root/'cache/images'/config['url'].rsplit('/', 1)[1]
        archive.parent.mkdir(parents=True, exist_ok=True)
        with base.open('rb') as source, gzip.open(archive, 'wb', compresslevel=1) as destination:
            shutil.copyfileobj(source, destination)
        archive.with_suffix('.gz.md5').write_text(hashlib.md5(archive.read_bytes()).hexdigest()+'\n')
        return archive
