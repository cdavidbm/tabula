#!/usr/bin/env bash
# Publica la visualización en el repositorio público de GitHub Pages: solo esta carpeta, tal como está en el último commit,
# sin la historia del repositorio privado. Cada vez, un commit nuevo encima del anterior, firmado con la dirección noreply
# de GitHub y la hora en UTC. Uso: bash arte/publicar.sh (después de hacer commit de arte/).
set -euo pipefail
PUBLICO=git@github.com:cdavidbm/tabula.git
QUIEN=cdavidbm
CORREO=cdavidbm@users.noreply.github.com
cd "$(dirname "$0")"
[ -z "$(git status --porcelain -- .)" ] || { echo "arte/ tiene cambios sin commit: haz commit antes de publicar" >&2; exit 1; }
arbol=$(git rev-parse HEAD:./)

padre=()
if git fetch -q "$PUBLICO" +main:refs/publica/main 2>/dev/null; then
  [ "$(git rev-parse 'refs/publica/main^{tree}')" != "$arbol" ] || { echo "Nada que publicar: ya está al día."; exit 0; }
  padre=(-p refs/publica/main)
fi
# si el fetch falla por la red, el commit sale sin padre y el push (sin forzar) lo rechaza: no se pisa nada
commit=$(TZ=UTC GIT_AUTHOR_NAME=$QUIEN GIT_AUTHOR_EMAIL=$CORREO GIT_COMMITTER_NAME=$QUIEN GIT_COMMITTER_EMAIL=$CORREO \
  git commit-tree "$arbol" "${padre[@]}" -m "Tabula Nominum, $(date -u +%F)")
git push -q "$PUBLICO" "$commit:refs/heads/main"
git update-ref refs/publica/main "$commit"
echo "Publicado: https://cdavidbm.github.io/tabula/"
