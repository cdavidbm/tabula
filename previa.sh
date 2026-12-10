#!/usr/bin/env bash
# Vista previa de la rama actual en la web pública, en https://cdavidbm.github.io/tabula/previa/, sin tocar la página
# principal: pone arte/ (tal como está en el último commit) en una carpeta previa/ encima de lo ya publicado. La próxima
# publicación normal (publicar.sh, que sube solo arte/) la borra sola. Uso: bash arte/previa.sh (después de hacer commit).
set -euo pipefail
PUBLICO=git@github.com:cdavidbm/tabula.git
QUIEN=cdavidbm
CORREO=cdavidbm@users.noreply.github.com
cd "$(dirname "$0")"
[ -z "$(git status --porcelain -- .)" ] || { echo "arte/ tiene cambios sin commit: haz commit antes de publicar" >&2; exit 1; }
arte=$(git rev-parse HEAD:./)
cd "$(git rev-parse --show-toplevel)"
git fetch -q "$PUBLICO" +main:refs/publica/main
export GIT_INDEX_FILE=$(mktemp)
trap 'rm -f "$GIT_INDEX_FILE"' EXIT
git read-tree refs/publica/main                                            # lo publicado,
git ls-files -z -- previa | xargs -0 -r git update-index --force-remove    # sin la vista previa anterior,
git read-tree --prefix=previa/ "$arte"                                     # más arte/ de esta rama en previa/
arbol=$(git write-tree)
[ "$arbol" != "$(git rev-parse 'refs/publica/main^{tree}')" ] || { echo "Nada que publicar: ya está al día."; exit 0; }
commit=$(TZ=UTC GIT_AUTHOR_NAME=$QUIEN GIT_AUTHOR_EMAIL=$CORREO GIT_COMMITTER_NAME=$QUIEN GIT_COMMITTER_EMAIL=$CORREO \
  git commit-tree "$arbol" -p refs/publica/main -m "Tabula Nominum, vista previa, $(date -u +%F)")
git push -q "$PUBLICO" "$commit:refs/heads/main"
git update-ref refs/publica/main "$commit"
echo "Vista previa: https://cdavidbm.github.io/tabula/previa/nombres.html"
