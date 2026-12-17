# Hook adicional do PyInstaller, usado SOMENTE no build Windows ARM64.
#
# O hook oficial do Kivy (_find_gst_binaries) procura "libgst*" no
# GST_PLUGIN_PATH. No GStreamer oficial para Windows os plugins chamam-se
# "gst*.dll" (sem o prefixo "lib"), entao nada era coletado. Aqui coletamos
# as DLLs de plugin curadas pelo setup_arm64.ps1 e suas dependencias.
import glob
import os

from PyInstaller.depend.bindepend import get_imports

_plugin_dirs = os.environ.get("GST_PLUGIN_PATH", "")
_plugins = []
for _dir in _plugin_dirs.split(os.pathsep):
    if _dir:
        _plugins.extend(sorted(glob.glob(os.path.join(_dir, "*.dll"))))

_libs = set()
for _plugin in _plugins:
    for _name, _path in get_imports(_plugin):
        if _path:  # imports nao resolvidos vem com path None
            _libs.add(_path)

binaries = [(p, "gst-plugins") for p in _plugins]
binaries += [(p, ".") for p in sorted(_libs)]
