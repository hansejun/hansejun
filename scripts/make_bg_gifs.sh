#!/usr/bin/env bash
# 두 번째 줄 카드 배경으로 쓸 GIF를 Pexels 영상에서 만든다. (ffmpeg 필요)
# 출처 (Pexels 라이선스: 무료 사용·수정 가능)
#   about.gif  ← https://www.pexels.com/video/28561594/  (Chandresh Uike)
#   focus.gif  ← https://www.pexels.com/video/34768973/  (Nicola Narracci)
#   lately.gif ← https://www.pexels.com/video/29471049/  (Chandresh Uike)
# 사용법: bash scripts/make_bg_gifs.sh  (저장소 루트에서 실행)
set -euo pipefail

OUT="assets/bg"
TMP="$(mktemp -d)"
mkdir -p "$OUT"

curl -sL -o "$TMP/about.mp4"  https://videos.pexels.com/video-files/28561594/12421537_640_360_30fps.mp4
curl -sL -o "$TMP/focus.mp4"  https://videos.pexels.com/video-files/34768973/14740597_640_360_30fps.mp4
curl -sL -o "$TMP/lately.mp4" https://videos.pexels.com/video-files/29471049/12686159_640_360_30fps.mp4

# make <이름> <시작초> <자를높이> <출력크기> <틴트 r g b>
# 흑백으로 바꾼 뒤 팔레트 색으로 물들이고, 앞뒤로 재생(핑퐁)해 끊김 없이 반복되게 한다.
make() {
  local name=$1 start=$2 cropH=$3 size=$4 r=$5 g=$6 b=$7 bright=${8:--0.04} contrast=${9:-1.15}
  ffmpeg -loglevel error -y -ss "$start" -t 2.5 -i "$TMP/$name.mp4" -filter_complex "\
    fps=10,crop=640:${cropH},scale=${size}:flags=lanczos,\
    hue=s=0,eq=contrast=${contrast}:brightness=${bright},\
    colorchannelmixer=rr=${r}:rg=0:rb=0:gr=0:gg=${g}:gb=0:br=0:bg=0:bb=${b},\
    split[f][r];[r]reverse[rv];[f][rv]concat=n=2:v=1,\
    split[a][p];[p]palettegen=max_colors=32:stats_mode=full[pal];[a][pal]paletteuse=dither=bayer:bayer_scale=4" \
    -loop 0 "$OUT/$name.gif"
}

make about  4 308 360:174 0.86 0.58 0.66   # 와인빛
make focus  2 275 200:86  0.64 0.58 0.92   # 바이올렛
make lately 6 275 240:103 0.60 0.62 0.94 0.10 1.6   # 푸른 바이올렛 (원본이 어두워 밝게 보정)

rm -rf "$TMP"
ls -la "$OUT"
