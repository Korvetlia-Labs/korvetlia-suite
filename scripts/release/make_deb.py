"""Constroi um .deb sem dependencias externas (ar + tar.gz padres).

Uso (no CI Linux, apos o build PyInstaller):
  python scripts/release/make_deb.py DIST_DIR VERSAO SAIDA.deb
Estrutura: debian-binary, control.tar.gz (control+md5sums), data.tar.gz.
"""

import hashlib
import io
import sys
import tarfile
from pathlib import Path


def _ar_entry(name: str, data: bytes) -> bytes:
    header = f"{name:<16}{0:<12}{0:<6}{0:<6}{0o100644:<8}{len(data):<10}`\n".encode()
    assert len(header) == 60, len(header)
    pad = b"\n" if len(data) % 2 else b""
    return header + data + pad


def _tar(entries: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for name, data in sorted(entries.items()):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mtime = 0
            info.mode = 0o644
            tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


DEB_ARCH = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}


def build(dist_dir: Path, version: str, out: Path, arch: str = "x86_64") -> Path:
    deb_arch = DEB_ARCH.get(arch, arch)
    files: dict[str, bytes] = {}
    for p in sorted(dist_dir.rglob("*")):
        if p.is_file():
            rel = "./opt/korvetlia-suite/" + p.relative_to(dist_dir).as_posix()
            files[rel] = p.read_bytes()
    desktop = Path("packaging/linux/KorvetliaSuite.desktop")
    icon = Path("packaging/icon.png")
    if desktop.exists():
        files["./usr/share/applications/KorvetliaSuite.desktop"] = desktop.read_bytes()
    if icon.exists():
        files["./usr/share/icons/hicolor/512x512/apps/korvetlia-suite.png"] = icon.read_bytes()
    control = (
        "Package: korvetlia-suite\n"
        f"Version: {version}\n"
        "Section: utils\n"
        "Priority: optional\n"
        f"Architecture: {deb_arch}\n"
        "Maintainer: Korvetlia Suite\n"
        "Depends: libgl1, libegl1, libx11-6\n"
        "Description: Korvetlia Suite — gestao empresarial offline (CRM+ERP)\n"
        " Aplicativo proprietario Python/Kivy com planilha universal ODS/XLSX.\n"
    ).encode()
    md5s = "".join(
        f"{hashlib.md5(data).hexdigest()}  {name}\n" for name, data in sorted(files.items())
    ).encode()
    control_tar = _tar({"./control": control, "./md5sums": md5s})
    data_tar = _tar(files)
    out.parent.mkdir(parents=True, exist_ok=True)
    blob = (b"!<arch>\n"
            + _ar_entry("debian-binary", b"2.0\n")
            + _ar_entry("control.tar.gz", control_tar)
            + _ar_entry("data.tar.gz", data_tar))
    out.write_bytes(blob)
    return out


def main():
    if len(sys.argv) not in (4, 5):
        print("uso: make_deb.py DIST_DIR VERSAO SAIDA.deb [x86_64|aarch64]",
              file=sys.stderr)
        return 2
    arch = sys.argv[4] if len(sys.argv) == 5 else "x86_64"
    out = build(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), arch)
    print(f"DEB: {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
