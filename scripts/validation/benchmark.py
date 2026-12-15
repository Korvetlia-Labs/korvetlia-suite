"""Benchmark reproduzivel (secao 22): tempos de insercao/consulta/dashboard.

Uso: python scripts/validation/benchmark.py [n_registros]
Os resultados dependem da maquina: registre ambiente+metodo ao compartilhar.
Nenhum numero eh inventado — mede o banco local temporario.
"""

import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from app.application.services import KorvetliaService  # noqa: E402
from app.infrastructure.database import Database  # noqa: E402


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    tmp = Path(tempfile.mkdtemp()) / "bench.db"
    db = Database(tmp)
    svc = KorvetliaService(db)

    t0 = time.perf_counter()
    for i in range(n):
        db.insert("CLIENTES", {"nome": f"Cliente Bench {i:05d}", "tipo_pessoa": "FISICA"})
    t_insert = time.perf_counter() - t0

    t0 = time.perf_counter()
    db.list("CLIENTES", limit=200)
    t_list = time.perf_counter() - t0

    t0 = time.perf_counter()
    dash = svc.dashboard()
    t_dash = time.perf_counter() - t0

    print(f"benchmark n={n} banco={tmp}")
    print(f"  inserir {n} clientes: {t_insert:.3f}s ({t_insert / n * 1000:.2f} ms/reg)")
    print(f"  listar pagina 200:    {t_list * 1000:.1f} ms")
    print(f"  dashboard completo:   {t_dash * 1000:.1f} ms (clientes={dash['clientes_total']})")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
