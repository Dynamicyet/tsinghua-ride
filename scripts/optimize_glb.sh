#!/bin/bash
# GLB 焊接 + meshopt 压缩（位置/法线量化，米制 UV 保持浮点）：data/cache/glb → assets/hero
cd "$(dirname "$0")/.."; for f in ${@:-data/cache/glb/*.glb}; do n=$(basename $f); [ assets/hero/$n -nt $f ] && continue; npx gltf-transform weld $f /tmp/w_$n >/dev/null && npx gltf-transform reorder /tmp/w_$n assets/hero/$n >/dev/null 2>&1 || cp /tmp/w_$n assets/hero/$n; rm -f /tmp/w_$n; du -k assets/hero/$n; done
