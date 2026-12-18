# Makes the six tool pages of the Vishwakarma site from one template and the content below.
# Content comes from each tool's README and its page in Vishwakarma-HQ (public facts only).
# Run it after changing the header or footer in contact.html, or any tool's text here:
#   python3 tools/make-tool-pages.py
# It needs ffprobe (from ffmpeg) to read each picture's and video's size.
import functools, html, json, re, subprocess, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
GH = "https://github.com/allthingsaman"
HQ = GH + "/Vishwakarma-HQ/tree/main"
BASE = "https://allthingsaman.github.io/vishwakarma/"
SHARE_ALT = ("The Vishwakarma mark, a swan drawn with a compass, beside the name and the line: "
             "six AI tools that run a creator's channel, from the idea to the post.")

e = lambda s: html.escape(s, quote=True)


@functools.lru_cache(maxsize=None)
def size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(SITE / path)], capture_output=True, text=True, check=True).stdout
    w, h = out.strip().splitlines()[0].split(",")[:2]
    return int(w), int(h)


# A video's poster attribute downloads at once, wherever the video is on the page (about 1 MB on Home). So the
# poster waits in data-poster and site.js sets it one screen ahead; without script, <noscript> shows the same frame.
def video(name, label, caption, cls="feature__media", autoplay=True, lead=False):
    src = f"media/video/{name}.mp4"
    w, h = size(src)
    off = "" if autoplay else ' data-autoplay="off"'
    classes = " ".join(dict.fromkeys(f"{cls} media-frame player".split()))
    if lead:   # the hero's video, in the first screen: the poster attribute, loaded at once like any hero picture
        return f'''<figure class="{classes}"{off}>
              <video muted playsinline preload="none" width="{w}" height="{h}" poster="media/video/{name}.webp" aria-label="{e(label)}">
                <source src="{src}" type="video/mp4">
              </video>
              <figcaption class="player__bar"><span>{caption}</span></figcaption>
            </figure>'''
    return f'''<figure class="{classes}"{off}>
              <!-- dk-allow I9: the poster comes from data-poster one screen ahead (a poster attribute downloads at once, wherever the video is); without script a <noscript> still shows it -->
              <video muted playsinline preload="none" width="{w}" height="{h}" style="aspect-ratio: {w} / {h}" data-poster="media/video/{name}.webp" aria-label="{e(label)}">
                <source src="{src}" type="video/mp4">
              </video>
              <noscript><img class="player__still" src="media/video/{name}.webp" width="{w}" height="{h}" alt="{e(label)}"></noscript>
              <figcaption class="player__bar"><span>{caption}</span></figcaption>
            </figure>'''


def still(name, alt, caption, cls="feature__media", lead=False, tag=""):
    src = f"media/stills/{name}.webp"
    w, h = size(src)
    load = 'fetchpriority="high"' if lead else 'loading="lazy"'
    cap = f"\n              <figcaption>{caption}</figcaption>" if caption else ""
    # A tag on the picture itself (for example "Numbers blurred"); the alt text already says it.
    tag_html = f'\n              <span class="media-tag" aria-hidden="true">{tag}</span>' if tag else ""
    return f'''<figure class="{cls} media-frame">
              <img src="{src}" width="{w}" height="{h}" alt="{e(alt)}" {load} decoding="async">{tag_html}{cap}
            </figure>'''


def pair(a, b, caption):
    return f'''<div class="feature__media">
              <div class="media-pair">
                {a}
                {b}
              </div>
              <p class="caption compare-caption">{caption}</p>
            </div>'''


def compare(key, before, before_alt, before_tag, after, after_alt, after_tag, caption):
    w, h = size(f"media/stills/{before}.webp")
    return f'''<figure class="compare" id="compare-{key}">
              <div class="compare__side compare__side--before">
                <span class="compare__tag">{before_tag}</span>
                <img src="media/stills/{before}.webp" width="{w}" height="{h}" alt="{e(before_alt)}" loading="lazy" decoding="async">
              </div>
              <div class="compare__side compare__side--after">
                <span class="compare__tag">{after_tag}</span>
                <img src="media/stills/{after}.webp" width="{w}" height="{h}" alt="{e(after_alt)}" loading="lazy" decoding="async">
              </div>
              <input class="compare__range" type="range" min="0" max="100" value="50" aria-label="Divider: percent of the picture showing the before side" hidden>
              <div class="compare__handle" aria-hidden="true" hidden><span class="compare__grip">&harr;</span></div>
              <figcaption class="compare-caption">{caption}</figcaption>
            </figure>'''


def soft_breaks(t):
    # Long addresses wrap after a slash, never mid-word; the copy button copies data-copy, not this text.
    return re.sub(r"([/\\])(?![/\\])", r"\1<wbr>", t)


def cmd(text, copy=True, label="Copy"):
    btn = f'\n              <button class="btn btn--quiet" type="button" data-copy="{e(text)}" hidden>{label}</button>' if copy else ""
    return f'''<div class="cmd">
              <pre class="cc__term"><code>{soft_breaks(e(text))}</code></pre>{btn}
            </div>'''


def feature(title, body, media, wide=False):
    cls = "feature feature--wide" if wide else "feature"
    paras = "".join(f"<p>{p}</p>" for p in body)
    return f'''          <li class="{cls}">
            <div class="feature__text"><h3>{title}</h3>{paras}</div>
            {media}
          </li>'''


def points(items, extra_cls=""):
    lis = "\n".join(f"          <li><h3>{t}</h3><p>{p}</p></li>" for t, p in items)
    return f'''        <ul class="points{extra_cls}" role="list">
{lis}
        </ul>'''


def steps(items):
    lis = "\n".join(f'          <li><span class="lines__n" aria-hidden="true">{i}</span><h3>{t}</h3><p>{p}</p></li>'
                    for i, (t, p) in enumerate(items, 1))
    return f'''        <ol class="lines__list lines__list--steps" role="list">
{lis}
        </ol>'''


# ---------- the shared header and footer, from the Contact page ----------
contact = (SITE / "contact.html").read_text()
header = contact[contact.index("  <!-- dk-allow S2"):contact.index("  <main id=\"main\">")]
header = header.replace(' aria-current="page"', "")
footer = contact[contact.index("  <footer class=\"site-footer\">"):]

ORDER = ["clipkaro", "editkaro", "postkaro", "vidur", "designkaro", "tulika-ai"]
NAMES = {"clipkaro": "ClipKaro", "editkaro": "EditKaro", "postkaro": "PostKaro", "vidur": "Vidur",
         "designkaro": "DesignKaro", "tulika-ai": "Tulika AI"}


def head(slug, title, desc, scripts=""):
    url = BASE + f"{slug}.html"
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Vishwakarma">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:image" content="{BASE}media/share.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{e(SHARE_ALT)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#051228">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="icon" href="favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="apple-touch-icon.png">
  <link rel="preload" href="fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="css/tokens.css">
  <link rel="stylesheet" href="css/base.css">
  <link rel="stylesheet" href="css/site.css">
  <script>document.documentElement.classList.add("has-menu")   // the phone menu folds before the first paint: no jump when site.js arrives</script>
  <script src="js/site.js" defer></script>{scripts}
</head>
<body>
  <a class="skip-link" href="#main">Skip to the content</a>

'''


def hero(slug, mascot_html, line, more, meta, actions, media, note=""):
    name = NAMES[slug]
    note_html = f'\n          <p class="lockup__note tool-hero__note">{note}</p>' if note else ""
    return f'''  <main id="main">
    <section class="tool-hero" aria-labelledby="tool-title">
      <div class="container tool-hero__grid">
        <div class="tool-hero__text">
          {mascot_html}
          <h1 id="tool-title" class="tool-hero__name" translate="no">{name}</h1>
          <p class="tool-hero__line">{line}</p>
          <p class="tool-hero__more">{more}</p>
          <p class="tool-hero__meta">{meta}</p>
          <!-- dk-allow S3: each tool page names its own tool on the button; #get is that page's own section -->
          <p class="tool-hero__actions">{actions}</p>{note_html}
        </div>
        {media}
      </div>
    </section>
'''


def mascot(slug, alt):
    w, h = size(f"media/mascots/{slug}.webp")
    return f'<img class="tool__mascot" src="media/mascots/{slug}.webp" width="{w}" height="{h}" alt="{e(alt)}" fetchpriority="high">'


def repo_meta(repo, version, releases):
    return (f'<span data-version="{repo}">{version}</span>, <span data-releases="{repo}">{releases}</span> releases on GitHub, '
            f'MIT licence')


def section(sid, title, lead, body, cls=""):
    lead_html = f"<p>{lead}</p>" if lead else ""
    return f'''
    <section id="{sid}" class="section {cls}" aria-labelledby="{sid}-title">
      <div class="container">
        <div class="section-head" data-reveal>
          <h2 id="{sid}-title">{title}</h2>
          {lead_html}
        </div>
{body}
      </div>
    </section>
'''


def get_it(slug, lead, body_parts, needs, more):
    name = NAMES[slug]
    needs_html = "\n".join(f"              <li>{n}</li>" for n in needs)
    return f'''
    <section id="get" class="section get" aria-labelledby="get-title">
      <div class="container get__grid">
        <div class="section-head">
          <h2 id="get-title">Get {name}</h2>
          <p>{lead}</p>
        </div>
        <div class="get__body">
{"".join(body_parts)}
          <h3>What it needs</h3>
          <ul class="needs" role="list">
{needs_html}
          </ul>
          <p class="get__more">{more}</p>
        </div>
      </div>
    </section>
'''


def say(text):
    return f'\n          <p class="get__say">{text}</p>\n'


def features_block(rows):
    return '        <ol class="features" role="list">\n' + "\n".join(rows) + "\n        </ol>"


def next_block(slug, items, hq_path):
    name = NAMES[slug]
    if len(items) == 1:
        lst = f'        <p class="next__lead">{items[0]}</p>'
    else:
        lst = '        <ul class="next__list" role="list">\n' + "\n".join(f"          <li>{i}</li>" for i in items) + "\n        </ul>"
    return section("next", "What comes next", "", cls="section--side", body=lst + f'''
        <p class="next__more">Every task and plan for {name} is in the open, on
          <a href="{HQ}/{hq_path}">its page in Vishwakarma HQ</a>.</p>''')


def tool_nav(slug):
    # A line, not a loop: the first tool has no "Before it", the last (Tulika AI, planned) no "Next".
    i = ORDER.index(slug)
    links = []
    if i > 0:
        prev = ORDER[i - 1]
        links.append(f'<li><a href="{prev}.html"><small>Before it</small><strong translate="no">{NAMES[prev]}</strong></a></li>')
    if i < len(ORDER) - 1:
        nxt = ORDER[i + 1]
        links.append(f'<li class="tool-nav__next"><a href="{nxt}.html"><small>Next in the family</small><strong translate="no">{NAMES[nxt]}</strong></a></li>')
    items = "\n          ".join(links)
    return f'''
    <nav class="tool-nav" aria-label="The family, one tool after another">
      <div class="container">
        <ul role="list">
          {items}
        </ul>
      </div>
    </nav>
  </main>

'''


pages = {}

# =====================================================================================================  ClipKaro
s = "clipkaro"
pages[s] = (
    head(s, "ClipKaro: a long video or a live stream in, short clips out",
         "ClipKaro turns a long video or a live stream into standing clips for YouTube Shorts, Instagram Reels and TikTok: framed on whoever is talking, opening on the best line, captions word by word, in Hindi, Hinglish and English.")
    + header
    + hero(s, mascot(s, "ClipKaro's mascot: a bluebird with headphones and a phone, holding a clapperboard"),
           "A long video or a live stream in, short clips out.",
           "It finds the best moments and makes standing (9:16) videos for YouTube Shorts, Instagram Reels and TikTok: "
           "framed on whoever is talking, opening on the best line, with captions that appear word by word, in Hindi, "
           "Hinglish and English. It runs free on your own computer, and nothing is uploaded.",
           repo_meta("ClipKaro", "v3.1", "21"),
           '<a class="btn" href="#get">Get ClipKaro</a> <a class="hero__more" href="https://github.com/allthingsaman/ClipKaro">Open it on GitHub</a>',
           video("clipkaro-live-clipping",
                 "An illustration of live clipping, sped up: a live game stream; below it the recording fills up in 10-minute pieces, the piece with the moment is clipped, and the finished standing clip appears, posted to Shorts, Reels and Facebook about 20 minutes after the moment",
                 "Live clipping, as an illustration, sped up: clips posted while you stream, about 15 to 30 minutes after the moment (the posting is PostKaro's). From ClipKaro's README.",
                 cls="tool-hero__media", lead=True))
    + get_it(s, "In Claude Code, opened in the folder where you want ClipKaro, type:",
             [cmd("install this repo: https://github.com/allthingsaman/ClipKaro"),
              say("Then open Claude Code inside the new ClipKaro folder, and give it a video:"),
              cmd("clip this video: https://youtu.be/...", copy=False)],
             ["Claude Code; a Pro plan or higher works best.",
              "Python 3.10 to 3.14, ffmpeg and Node.js.",
              "Any 64-bit Windows, Mac or Linux computer with 8 GB of memory.",
              "An NVIDIA graphics card with 4 GB or more is strongly recommended: with it a video takes minutes, without it a couple of hours.",
              "No accounts, keys or subscriptions for ClipKaro itself."],
             'Installing by hand on Windows, Mac or Linux: the steps are in <a href="https://github.com/allthingsaman/ClipKaro#readme">ClipKaro\'s README</a>.')
    + section("work", "See it work", "Every video and picture here is from ClipKaro's README: its own output, not mock-ups.",
              features_block([
                  feature("Deep clips: one story from moments far apart",
                          ["A question at minute 8 and its answer at minute 52 become one short, with a white flash at the jump. Three AI judges check that no join changes what anyone meant."],
                          video("clipkaro-deep-clip",
                                "Left: a podcast over an hour long, with a timeline; the playhead jumps from minute 35 to minute 63. Right: the standing short made from those two moments, with yellow word-by-word captions",
                                "Two moments 28 minutes apart, one short.")),
                  feature("Two people, and more",
                          ["It shows whoever is talking, and both of them stacked when one laughs or the talk goes back and forth.",
                           "Since 3.0 it also handles three people in one shot, a listener's silent laugh, and people who walk around."],
                          video("clipkaro-two-people",
                                "Left: a wide shot of a podcast host and his guest side by side. Right: the standing clip shows the guest while he talks, then both of them stacked when the host laughs, then the guest again",
                                "The guest while he talks; both of them when the host laughs.")),
                  feature("Hook first: it opens on the best line",
                          ["The strongest line is often said near the end. The clip opens on it, then goes back and tells the story, with a white flash and a soft whoosh at every jump.",
                           "Say “no hook first” to keep the order it was said in."],
                          video("clipkaro-hook-first",
                                "Left: the long video, with its best line near the end. Right: the standing clip ClipKaro made, opening on that line",
                                "The clip opens on the line said near the end.")),
                  feature("Gameplay with friends, done by itself",
                          ["Give it the link and nothing else. It watches the game as well as the words, so the banter between friends becomes clips, and the game characters' lines get no captions."],
                          video("clipkaro-gameplay-friends",
                                "Right: the standing clip ClipKaro made, the game on top and the webcam below, starting on the boast and showing the fall; the mumbled words after it have no captions",
                                "The boast, then the fall: the game on top, the webcam below.")),
                  feature("Compilations, from many streams",
                          ["Ask for “a compilation of every glitch from my last 4 streams”, and it becomes one clip. It reads game-over screens too, like WASTED, FAILED and BUSTED."],
                          video("clipkaro-compilation",
                                "Right: a standing compilation clip of glitches from two streams, the webcam below",
                                "Glitches from two streams, in one clip.")),
                  feature("Six caption looks, and a hook title",
                          ["Classic, unless you ask for box, karaoke, minimal, bold or comic. A hook title adds a big title at the top.",
                           "Hindi and Hinglish words are written in English letters, and checked."],
                          still("clipkaro-caption-looks",
                                "The same moment seven times: the classic caption, box, karaoke, minimal, bold and comic looks, and a big hook title at the top",
                                "The six looks, and the hook title.")),
                  feature("Standing or wide",
                          ["The same clip can come out standing (9:16) for Shorts and Reels, or wide (16:9), with the webcam moved to fit."],
                          still("clipkaro-landscape",
                                "The same stream clip twice: standing (9:16) with the webcam below the game, and wide (16:9) with the webcam in the corner",
                                "One clip, standing and wide.")),
              ]) + "\n" + points([
                  ("A blind second opinion on every clip", "An AI critic that never sees the titles judges every idea three times, and weak ones are repaired."),
                  ("Your brand on every clip", "Your own colours, logo and outro go on every clip it makes."),
                  ("It learns from your views", "With PostKaro, it reads how each clip did, once 30 or more clips have numbers, and picks better next time."),
                  ("Three ways to run", "Quick, standard or deep: about 0.3, 0.6 or 1.1 million Claude tokens for a 30-minute video."),
              ]))
    + section("how", "How it works", "The computer does the mechanical work; the AI only makes the choices an editor would make.",
              steps([
                  ("Listen", "It downloads the sound and writes down every word with its exact time, with notes for laughs, a raised voice and big action."),
                  ("Pick", "The AI reads the words and chooses the best moments; a long podcast is read in parts of about 20 minutes at once."),
                  ("Judge", "A blind critic scores every idea three times and repairs the weak ones; joined clips go to the honesty judges."),
                  ("Captions", "Hindi and Hinglish words are written in English letters, and checked."),
                  ("Cut", "Each moment is cut standing, framed on the speaker: in a game, the game on top and the webcam below."),
                  ("Edit", "Zooms, captions, emojis, sound effects, your logo and outro, and the volume evened out."),
              ]))
    + next_block(s, ["3.1.1: fixes from a full test of every part of 3.0 and 3.1.",
                     "Cheaper models for the helpers, wherever a blind test shows no drop in quality (on hold)."], "ClipKaro")
    + tool_nav(s) + footer
)

# =====================================================================================================  EditKaro
s = "editkaro"
pages[s] = (
    head(s, "EditKaro: a raw recording in, a finished edit out",
         "EditKaro edits a creator's raw recording: it cuts the retakes, finds the B-roll, adds words, graphics, effects and sounds, and hands the edit over in DaVinci Resolve. For Hindi, Hinglish and English.")
    + header
    + hero(s, mascot(s, "EditKaro's mascot: a cheerful film reel with a clapperboard and a pencil"),
           "A raw recording in, a finished edit out.",
           "Record one long take, mistakes and all. EditKaro cuts the retakes, finds the B-roll, adds the words, graphics, "
           "effects and sounds, and hands the edit over in DaVinci Resolve, where you check it and export it. Made for "
           "creators who talk to the camera, in Hindi, Hinglish or English.",
           repo_meta("EditKaro", "v2.1.1", "5"),
           '<a class="btn" href="#get">Get EditKaro</a> <a class="hero__more" href="https://github.com/allthingsaman/EditKaro">Open it on GitHub</a>',
           video("editkaro-hero",
                 "Before and after, six moments one after another: a raw recording on the left, the finished video on the right, at the same moments",
                 "Real output, not mock-ups: a raw recording on the left, the finished video on the right. From EditKaro's README.",
                 cls="tool-hero__media", lead=True))
    + get_it(s, "In Claude Code, opened in the folder where EditKaro should go, type:",
             [cmd("install https://github.com/allthingsaman/EditKaro"),
              say("Then open Claude Code inside the EditKaro folder, and give it your recording:"),
              cmd('edit the whole video: "<path to your video>"', copy=False),
              say("Only the mistakes out, nothing added? Say <code>edit this video: &lt;path&gt;</code> and choose the clean cut.")],
             ["Claude Code.",
              "Python 3.10 to 3.13, ffmpeg and Git.",
              "DaVinci Resolve, the free version, to check and export the edit.",
              "Windows, Mac or Linux. With an NVIDIA graphics card it writes Hinglish down with a better model."],
             'Installing by hand: the steps are in <a href="https://github.com/allthingsaman/EditKaro#readme">EditKaro\'s README</a>.')
    + section("work", "See it work", "Every video and picture here is from EditKaro's README: real edits, not mock-ups.",
              features_block([
                  feature("The clean cut: the last take stays",
                          ["Retakes, fumbles and false starts go; the last good take stays. A line said only once is removed only with a written reason, and when it is unsure, it keeps the line and asks.",
                           "Cuts fall between words, with a tiny fade. Say “keep #12” to bring a cut back."],
                          video("editkaro-clean-cut",
                                "Left: the raw recording plays a line said three times. Right: the clean cut waits, dimmed with CUT, then goes on with the third take. At the bottom, the whole 11-minute recording with its 55 cuts in red",
                                "11 minutes 48 seconds recorded, 55 cuts, a finished video of 5 minutes 52 seconds.")),
                  feature("B-roll at the right line",
                          ["Describe a scene and you get that scene; name someone and you get their picture. It looks in your own links first, then official videos and clips from across the web.",
                           "Your face stays the main picture, about 60% of the time."],
                          video("editkaro-broll",
                                "Left: the creator talking. Right: his face, then B-roll clips, each with a number badge and a title on screen only while its clip plays",
                                "The right clip at the right line, while the words are about it.")),
                  feature("A cold open, then a TV beep",
                          ["The video can open on your best moment from later, then a TV beep, then your real start. Or as recorded, or on a stronger line: the plan asks you first."],
                          video("editkaro-cold-open",
                                "The video opens on a lively moment from later, then TV colour bars, then his real start, then the first clip",
                                "The best moment first, then the beep, then the start.")),
                  feature("Moving graphics, in your colours",
                          ["Twelve kinds, in your colours and font, each on its own track in DaVinci Resolve: a like button that gets clicked, a number badge for each pick, name tags, title cards and more."],
                          video("editkaro-graphics",
                                "A “Like karo” button pops up under his face when he asks viewers to like the video",
                                "A like button that gets clicked, right when he asks.")),
              ]) + '''
        <h3 class="subhead" data-reveal>The finishing touches</h3>
        <div class="media-quad">
          ''' + "\n          ".join([
                  video("editkaro-words-behind", "The same moment with the video's title in big green letters behind his head; he stays in front of them",
                        "Words behind your head: big, in your colours, and you stay in front.", cls="quad__item"),
                  video("editkaro-blur", "The room softly blurred, his face, hair and hands still sharp",
                        "Background blurred: a busy room goes soft, and you stay sharp.", cls="quad__item"),
                  video("editkaro-gestures", "He makes a heart with his hands, and a heart grows out of his hands",
                        "Effects on your hands: a heart, a thumbs up, a laugh, at that moment.", cls="quad__item"),
                  video("editkaro-photo-pile", "Photos drop one by one around him, like a pile of printed photos, while he stays in the middle",
                        "A pile of photos: everyone you name drops in around you.", cls="quad__item"),
              ]) + '''
        </div>
''' + features_block([
                  feature("You see the edit before it is made",
                          ["Before anything is searched, a storyboard shows every beat: purple cards where pictures will go, the zooms, words and effects, and every line you say, with a box to answer under each beat and one Submit."],
                          still("editkaro-storyboard",
                                "A storyboard page: purple cards saying what each picture will be, with the lines said and a box to answer under each; below, after the search, the same beats with the clips found",
                                "The storyboard before B-roll, and after.", cls="feature__media feature__media--tall")),
                  feature("A critic looks before you do",
                          ["A fresh helper scores the finished edit on six things out of 10. Claude fixes it until it scores 9.5, and what it is not sure about waits for you, beat by beat, each with a suggested fix."],
                          still("editkaro-critic",
                                "The critic's score, 9.5 out of 10, and its list “I'm not sure about these”, beat by beat, each with a suggested fix",
                                "The critic's report.")),
                  feature("Finished in DaVinci Resolve",
                          ["Your edit opens one click away. Every cut stays editable; red markers show what was removed and yellow ones what it was unsure about; each kind of material has its own track, and the export is set up.",
                           "A video file is made only when you ask: “save the video”."],
                          still("editkaro-resolve-broll",
                                "A finished edit in DaVinci Resolve 21: the timeline with the face on one track, B-roll and graphics on their own tracks, and coloured markers",
                                "A real edit in DaVinci Resolve 21, ready to export.")),
              ]))
    + section("how", "How it works", "You say yes three times. Nothing is searched before your yes to the storyboard, and nothing goes to DaVinci Resolve before your yes to the last one.",
              still("editkaro-how-it-works",
                    "How it works, in three rows. 1: your recording, the clean cut, the reader that looks at you line by line, your yes to the plan. 2: your yes to the storyboard, the library first, the search, B-roll. 3: the finishing touches, the critic, your yes to the final storyboard, DaVinci Resolve",
                    "", cls="how__figure media-frame") + "\n" +
              steps([
                  ("Your recording", "One long take, mistakes and all, or several parts in order."),
                  ("The clean cut", "Retakes, fumbles and dead air out; the last take stays."),
                  ("The reader, and your yes", "It looks at you line by line, your jokes, your hands, your face, and writes a short plan you read in a minute."),
                  ("The storyboard, and your yes", "Every beat, before anything is searched."),
                  ("B-roll", "Its own library first, then the search: your links, official videos, clips and GIFs."),
                  ("The finishing touches, and the critic", "Zooms, words, graphics, effects, sounds and music; the critic fixes until 9.5 out of 10."),
                  ("The last storyboard, and DaVinci Resolve", "The real clips in their places; after your yes, one click builds the edit, and you check it and export it."),
              ]))
    + next_block(s, ["EditKaro is complete. What is left is polish, and the next real edits bring the next ideas."], "EditKaro")
    + tool_nav(s) + footer
)

# =====================================================================================================  PostKaro
s = "postkaro"
pages[s] = (
    head(s, "PostKaro: your clips, posted from your own laptop",
         "PostKaro posts clips and long videos to YouTube, Instagram and Facebook from one page in your browser, at the times you choose, from your own laptop. ClipKaro makes the clips; PostKaro posts them.")
    + header
    + hero(s, mascot(s, "PostKaro's mascot: a bluebird postman with a satchel of mail"),
           "ClipKaro makes the clips. PostKaro posts them.",
           "To YouTube Shorts, Instagram Reels and your Facebook Page, from one page in your browser where every clip "
           "already has its title and caption for each platform. You check, pick the time and where it goes, and press "
           "Schedule. There is no PostKaro server: everything stays on your laptop.",
           repo_meta("PostKaro", "v0.18.2", "22").replace(", MIT licence", ""),
           '<a class="btn" href="#get">Get PostKaro</a> <a class="hero__more" href="https://github.com/allthingsaman/PostKaro">Open it on GitHub</a>',
           still("postkaro-post",
                 "PostKaro's page for one video: the clip on the left, and its YouTube, Instagram and Facebook cards beside it, each with its own title or caption, each marked Live",
                 "PostKaro on the owner's laptop: one clip, live on all three.", cls="tool-hero__media", lead=True))
    + get_it(s, "PostKaro works with ClipKaro, so install ClipKaro first. Then, in Claude Code, inside your ClipKaro folder, type:",
             [cmd("install PostKaro too"),
              say("By hand, in a terminal on a Mac (on Linux, type <code>python3</code> for <code>python3.13</code>):"),
              cmd("git clone https://github.com/allthingsaman/PostKaro.git\ncd PostKaro\npython3.13 install.py\npython3 run.py open")],
             ["Windows, Mac or Linux, with Python 3.11 or newer.",
              "The PostKaro folder next to your ClipKaro folder; it uses the same ffmpeg.",
              "Your own YouTube channel, Instagram account and Facebook Page, connected once on its Accounts page: about 30 to 45 minutes.",
              "For YouTube, a Google project of your own. Your logins stay in your computer's password store."],
             'Windows steps, and connecting each account: <a href="https://github.com/allthingsaman/PostKaro#readme">PostKaro\'s README</a>.')
    + section("work", "See it work", "One page per video, with every clip and its words for each platform.",
              features_block([
                  feature("Fix a clip by clicking: the Studio",
                          ["Move a clip's start or end, cut a part out, add a moment, fix a caption word or the framing, and only that clip is made again, in about a minute.",
                           "No commands, no Claude. (It needs ClipKaro 2.10 or newer.)"],
                          still("postkaro-studio",
                                "PostKaro's Studio page for one clip that opens on a hook: the clip playing on the left; on the right, the words around its start and its end as buttons, to pick the word it starts on and the last word it keeps, and the Hook first switch",
                                "The Studio: pick the first and last word, or switch the hook off. From ClipKaro's README.")),
              ]) + "\n" + points([
                  ("The words, ready for each platform", "Every clip already has its own title and caption for YouTube, Instagram and Facebook. Change what you like; a counter turns red when a text is too long."),
                  ("You choose the time", "Post right away, type a time, let it plan the times for you, spread the clips over a few hours or days, or post one every hour, or any gap you like."),
                  ("You choose where", "Switch each platform on or off, for one clip or for all of them, and pick the channel, account or Page. It picks by name when it can."),
                  ("It tells you what happened", "Each post ends as a link to the live post, or as an error in plain words with a Retry button, and a desktop notification either way."),
                  ("It reads the views back", "About 1, 3, 7 and 28 days after each post goes live."),
                  ("It warns; it never blocks", "A login about to run out, or a clip from someone else's video: it tells you, and you decide."),
              ]))
    + section("how", "How it works", "Six steps, from a finished ClipKaro video to posts that are live.",
              steps([
                  ("Open the video", "Click ClipKaro's “Post them” link, or add a ClipKaro project folder."),
                  ("Check the words", "One box per platform; the counter turns red when a text is too long."),
                  ("Choose where each clip goes", "A switch per platform, and the channel, account or Page."),
                  ("Pick the times", "It shows roughly when each post goes live."),
                  ("Press Schedule, once", "A window shows what is about to happen first."),
                  ("Watch it go", "On the Queue and Posted pages, with links to the live posts, newest first."),
              ]) + '''
        <p class="how__note">YouTube and Facebook go live at their time by themselves, even with the laptop off. Instagram
          can't schedule, so PostKaro must be running at that time.</p>
        <div class="table-scroll">
          <table class="facts-table">
            <caption>The platforms' own limits, from PostKaro's README</caption>
            <thead><tr><th scope="col">Platform</th><th scope="col">Limits</th></tr></thead>
            <tbody>
              <tr><td>Instagram</td><td>100 posts in 24 hours; at most 5 hashtags; captions up to 2,200 characters.</td></tr>
              <tr><td>Facebook Reels</td><td>30 Reels in 24 hours per Page; 3 to 90 seconds long; Pages only.</td></tr>
              <tr><td>YouTube</td><td>Up to 3 minutes counts as a Short; titles up to 100 characters.</td></tr>
            </tbody>
          </table>
        </div>''')
    + next_block(s, ["Reject a clip: designed, and planned next.",
                     "Long videos on the real platforms: posting a long video is built, and still to be tried on a live account.",
                     "A last stable release, perhaps 1.0.0."], "PostKaro")
    + tool_nav(s) + footer
)

# =====================================================================================================  Vidur
s = "vidur"
pages[s] = (
    head(s, "Vidur: an AI advisor in your Telegram",
         "Vidur is a creator's AI advisor in Telegram: blunt advice from real numbers, Instagram pages run by himself, replies to every comment and a LinkedIn post in your voice, on your own free server.")
    + header
    + hero(s, mascot(s, "Vidur's mascot: a wise old counsellor in a turban, in a blue circle"),
           "An AI advisor in your Telegram, who runs your Instagram pages by himself.",
           "Blunt advice from real numbers, never flattery, and the daily work done: news posts, memes, replies to "
           "comments, and a LinkedIn post in your voice. He runs on your own free server, and answers in the language "
           "you write in: Hindi, Hinglish or English.",
           repo_meta("Advisor-Vidur", "v1.20.0", "9"),
           '<a class="btn" href="#get">Get Vidur</a> <a class="hero__more" href="https://github.com/allthingsaman/Advisor-Vidur">Open him on GitHub</a>',
           video("vidur-posts",
                 "Real posts from two Instagram pages Vidur runs: news posts from checked sources, memes and carousels",
                 "Real output from two Instagram pages he runs, not mock-ups. Every card is drawn by his own code. From Vidur's README.",
                 cls="tool-hero__media", lead=True),
           note="Named after Vidura, the counsellor in the Mahabharata who told the king the truth, even when the king didn't want to hear it.")
    + get_it(s, "Try his core on your own computer first: it runs without the chat, without internet and without keys. In a terminal:",
             [cmd("git clone https://github.com/allthingsaman/Advisor-Vidur.git\ncd Advisor-Vidur\npip install pyyaml\nmkdir -p private && cp settings/vidur.example.yaml private/vidur.yaml\npython -m vidur check\npython -m unittest"),
              say("Then fill in <code>private/vidur.yaml</code>: your name, your channels. To run him for real, "
                  '<a href="https://github.com/allthingsaman/Advisor-Vidur/blob/main/docs/run-your-own.md">the step-by-step guide</a> '
                  "sets up your server, your keys, your settings and his persona, then deploys him.")],
             ["Python 3.11 or newer.",
              "A server that stays on: a free cloud server works. It is yours; there is no Vidur server.",
              "Your own Telegram bot, a free AI key and a YouTube Data API key, kept on your server.",
              "The free, open-source chat assistant he plugs into; the guide installs it.",
              "Only if you want them: sign-ins for Instagram, LinkedIn and Gmail, each your own."],
             'All of it, step by step: <a href="https://github.com/allthingsaman/Advisor-Vidur#readme">Vidur\'s README</a>.')
    + section("work", "See it work", "Real screenshots from the owner's own Telegram, and real cards he drew. From Vidur's repo.",
              features_block([
                  feature("Instagram pages that run themselves",
                          ["News posts from checked stories: a story goes out only when a second source reports it, and rumours, leaks, spoilers, politics, religion and crime stay out.",
                           "Each card is drawn by his code on the story's own picture. A critic checks every card, and a weak one is drawn again. The preview comes to your Telegram, with Post now and Skip."],
                          pair(still("vidur-post-framed", "A news card: the story's picture in a frame, the headline and a short line below, the source and date at the bottom", "", cls="media-frame"),
                               still("vidur-post-split", "A news card: the story's picture across the top, the headline and a short line below, the source and date at the bottom", "", cls="media-frame"),
                               "Two looks of a news card, both drawn by his code.")),
                  feature("LinkedIn in your voice, only on your tap",
                          ["Each evening, a post written from your real work, your commits and releases, with a picture card. Where only you know something, he leaves a gap for you to fill.",
                           "Nothing goes to LinkedIn without your tap."],
                          still("vidur-linkedin-tap",
                                "Two Telegram screens: the 7 PM LinkedIn post with its picture card, and the draft with a gap to fill and the Post and Skip buttons",
                                "From the owner's chat: the 7 PM post, and one tap on Post sends it.")),
                  feature("Your numbers, and blunt advice",
                          ["The 7 AM update and the 9 AM report show where you stand and the one thing to do today.",
                           "He also rates video ideas from the numbers, writes a script pack for one, checks every new video after 72 hours, and looks back at the week on Sunday."],
                          pair(still("vidur-7am", "The 7 AM update in Telegram: the idea for today, then the numbers behind it, blurred", "", cls="media-frame", tag="Numbers blurred"),
                               still("vidur-9am", "The 9 AM report in Telegram: the heading, then yesterday, the plan and the goal, blurred", "", cls="media-frame", tag="Numbers blurred"),
                               "A morning in the owner's Telegram: the 7 AM update and the 9 AM report. His channel numbers are blurred here.")),
              ]) + "\n" + points([
                  ("Memes he makes and posts himself", "Five a day per page, written on a library of 500 templates. A judge picks the best, and below the bar the slot stays empty. Never a joke on a religion, caste or community."),
                  ("Reels with a trending song", "The day's first carousel and GIF memes become 9:16 Reels, with a song trending on Instagram: that one, another, your own, or none."),
                  ("A reply to every comment", "On YouTube and Instagram, 10 to 60 minutes later, in the person's language, from what the video really says. Abuse is hidden, at most 15 replies an hour, and a reply that would speak for you waits for your yes."),
                  ("A DM to everyone who asks", "Send a reel's link in the chat, and everyone who comments for the guide gets your DM. It slows down before Instagram's limit."),
                  ("The scout", "The most-viewed new videos to clip, news on the topics you follow, and new jobs that fit you."),
                  ("Everything from the chat", "Say “make a meme on this” or “pause the news scout”. A setting change has an undo."),
              ]))
    + section("how", "How it works", "Your machine, your data. There is no Vidur server, and the makers receive nothing.",
              steps([
                  ("You, on Telegram", "Chat in Hindi, Hinglish or English, and tap Post, Skip or Approve. A second bot speaks only when something needs you."),
                  ("Your own server", "A free cloud server runs his chat, his tools and guards, and his core: plain Python and a small database."),
                  ("Timed jobs, day and night", "The 7 AM brief, the 9 AM report, news posts, memes, Reels, replies, the 7 PM LinkedIn card, the scout, and learning at 1 AM."),
                  ("He reads", "Your YouTube numbers (read-only), the news, trends, release calendars, other pages' memes and job boards."),
                  ("He posts and replies", "On Instagram and YouTube comments; LinkedIn and e-mail only on your tap."),
                  ("He thinks with free AI models", "And the AI never presses a publish button: posting is done by code."),
              ]) + '''
        <p class="how__note"><strong>Free to run.</strong> Free AI models (the next key is used only when the first runs
          out), the free YouTube quota and a free cloud server are enough.</p>''')
    + next_block(s, ["Running every day, and growing: new ideas keep coming.",
                     "New features start as tasks; quick tuning of his prompts and his critic stays direct, so Vidur keeps his speed.",
                     "Every AI step is tested on the laptop, with the server's models, before it is deployed."], "Vidur")
    + tool_nav(s) + footer
)

# =====================================================================================================  DesignKaro
s = "designkaro"
pages[s] = (
    head(s, "DesignKaro: a website designer inside Claude Code",
         "DesignKaro designs new websites from a description, and audits, polishes or redesigns existing ones, in any language or framework, so they look made by a person, never AI-generated.",
         scripts='\n  <script src="js/vendor/gsap.min.js" defer></script>\n  <script src="js/vendor/Draggable.min.js" defer></script>\n  <script src="js/compare.js" defer></script>')
    + header
    + hero(s, mascot(s, "DesignKaro's mascot: a bowerbird with a colour fan and a sketch, in a frame of twigs"),
           "A website designer inside Claude Code.",
           "Tell it what your website is for, and it designs the pages. Point it at a website you already have, and it "
           "audits it, polishes it or redesigns it. Either way the result looks made by a person, never like the "
           "generic page every AI tool makes.",
           repo_meta("DesignKaro", "v1.3.1", "5"),
           '<a class="btn" href="#get">Get DesignKaro</a> <a class="hero__more" href="https://github.com/allthingsaman/DesignKaro">Open it on GitHub</a>',
           video("designkaro-conference",
                 "A film festival site: the dates set huge on a dark page, then the programme holds still and changes session by session while a playhead steps along a time ruler",
                 "A film festival site (cinematic: the programme plays as you scroll). A made-up business, designed by DesignKaro. From its README.",
                 cls="tool-hero__media", lead=True),
           note="Its mascot is a bowerbird: the bird that designs.")
    + get_it(s, "On a Mac or Linux, in a terminal:",
             [cmd("git clone https://github.com/allthingsaman/DesignKaro.git ~/.claude/skills/designkaro"),
              say("On Windows, in PowerShell:"),
              cmd('git clone https://github.com/allthingsaman/DesignKaro.git "$env:USERPROFILE\\.claude\\skills\\designkaro"'),
              say("Then start Claude Code in any folder, and ask:"),
              cmd("Design a website for my bakery in Pune. We bake sourdough and cakes to order. Photos are in ./photos.", copy=False)],
             ["Claude Code.",
              "Node.js 22 or newer, and nothing else to install.",
              "Chrome, Edge, Chromium or Brave, for its checks in a real browser.",
              "ffmpeg, only for scroll videos."],
             'More ways to ask, and every command: <a href="https://github.com/allthingsaman/DesignKaro#readme">DesignKaro\'s README</a>.')
    + section("work", "See it work", "The businesses below are made up; the pages are DesignKaro's real work, from its README.",
              features_block([
                  feature("A new website, from a few lines",
                          ["Describe the business. It asks a few short questions, or decides if you say “go ahead”, picks a look, plans the pages and builds them.",
                           "Then it checks them in a real browser on desktop and phone, fixes what it finds, and hands over the site with a list of the photos and facts it still needs from you."],
                          pair(still("designkaro-writer", "A writer's site: a large serif headline, a page made for reading, and a newsletter band", "", cls="media-frame"),
                               still("designkaro-devtool", "A developer tool's site, dark and technical: install commands and a real sample of the tool's output instead of an illustration", "", cls="media-frame"),
                               "A writer's site (quiet, editorial), and a developer tool's (dark, technical).")),
                  feature("Redesign: the same business, made by a person",
                          ["A typical AI-made page, and the same page after DesignKaro: same business, same order form, same data sent. The purple gradient, the slogan and the made-up numbers are gone.",
                           "Drag the divider, or use the arrow keys."],
                          compare("redesign", "designkaro-redesign-before", "Before: a purple gradient, a gradient headline saying Elevate Your Coffee Experience, two equal buttons", "Before: a typical AI-made page",
                                  "designkaro-redesign-after", "After: warm paper, a headline saying where and when the coffee is roasted, with roast days, delivery and shipping set as facts beside it", "After DesignKaro",
                                  "The first screen now says what the business is, where it is, and when it roasts."), wide=True),
                  feature("Any website, whatever it is written in",
                          ["Plain HTML, React, Vue, Svelte, Angular, Astro, Python, Ruby on Rails, PHP, Java, .NET, Go, Elixir, Shopify and more. It works inside your own templates and styles.",
                           "Here, the same AI-made page served by a Python Flask app, redesigned inside its own templates."],
                          compare("flask", "designkaro-flask-before", "The Flask app before: a purple gradient and a centred slogan", "Flask app, before",
                                  "designkaro-flask-after", "The same Flask app after: parchment paper, the price list and the order form on the first screen", "Same Flask app, after",
                                  "Every route and form field stayed the same."), wide=True),
                  feature("Scroll stories",
                          ["Motion from its lab of tested animations: a route drawn by the scroll, a section that slides sideways and holds still. Recorded in a real browser while the page scrolls."],
                          pair(video("designkaro-route", "A train line drawn as the page scrolls: the train rides the end of the line, and the count goes from 1 of 7 to 7 of 7 stations as it reaches each one",
                                     "A route drawn by the scroll.", cls="media-frame player"),
                               video("designkaro-focus", "Seven steps sliding sideways while the section holds still; the step nearest the middle is at full strength and a counter reads Step 1 of 7 to Step 7 of 7",
                                     "A sideways section with a focus line.", cls="media-frame player"),
                               "Two scroll stories, as they play.")),
              ]) + "\n" + points([
                  ("Why its sites don't look AI-made", "It bans the usual defaults, like the purple-to-blue gradient, the centred headline with two buttons and fake testimonials, and checks for them: 92 checks in the code, and 27 more in a real browser."),
                  ("Your real material, never invented", "Missing photos and facts become marked slots for you to fill. It never makes up numbers, reviews, logos or people."),
                  ("55 looks, in 11 families", "From quiet and editorial to bold and loud, and an Indian family for Hindi and English together. It suggests three that fit; your own brand gets a look of its own."),
                  ("Motion as a budget", "Still, quiet (the default) or cinematic. Every page stays complete with motion off and with JavaScript off."),
                  ("App screens too", "Dashboards, admin panels and tools get their own rules: tables, charts, loading and empty states."),
                  ("The look, in any stack", "Its tokens go out as CSS, SCSS, Less, Tailwind, Flutter, Jetpack Compose, SwiftUI or Android."),
              ]) + '''
        <aside class="made-with" data-reveal>
          <h3>This site was made with it</h3>
          <p>Vishwakarma's site is DesignKaro's work: the blueprint look, the one-video journey on the home page, the
            before-and-after divider above, and its checks on every page before it was handed over.</p>
        </aside>''')
    + section("how", "How it works", "It shows you its plan first: the look, the pages, and what each page shows.",
              steps([
                  ("You describe it", "What the site is for, who visits it, and what you have: photos, facts, a brand."),
                  ("The plan", "A look that fits, the pages, and the one thing a visitor should remember."),
                  ("The build", "Home page first, hero first, then the rest, in your stack."),
                  ("The checks", "In the code, and in a real browser on desktop and phone; it fixes what they find."),
                  ("The hand-over", "The site, the check results, the screenshots, and a list of what to send."),
              ]))
    + next_block(s, ["DesignKaro is complete; what is left is polish and new ideas. It also designs the screens of the other Vishwakarma tools."], "DesignKaro")
    + tool_nav(s) + footer
)

# =====================================================================================================  Tulika AI
s = "tulika-ai"
sketch = '''<svg class="tool__mascot tool__sketch" viewBox="0 0 120 120" role="img" aria-labelledby="tulika-sketch" fill="none" stroke-linecap="round" stroke-linejoin="round">
            <title id="tulika-sketch">A brush drawing a line, sketched on a blueprint: Tulika's sticker is still to come</title>
            <g class="mark__guides"><circle cx="60" cy="60" r="56"/><path d="M4 60 H116"/><path d="M60 4 V116"/></g>
            <g class="mark__ink" style="stroke-width: 3"><path d="M86 22 L50 70"/><path d="M28 86 C44 80 64 86 86 82"/></g>
            <path class="mark__beak" d="M50 70 L42 82 L54 74 Z"/>
          </svg>'''
pages[s] = (
    head(s, "Tulika AI: videos made from nothing, planned and on hold",
         "Tulika AI is the sixth tool of Vishwakarma, planned in detail and on hold: give it a topic, a brand's website, a comic, or a story with a design, and it makes the video.")
    + header
    + hero(s, sketch,
           "Videos made from nothing.",
           "Give it a topic, a brand's website, a comic, or a story with a design, and it makes the video: researched, "
           "written, voiced, drawn and put together. <i lang=\"hi-Latn\">Tulika</i> is Hindi for an artist's brush.",
           "Planned in detail, and on hold until the resources are there. No code yet.",
           '<a class="btn" href="contact.html?topic=tulika">Help build it</a> <a class="hero__more" href="' + HQ + '/TulikaAI">Read the plan</a>',
           video("tulika-map-film", "Tulika's first test: a map film drawn by code, with place names appearing on a moving map",
                 "The first test: 60 seconds of map film, drawn by code alone and rendered in 44.5 seconds on a laptop. It has no sound.",
                 cls="tool-hero__media", autoplay=False, lead=True))
    + section("ways", "Four ways in, one shared path",
              "All four share nine stages: the brief, research, script, look, shot plan, voice, pictures, putting it together, and the check. Only the first two differ for each way in.",
              points([
                  ("A topic", "becomes a documentary of 10 to 60 minutes."),
                  ("A brand's website", "becomes an ad, in four shapes and three lengths."),
                  ("A comic or manga chapter", "becomes an animated video in the comic's own style."),
                  ("A story with a design", "becomes a video in a chosen look, with characters that always look the same."),
              ]).replace('class="points"', 'class="points points--ways"'))
    + section("studio", "Like a small film studio", "", cls="section--side", body=
              '''        <div class="studio__text" data-reveal>
          <p>Claude is the director, researcher, writer and art director. The app's code is the crew, the laptop is the
            studio, and a rented graphics card makes the AI pictures. The creator is the producer and the voice, with four
            approvals per video.</p>
          <p>Each shot uses the cheapest tool that makes it look professional: code for words, maps and charts; real
            pictures for real things; AI pictures moved by code for scenes nobody photographed; AI video only for the key
            moments.</p>
          <p>The family finishes the job: EditKaro is the finishing room, ClipKaro makes the teaser and the shorts, and
            PostKaro posts.</p>
        </div>''')
    + section("phases", "The plan, phase by phase", "Each phase ends with something it can make.", cls="section--side", body=
              '''        <div class="table-scroll">
          <table class="facts-table phases">
            <caption>Tulika AI's phases. Only the first has started; it paused when the resources ran short.</caption>
            <thead><tr><th scope="col">Phase</th><th scope="col">What it can make at the end</th><th scope="col">Rented card</th></tr></thead>
            <tbody>
              <tr><td>0. Tests</td><td>Nothing yet: real timings and costs replace the estimates. Started 27 Nov 2026, then paused.</td><td>One short session</td></tr>
              <tr><td>1. The core</td><td>A 10-minute documentary from a topic: research, script, maps, real pictures, the creator's voice.</td><td>No</td></tr>
              <tr><td>2. Brand ads</td><td>An ad from a website.</td><td>No</td></tr>
              <tr><td>3. The rented card</td><td>AI scenes, and key AI video shots, in any video.</td><td>Yes</td></tr>
              <tr><td>4. Long documentaries</td><td>Documentaries of 30 to 60 minutes, and series.</td><td>Yes</td></tr>
              <tr><td>5. Stories with a design</td><td>A story in a chosen look, with characters that always look the same.</td><td>Yes</td></tr>
              <tr><td>6. Comics and manga</td><td>A comic chapter, turned into an animated video in its own style.</td><td>Yes</td></tr>
              <tr><td>7. Finishing</td><td>One command per way in, Windows, simple docs, a test list, then version 1.0.</td><td></td></tr>
            </tbody>
          </table>
        </div>''')
    + section("needs", "What it needs", "", cls="section--side", body=
              '''        <div class="studio__text" data-reveal>
          <p>A graphics card for the AI scenes, rented for a few hours per video from Phase 3 and then switched off; more
            disk space; and a few accounts. The plan needs resources its maker doesn't have yet.</p>
          <p class="page__links"><a class="btn" href="contact.html?topic=tulika">Help build it</a>
            <a class="hero__more" href="''' + HQ + '''/TulikaAI">Read the plan in Vishwakarma HQ</a></p>
        </div>''')
    + next_block(s, ["When work starts again, each phase becomes a task in Vishwakarma HQ, one piece at a time."], "TulikaAI")
    + tool_nav(s) + footer
)

for slug, text in pages.items():
    (SITE / f"{slug}.html").write_text(text)
    print("wrote", slug, len(text))
