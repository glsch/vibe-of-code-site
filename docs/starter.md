# Starter

<figure markdown="span">
  ![A drawing from a manuscript](assets/images/starter.gif){ width="125" height="160" }
</figure>

The [starter](https://github.com/IMAFO-DigiLab/vibe-of-code-starter) is a template repository for your team's
project. It gets the data and defines the one command that must start your app, `./run.sh`. Everything else is up to
your team: the design, the structure of the project, the languages, the stack and the framework. Its
[README](https://github.com/IMAFO-DigiLab/vibe-of-code-starter#readme) is the reference; this page is the short
version.

| File | What it does | Change it? |
|---|---|---|
| `fetch.sh` | gets the data into `DATA_HOME` and creates a symlink from `data` | no |
| `run.sh` | the one command: gets the data if it isn't there yet, then runs `start.sh` | no |
| `start.sh` | starts your application | yes: your commands go here |

## Your team's repository

One member of the team makes it: on the starter's page, **Use this template**, then **Create a new repository**,
under their own GitHub account. We recommend:

- **private,** with the teammates added as collaborators (Settings, Collaborators);
- **one repository per team:** at the swap, the other team gets access to it;
- **the data and `.env` stay out of it:** git ignores both, and the data isn't ours to publish.

## Getting the data

Get it before the practical session, ideally at home: the download is fairly large, and the venue's network is
shared. You need a shell with `curl`, `unzip` and `shasum` (or `sha256sum`), which macOS and Linux have; on Windows,
WSL or Git Bash.

1. Copy `.env.example` to `.env`, and fill in the link and the password that the organisers sent:

    ```
    cp .env.example .env
    ```

2. Get the data:

    ```
    ./fetch.sh
    ```

| Version | Command | Download | On the disk once unzipped | Free disk needed while it unzips |
|---|---|---|---|---|
| Full | `./fetch.sh` | 2.9 GB | 3.0 GB | about 6 GB |
| Small: a smaller demo version of the data | `./fetch.sh --small` | 380 MB | 480 MB | under 1 GB |

The data goes into `~/vibe-of-code-data`, and `data` in your project is a link to it, so that another team's project
on the same laptop finds it without downloading it again. Treat it as read-only. `./fetch.sh --check` checks every
file against its checksum.

## Starting your app

```
./run.sh
```

It runs `./fetch.sh` when the data isn't there yet, then `./start.sh`, which comes as a stub: replace its last lines
with the commands that start your app, and have it print where to open it. On the day, the app has to:

- **start with `./run.sh` on a clean laptop** that has the data: whatever it needs beyond the data, `start.sh`
  installs or builds;
- **work offline,** apart from optional calls to a language model;
- **keep secrets out of the repository:** keys and passwords go into `.env`, which git ignores, and `.env.example`
  names them without their values.
