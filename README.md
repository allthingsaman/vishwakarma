# Vishwakarma: the website

The website of [Vishwakarma](https://github.com/allthingsaman/Vishwakarma-HQ), a family of six AI tools that run a
creator's channel, from the idea to the post. It will be served by GitHub Pages at
`https://allthingsaman.github.io/vishwakarma/`.

Plain HTML, CSS and a little JavaScript. No build step: what is in this folder is what the visitor gets.
Designed with [DesignKaro](https://github.com/allthingsaman/DesignKaro).

## Open it on your computer

The site lives under `/vishwakarma/` on GitHub, so open it the same way here, or links that work locally may break
online:

```sh
mkdir -p /tmp/vk-serve && ln -sfn "$PWD" /tmp/vk-serve/vishwakarma
cd /tmp/vk-serve && python3 -m http.server 8090
# then open http://localhost:8090/vishwakarma/
```

Every link and file address in the site is relative (never starting with `/`).

## Change the colours or fonts

All colours, fonts, sizes and timings are tokens in [css/tokens.css](css/tokens.css). Change them there; nothing else
holds a colour.

## Make the videos and pictures again

`tools/make-media.sh` makes every video, poster and mascot picture in `media/` from the projects on this laptop
(ffmpeg, one job at a time). Read its top for what it needs.

## Where the work is planned

The task and spec for this site: SH-001 in
[Vishwakarma-HQ](https://github.com/allthingsaman/Vishwakarma-HQ/tree/main/shared/tasks).
