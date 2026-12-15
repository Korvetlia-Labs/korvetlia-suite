"""Pacotes por arquitetura: DEB x86_64/arm64 com Architecture correta."""

import io
import tarfile
from pathlib import Path

from scripts.release.make_deb import build


def _control_of(deb: Path) -> str:
    data = deb.read_bytes()
    assert data.startswith(b"!<arch>\n")
    # segundo membro: control.tar.gz — extrai via parsing simples do ar
    off = 8
    members = {}
    while off + 60 <= len(data):
        name = data[off:off + 16].decode().strip()
        size = int(data[off + 48:off + 58].decode().strip())
        members[name] = data[off + 60:off + 60 + size]
        off += 60 + size + (size % 2)
    with tarfile.open(fileobj=io.BytesIO(members["control.tar.gz"])) as tf:
        return tf.extractfile("./control").read().decode()


def test_deb_architectures(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    dist = tmp_path / "dist" / "KorvetliaSuite"
    dist.mkdir(parents=True)
    (dist / "KorvetliaSuite").write_bytes(b"fake-binary")
    (tmp_path / "packaging" / "linux").mkdir(parents=True)
    (tmp_path / "packaging" / "linux" / "KorvetliaSuite.desktop").write_text("[Desktop Entry]\n")
    (tmp_path / "packaging").mkdir(exist_ok=True)
    (tmp_path / "packaging" / "icon.png").write_bytes(b"png")

    deb64 = build(dist, "0.1.0", tmp_path / "x.deb", "x86_64")
    assert "Architecture: amd64" in _control_of(deb64)
    debarm = build(dist, "0.1.0", tmp_path / "a.deb", "aarch64")
    assert "Architecture: arm64" in _control_of(debarm)
