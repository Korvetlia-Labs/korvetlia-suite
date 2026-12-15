"""Gera SBOM SPDX-JSON a partir dos metadados instalados (importlib.metadata).

Uso: python scripts/release/sbom.py [saida.json]
Nao requer dependencias extras nem rede.
"""

import json
import sys
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from app import __version__


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist" / "sbom.spdx.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    packages = []
    for dist in sorted(metadata.distributions(), key=lambda d: (d.metadata["Name"] or "").lower()):
        name = dist.metadata["Name"]
        packages.append({
            "name": name,
            "SPDXID": "SPDXRef-Package-" + name.lower().replace("_", "-").replace(" ", "-"),
            "versionInfo": dist.version,
            "downloadLocation": "NOASSERTION",
            "filesAnalyzed": False,
            "externalRefs": [{
                "referenceCategory": "PACKAGE-MANAGER",
                "referenceType": "purl",
                "referenceLocator": f"pkg:pypi/{name.lower()}@{dist.version}",
            }],
        })
    doc = {
        "spdxVersion": "SPDX-2.3",
        "dataLicense": "CC0-1.0",
        "SPDXID": "SPDXRef-DOCUMENT",
        "name": f"korvetlia-suite-{__version__}",
        "documentNamespace": f"https://korvetlia.local/sbom/{__version__}/{datetime.now(UTC).isoformat()}",
        "creationInfo": {
            "created": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "creators": ["Tool: korvetlia-suite scripts/release/sbom.py"],
        },
        "packages": packages,
        "hasExtractedLicensingInfos": [],
        "relationships": [{
            "spdxElementId": "SPDXRef-DOCUMENT",
            "relationshipType": "DESCRIBES",
            "relatedSpdxElement": "SPDXRef-Package-korvetlia-suite",
        }],
    }
    out.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"SBOM: {out} ({len(packages)} pacotes)")


if __name__ == "__main__":
    main()
