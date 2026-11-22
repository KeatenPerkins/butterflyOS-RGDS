import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT/'overlay/projects/ROCKNIX/packages/misc/butterflyos-apps'
spec=importlib.util.spec_from_file_location('check_optional',ROOT/'tools/check_optional_tools.py')
a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)

class OptionalToolsTests(unittest.TestCase):
    def test_package_installs_manager_without_preinstalled_apps(self):
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary)
            subprocess.run(['bash','-c','. "$PKG_DIR/package.mk"; makeinstall_target'],
                           env=dict(os.environ,PKG_DIR=str(PACKAGE),INSTALL=str(root)),check=True)
            a.check(root)
            self.assertTrue((root/'usr/lib/systemd/system/butterflyos-bdex-web.service').is_file())
            for app in ['Blink','Bdex','Bslap']:
                self.assertTrue((root/'usr/share/butterflyos/apps/icons'/(app.lower()+'.png')).is_file())
                path=root/'usr/config/modules'/(app+'.sh')
                path.touch()
                with self.assertRaises(ValueError):a.check(root)
                path.unlink()
            binary=root/'usr/bin/butterflyos-bslap.py';binary.touch()
            with self.assertRaises(ValueError):a.check(root)

    def test_default_module_metadata_has_no_pokemon_tools(self):
        text=(ROOT/'source/rocknix/projects/ROCKNIX/packages/misc/modules/sources/gamelist.xml').read_text()
        for name in ['Blink.sh','Bdex.sh','Bslap.sh']:
            self.assertNotIn(name,text)
        for package in [PACKAGE,ROOT/'overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos']:
            dependencies=next(line for line in (package/'package.mk').read_text().splitlines() if line.startswith('PKG_DEPENDS_TARGET='))
            self.assertNotIn('butterflyos-pokemon',dependencies)
            self.assertNotIn('bslap-backend',dependencies)

if __name__=='__main__':unittest.main()
