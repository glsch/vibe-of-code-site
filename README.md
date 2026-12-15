# vibe-of-code-site

The website of the practical session of the workshop "Vibe of Code: Digital Humanities in the Age of LLM Coding"
(Vienna, Wednesday 16 December 2026): the task, the data, and the tools for the teams. Published at
https://glsch.github.io/vibe-of-code-site/.

The site is static: pages written in Markdown in `docs/`, built by [MkDocs](https://www.mkdocs.org) with a small
theme of its own, in `theme/`, into a folder of HTML that any web server can serve. It looks like a department's home
page of 1996.

## Preview and build

With Python 3.11 or newer, and `make`:

```
make setup
make preview
```

`make setup` makes the Python environment in `.venv`, once. `make preview` shows the site at http://127.0.0.1:8000 and
rebuilds it on every save; Ctrl-C stops it. Before a commit:

```
make check
```

It runs the tests, then builds the site as it is published into `build/site`, with `--strict`: a broken link or a
missing page fails the build.

## Where the texts are

| Text | File |
|---|---|
| Task | `docs/index.md` |
| Data, until the data page opens | `docs/data.md` |
| Starter | `docs/starter.md` |
| OpenRouter | `docs/openrouter.md` |
| GPU pods | `docs/gpu-pod.md` |
| The photo's caption | in `docs/index.md`, beside the photo |
| The site's name, the lines under it, the menu, the buttons' words | the top of `mkdocs.yml` |

## The theme

`theme/main.html` is every page's frame: the masthead with the logo, the bracketed menu and the page.
`theme/css/site.css` is its look. `theme/js/site.js` puts a Copy button on every block of code and runs the Data
page's countdown. `theme/js/logo.js` brings the logo to life now and then: one of its animations, in `theme/logo/`,
each time the pointer comes over it, otherwise one every 5 to 10 seconds, never the same one twice in a row, and none
for visitors whose system asks for less motion. `mkdocs.yml` lists the animations it chooses from. The logo itself,
`theme/logo/face.svg`, is written into every page rather than shown as an image: the browser then draws it as it
draws the animations, which start and end on exactly its pixels.

## The data page

Until the data page opens, at 8:00 in Vienna on Wednesday 16 December 2026, the Data page shows a countdown,
`docs/data.md`. From then on, it shows the README that comes with the data. Before then, the README is nowhere in this
repository or on the site.

- **The data's README** is a secret of the repository, `DATA_README`, gzipped and in base64. GitHub keeps it
  encrypted and passes it only to the workflow's runs, never to a pull request's.
- **`scripts/data_page.py`** copies the site into `build/` and, from the time `data_opens` in `mkdocs.yml` says on,
  puts the README there in place of the countdown. The README must match `data_readme.sha256`; the script prints its
  size and whether it matches, never its text.
- **The workflow** runs three times on the morning of 16 December, from 7:20 in Vienna, since GitHub may start a
  scheduled run late or skip it. Each run waits until `REVEAL_AT`, the same time as `data_opens`, then builds and
  publishes. GitHub Pages lets pages be cached for up to ten minutes.
- **By hand,** the same at any time, which adds the data page only once `REVEAL_AT` has passed:

  ```
  gh workflow run publish.yml --repo glsch/vibe-of-code-site
  ```

- **Now, whatever the time:** a run by hand with `publish_data_now` set to `yes` adds the data page at once. Before
  `REVEAL_AT`, the next build without it, such as a push's, shows the countdown again.

  ```
  gh workflow run publish.yml --repo glsch/vibe-of-code-site -f publish_data_now=yes
  ```

- **Rehearsals** build with the data page whatever the time and publish nothing, and say only whether the site
  builds. With `wait_until`, the run first waits, as on the morning:

  ```
  gh workflow run publish.yml --repo glsch/vibe-of-code-site -f rehearsal=true
  gh workflow run publish.yml --repo glsch/vibe-of-code-site -f rehearsal=true -f wait_until=2026-12-15T18:30:00Z
  ```

- **The secret,** set or replaced from the README, which `gh` reads from the pipe:

  ```
  gzip -9c README.md | base64 | gh secret set DATA_README --repo glsch/vibe-of-code-site
  ```

  When the README changes, `data_readme.sha256` changes with it (`shasum -a 256 README.md`).

## Publishing

`.github/workflows/publish.yml` runs the tests, builds the site with `--strict` and publishes it on GitHub Pages on
every push to `main`, by hand, and on the morning of the session; on a pull request, it only builds. In the
repository's settings, Pages takes its source from "GitHub Actions".

## Licence

The site's texts © 2026 Gleb Schmidt, under the Creative Commons Attribution 4.0 International licence (CC BY 4.0):
see [LICENSE](LICENSE). The photo of Paris, Bibliothèque nationale de France, latin 2316, fol. 87r: Source
gallica.bnf.fr / BnF. The figures are in the public domain, as their holders state. The data page reproduces the
data's README, which states its own terms.
