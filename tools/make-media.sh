#!/usr/bin/env bash
# Makes every video, poster and picture in media/ from the Vishwakarma projects on this laptop.
#   media/video/*.mp4   H.264, no sound, +faststart (plays while it loads); a .webp poster of its first frame beside it
#   media/stills/*.webp  screenshots and cards from the projects' READMEs
#   media/mascots/*.webp the family's mascots (the stickers from Cloudinary, the rest from the repos)
# Real output only: the projects' own README pictures, clips that already went live on the owner's channels,
# and Tulika's Phase 0 film. One ffmpeg job at a time (the laptop has 14 GB); it stops when under 1.2 GB is free.
# Needs: ffmpeg 7, curl. Run from anywhere: tools/make-media.sh
set -euo pipefail
cd "$(dirname "$0")/.."
VK="$(cd .. && pwd)"                      # ~/Desktop/Vishwakarma, where the projects live
mkdir -p media/video media/stills media/mascots

room() {                                  # wait for memory, never start a job under 1.2 GB free
  local free; free=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
  if (( free < 1200 )); then echo "only ${free} MB of memory free: stopping" >&2; exit 1; fi
}
ff() { room; ffmpeg -loglevel error -nostdin -y "$@"; }

# A GIF from a README → MP4 + poster. Keeps its size (800 px wide) and its frame rate.
# The poster is the first frame, or the frame at <poster second> when one is given: for EditKaro's before-and-after
# GIFs, the moment the edit side shows its effect best (the B-roll, the graphics, the photos), not his plain face;
# for ClipKaro's live clipping, the moment the posted clip appears.
gif() {   # gif <source.gif> <name> [poster second]
  ff -i "$1" -an -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p -movflags +faststart \
     -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=lanczos" "media/video/$2.mp4"
  poster "$2" "${3:-0}"
}
poster() { # poster <name> <second>
  ff -ss "$2" -i "media/video/$1.mp4" -frames:v 1 -c:v libwebp -quality 82 "media/video/$1.webp"
}

# A posted clip → a short 720×1280 piece in high quality. Each one starts on a b-roll picture, never on the owner's
# face, so its poster (the first frame) is a good picture (his word, 18 Dec 2026).
clip() {  # clip <source.mp4> <name> <start second> <seconds>
  ff -ss "$3" -t "$4" -i "$1" -an -c:v libx264 -preset slow -crf 20 -profile:v high -pix_fmt yuv420p -movflags +faststart \
     -vf "scale=720:1280:flags=lanczos,fps=30" "media/video/$2.mp4"
  ff -i "media/video/$2.mp4" -frames:v 1 -c:v libwebp -quality 86 "media/video/$2.webp"
}

# A picture → WebP, at most <width> px wide (pictures are shown at about half that on a big screen).
still() { # still <source> <name> <max width>
  ff -i "$1" -vf "scale='min($3,iw)':-2:flags=lanczos,format=bgra" -c:v libwebp -quality 84 "media/stills/$2.webp"
}

echo "videos from the READMEs"
# live-clipping: its first frame is a half-empty panel ("The next clip is on its way"), so its poster is second 8,
# where the posted clip shows beside the stream.
for g in hook-first:0 two-people:0 deep-clip:0 live-clipping:8 gameplay:0 gameplay-friends:0 compilation:0; do
  gif "$VK/ClipKaro/docs/media/${g%%:*}.gif" "clipkaro-${g%%:*}" "${g##*:}"; done
for g in hero:0.95 clean-cut:3.47 broll:6.70 cold-open:6.19 graphics:5.07 words-behind:2.23 blur:0 gestures:1.91 photo-pile:5.18; do
  gif "$VK/EditKaro/docs/media/${g%%:*}.gif" "editkaro-${g%%:*}" "${g##*:}"; done
gif "$VK/Vidur/docs/images/hero.gif" "vidur-posts"
for g in conference route focus; do gif "$VK/DesignKaro/docs/images/$g.gif" "designkaro-$g"; done

echo "clips that went live on YouTube (the owner's own channel)"
OUT="$VK/ClipKaro/output"
clip "$OUT/gods-ko-kisne-banaya-origin-of-gods-in-m-7GKXC-w3rws/edited/02-bhagwan-ko-kisne-banaya.mp4" clip-gods 39 7          # comic-book gods, the Eternals, clouds
clip "$OUT/shinchan-ka-future-kya-hai-shinchan-adul-Sd2cab4yr_o/edited/01-bada-hokar-shinchan-superhero-banta-hai.mp4" clip-shinchan 30 7  # the glowing city, then the flying hero
clip "$OUT/mutants-inhumans-mai-kya-fark-hai-aur-ye-Z7tyM5pm7wM/edited/01-celestials-hi-asli-bhagwan-hain.mp4" clip-cosmos 7 7               # Earth from space, the Celestials

echo "Tulika AI's Phase 0 film (made by code alone)"
ff -i "$VK/TulikaAI/phase0/results/engine-hyperframes.mp4" -an -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p \
   -movflags +faststart -vf "scale=1280:720:flags=lanczos" media/video/tulika-map-film.mp4
ff -ss 20 -i media/video/tulika-map-film.mp4 -frames:v 1 -c:v libwebp -quality 82 media/video/tulika-map-film.webp

echo "stills from the READMEs"
for s in chat-day.jpg chat-tap.jpg card-instagram.jpg card-linkedin.png post-framed.jpg post-split.jpg how-it-works.png; do
  still "$VK/Vidur/docs/images/$s" "vidur-${s%.*}" 1200; done
for s in storyboard.png critic.png how-it-works.png library.png resolve-broll.jpg resolve-face.jpg; do
  still "$VK/EditKaro/docs/media/$s" "editkaro-${s%.*}" 1400; done
for s in caption-looks captions-clear landscape; do still "$VK/ClipKaro/docs/media/$s.png" "clipkaro-$s" 1400; done
still "$VK/ClipKaro/docs/media/studio.png" postkaro-studio 1400      # PostKaro's Studio, shown in ClipKaro's README
# media/stills/postkaro-post.webp is a screenshot of the running PostKaro (its page for one video, #/post/<id>), taken
# on 18 Dec 2026 at 1440x900 and cropped to the page: PostKaro's README has no screenshots of its own. To take it
# again: PostKaro's memory note "screenshot-postkaro-ui" (the key stays out of every file and output).
for s in redesign-before redesign-after flask-before flask-after writer devtool; do
  still "$VK/DesignKaro/docs/images/$s.webp" "designkaro-$s" 1400; done
# Vidur's day in Telegram has three panels: the 7 AM advice starts the journey, the 9 AM report ends it.
crop() { # crop <source> <name> <x> <width>   (the whole height)
  ff -i "$1" -vf "crop=$4:ih:$3:0,format=bgra" -c:v libwebp -quality 88 "media/stills/$2.webp"
}
# The 7 AM and 9 AM reports, with the channel numbers blurred: the site shows no channel numbers (the brief)
cropblur() { # cropblur <source> <name> <x> <width> <blur x> <blur y> <blur w> <blur h>
  ff -i "$1" -filter_complex "[0]crop=$4:ih:$3:0,split[a][b];[b]crop=$7:$8:$5:$6,boxblur=9:3[c];[a][c]overlay=$5:$6,format=bgra" \
     -c:v libwebp -quality 88 "media/stills/$2.webp"
}
cropblur "$VK/Vidur/docs/images/chat-day.jpg" vidur-7am 0 500 24 166 330 476
cropblur "$VK/Vidur/docs/images/chat-day.jpg" vidur-9am 1000 500 14 110 300 532
# The LinkedIn post and its one tap: the first two of three panels (the third quotes a film caption with actors' names)
crop "$VK/Vidur/docs/images/chat-tap.jpg" vidur-linkedin-tap 0 1000

echo "mascots"
CL=https://res.cloudinary.com/amanupadhyay1211/image/upload/f_png,w_640
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
curl -fsS -o "$tmp/clipkaro.png"   "$CL/v1793979523/Cheerful_Bluebird_Filmstrip_Sticker_ugg1n5.png"
curl -fsS -o "$tmp/postkaro.png"   "$CL/v1794369701/png_style_sticker_illustration_no_background_tr_ihlxsr.png"
curl -fsS -o "$tmp/designkaro.png" "$CL/v1795801456/Creative_Blue_Bird_Designer_Sticker_1_lczjjq.png"
cp "$VK/EditKaro/docs/media/mascot.png" "$tmp/editkaro.png"
cp "$VK/Vidur/docs/images/vidur.png" "$tmp/vidur.png"
for m in clipkaro postkaro designkaro editkaro vidur; do
  ff -i "$tmp/$m.png" -vf "scale='min(480,iw)':-2:flags=lanczos,format=bgra" -c:v libwebp -quality 86 "media/mascots/$m.webp"
  # Home shows them at 36 to 104 px: 144 px for the small marks, 320 px for the family cards (sharp at 3x)
  for s in 144 320; do
    [ "$m" = vidur ] && [ "$s" = 320 ] && continue   # Vidur's own picture is 280 px: the card uses it as it is
    ff -i "$tmp/$m.png" -vf "scale=$s:-2:flags=lanczos,format=bgra" -c:v libwebp -quality 86 "media/mascots/$m-$s.webp"
  done
done

echo; du -sh media; ls -l media/video/*.mp4 | awk '{printf "%7.0f KB  %s\n", $5/1024, $9}'
