"""Links de código da documentação.

python scripts/permalinks.py verificar
    Confere se todo link com #Lx-Ly em docs/ e adrs/ aponta para um arquivo e
    linhas que existem.

python scripts/permalinks.py fixar https://github.com/ORG/REPO/blob/COMMIT [--escrever]
    Troca os links relativos com #Lx-Ly pelos links permanentes do GitHub (com o
    hash do commit). Sem --escrever, só mostra o que mudaria (simulação).
    Rode no main, depois dos merges, com o hash do commit atual.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTAS = ["docs", "adrs"]
# Só links com âncora de linha (#Lx ou #Lx-Ly): são as citações de código.
LINK = re.compile(r"\]\((\.\.?/[^)\s#]+)(#L(\d+)(?:-L(\d+))?)\)")


def arquivos_md():
    for pasta in PASTAS:
        yield from (RAIZ / pasta).rglob("*.md")


def verificar():
    problemas = 0
    for md in arquivos_md():
        for rel, _anc, ini, fim in LINK.findall(md.read_text(encoding="utf-8")):
            destino = (md.parent / rel).resolve()
            if not destino.is_file():
                print(f"[falta arquivo] {md.relative_to(RAIZ)} -> {rel}")
                problemas += 1
                continue
            total = len(destino.read_text(encoding="utf-8").splitlines())
            if not 1 <= int(ini) <= int(fim or ini) <= total:
                print(f"[linha fora] {md.relative_to(RAIZ)} -> {rel}{_anc} ({total} linhas)")
                problemas += 1
    print("links ok" if not problemas else f"{problemas} link(s) com problema")
    return problemas


def fixar(base_url, escrever):
    base_url = base_url.rstrip("/")
    mudancas = 0
    for md in arquivos_md():
        texto = md.read_text(encoding="utf-8")

        def troca(m, pasta=md.parent):
            nonlocal mudancas
            rel, anc = m.group(1), m.group(2)
            repo_rel = (pasta / rel).resolve().relative_to(RAIZ).as_posix()
            mudancas += 1
            return f"]({base_url}/{repo_rel}{anc})"

        novo = LINK.sub(troca, texto)
        if novo != texto:
            if escrever:
                md.write_text(novo, encoding="utf-8")
            else:
                print(f"[mudaria] {md.relative_to(RAIZ)}")
    print(f"{mudancas} link(s) {'reescritos' if escrever else 'seriam reescritos'}")


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "verificar":
        sys.exit(1 if verificar() else 0)
    if len(sys.argv) >= 3 and sys.argv[1] == "fixar":
        fixar(sys.argv[2], "--escrever" in sys.argv)
        return
    print(__doc__)
    sys.exit(2)


if __name__ == "__main__":
    main()
