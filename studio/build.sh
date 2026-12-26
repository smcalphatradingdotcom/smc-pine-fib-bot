# build.sh ep01 : makes ep01.js + ep01.html
cd "$(dirname "$0")"; cat core_a.js core_t.js core_b.js $1.scene.js core_c.js > $1.js; sed "s/EPJS/$1.js/" base.html > $1.html
