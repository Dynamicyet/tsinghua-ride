#!/usr/bin/env bash
# 下载校园范围的 OSM 原始数据。已有文件则跳过；加 --force 重新下载。
set -u
cd "$(dirname "$0")/.."; mkdir -p data/osm
OUT=data/osm/campus_raw.json
[ -s $OUT ] && [ "${1:-}" != "--force" ] && { echo "已存在 $OUT，跳过"; exit 0; }
Q='[out:json][timeout:50];(nwr(39.990,116.300,40.020,116.340););out body;>;out skel qt;'
for S in https://overpass.private.coffee https://overpass-api.de https://maps.mail.ru/osm/tools/overpass; do
  echo "尝试 $S"
  if curl -sS --fail --compressed -m 55 --data-urlencode "data=$Q" "$S/api/interpreter" -o $OUT.tmp && python3 -c "import json,sys;d=json.load(open(sys.argv[1]));assert len(d['elements'])>1000 and 'remark' not in d" $OUT.tmp; then
    mv $OUT.tmp $OUT; echo "$S  $(date -u +%FT%TZ)" > data/osm/SOURCE.txt; ls -la $OUT; exit 0; fi
done
echo "全部镜像失败"; exit 1
