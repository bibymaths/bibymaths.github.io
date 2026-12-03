# Abhinav Mishra — academic website

Source of https://bibymaths.github.io/: a static [Astro](https://astro.build/) site with Svelte islands,
deployed to GitHub Pages. Facts live in YAML files under `data/`; prose lives in `src/content/`.

## Run it locally

Node version: `.nvmrc`. Python 3 with the packages in `scripts/requirements.txt`, and `rsvg-convert`
(librsvg) for the social cards.

```bash
npm ci
npm run dev        # local server
npm run build      # social cards → astro check → build → Pagefind → privacy scan
npm run preview    # serve dist/
```

More: `talks/README.md` (talk decks), `docs/DECISIONS.md` (design decisions).

## License

Content (text, images, photographs, talks, posters, CV): [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/),
see `LICENSE-CONTENT.md`. Source code: MIT, see `LICENSE`. Third-party material keeps its own license.
