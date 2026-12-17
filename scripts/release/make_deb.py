"""Constroi um .deb sem dependencias externas (ar + tar.gz padroes).

Uso (no CI Linux, apos o build PyInstaller):
  python scripts/release/make_deb.py DIST_DIR VERSAO SAIDA.deb [x86_64|aarch64]

Estrutura: debian-binary, control.tar.gz (control+md5sums), data.tar.gz.

Preserva o bit de execucao do binario principal, instala o aplicativo em
/opt/korvetlia-suite e cria o launcher /usr/bin/KorvetliaSuite (usado pelo
KorvetliaSuite.desktop)."""

import hashlib
import io
import stat
import sys
import tarfile
from dataclasses import dataclass
from pathlib import Path

APP_DIR = "/opt/korvetlia-suite"
LAUNCHER = "KorvetliaSuite"


@dataclass
class Entry:
    data: bytes | None = None
    mode: int = 0o644
    linkname: str | None = None


def _ar_entry(name: str, data: bytes) -> bytes:
    header = f"{name:<16}{0:<12}{0:<6}{0:<6}{0o100644:<8}{len(data):<10}`\n".encode()
    assert len(header) == 60, len(header)
    pad = b"\n" if len(data) % 2 else b""
    return header + data + pad


def _tar(entries: dict[str, Entry]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        for name, entry in sorted(entries.items()):
            info = tarfile.TarInfo(name)
            info.mtime = 0
            info.mode = entry.mode
            if entry.linkname is not None:
                info.type = tarfile.SYMTYPE
                info.linkname = entry.linkname
                info.size = 0
                tf.addfile(info)
            else:
                data = entry.data or b""
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


DEB_ARCH = {"x86_64": "amd64", "amd64": "amd64", "aarch64": "arm64", "arm64": "arm64"}


def _arch_mode(path: Path) -> int:
    """Modo do arquivo sem bits de escrita de grupo/outros."""
    mode = stat.S_IMODE(path.stat().st_mode)
    return mode & 0o755


def build(dist_dir: Path, version: str, out: Path, arch: str = "x86_64") -> Path:
    deb_arch = DEB_ARCH.get(arch, arch)
    files: dict[str, Entry] = {}
    for p in sorted(dist_dir.rglob("*")):
        if p.is_file():
            rel = "./opt/korvetlia-suite/" + p.relative_to(dist_dir).as_posix()
            files[rel] = Entry(data=p.read_bytes(), mode=_arch_mode(p))
    desktop = Path("packaging/linux/KorvetliaSuite.desktop")
    icon = Path("packaging/icon.png")
    if desktop.exists():
        files["./usr/share/applications/KorvetliaSuite.desktop"] = Entry(
            data=desktop.read_bytes(), mode=0o644
        )
    if icon.exists():
        files["./usr/share/icons/hicolor/512x512/apps/korvetlia-suite.png"] = Entry(
            data=icon.read_bytes(), mode=0o644
        )
    # O .desktop chama "KorvetliaSuite": garante o launcher em /usr/bin.
    files[f"./usr/bin/{LAUNCHER}"] = Entry(
        mode=0o777, linkname=f"{APP_DIR}/{LAUNCHER}"
    )
    control = (
        "Package: korvetlia-suite\n"
        f"Version: {version}\n"
        "Section: utils\n"
        "Priority: optional\n"
        f"Architecture: {deb_arch}\n"
        "Maintainer: Korvetlia Suite\n"
        "Depends: libgl1, libegl1, libx11-6, libasound2t64 | libasound2\n"
        "Description: Korvetlia Suite — gestao empresarial offline (CRM+ERP)\n"
        " Aplicativo proprietario Python/Kivy com planilha universal ODS/XLSX.\n"
    ).encode()
    md5s = "".join(
        f"{hashlib.md5(entry.data, usedforsecurity=False).hexdigest()}  {name}\n"
        for name, entry in sorted(files.items())
        if entry.data is not None
    ).encode()
    control_tar = _tar({
        "./control": Entry(data=control, mode=0o644),
        "./md5sums": Entry(data=md5s, mode=0o644),
    })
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
