# Optional one-time media preparation for new approved projects. Commit the
# resulting WebP previews. The standard site build does not need ImageMagick.
set -eu
mkdir -p public/previews
node -e 'for(const p of require("./src/permissions.json").projects) {
  if(!p.cleared) continue;
  for(const image of p.photos) console.log(p.kind,image.file)
}' | while read -r kind path; do
  case "$path" in projects/*) ;; *) exit 1 ;; esac
  case "$kind" in
    pair) size=320 ;;
    *) size=540 ;;
  esac
  name=$(basename "$path")
  convert "public/$path" -thumbnail "${size}x>" -strip -define webp:method=6 -quality 66 "public/previews/${name%.*}.webp"
done
