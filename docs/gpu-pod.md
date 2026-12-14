# Your team's GPU pod

<figure markdown="span">
  ![A drawing from a manuscript](assets/images/gpu-pods.gif){ width="215" height="160" }
</figure>

Each team can request one _pod_, a container of its own with a GPU, for the days of the workshop. The exact
specification depends on what is available at the moment, but the pod we aim to provide has one NVIDIA RTX PRO 6000
with 96 GB of GPU memory, 31 CPUs and 188 GB of memory. Each team member who sends a public SSH key can log in to the
pod over SSH as `root`. The organisers have full access to the pods too.

All members of a team can be logged in at the same time, all as `root`, and they share the files, the processes and
the GPU. To keep apart the files, work and processes of different members:

- keep a folder of your own in `/workspace` (e.g. `/workspace/anna`);
- give your tmux sessions names;
- set your git identity per repository (section 4).

**What the pod is for:** building and computing with a GPU, and a place where your coding agent can work. Your
application is still delivered on a laptop: it must start there with `./run.sh`, as the starter's README says. What
it needs from the pod's work has to reach it that way.

Below, `HOST` and `PORT` stand for your pod's address and port. The organisers send them once the pod is set up, as a
line like `ssh root@HOST -p PORT`.

## 1. SSH key

You need an SSH key to log in.

1. Look for an existing key on the laptop you will use: `ls ~/.ssh/*.pub` (macOS, Linux, Windows PowerShell).
2. If you have none, create one, pressing Enter to keep the defaults (a passphrase is recommended):

   ```
   ssh-keygen -t ed25519
   ```

3. Send the organisers your team's name and the contents of `~/.ssh/id_ed25519.pub`. **Send the contents of the file
   ending in `.pub`. Never share the file without `.pub`.**

## 2. Connecting

**From a terminal:** `ssh root@HOST -p PORT`. The first time, answer `yes` when asked whether to trust the host.

**A shortcut:** put this in `~/.ssh/config` on your laptop, with your pod's values:

```
Host vibe-of-code-gpu
    HostName HOST
    Port PORT
    User root
    ForwardAgent yes
```

Then `ssh vibe-of-code-gpu` is enough, and `vibe-of-code-gpu` works in `scp`, `rsync` and editors (VS Code, Cursor,
PyCharm) too. `ForwardAgent yes` lets the pod use your own key for GitHub (section 4). If you have several keys, add
`IdentityFile ~/.ssh/id_ed25519`.

**VS Code or Cursor:** install the "Remote - SSH" extension, run "Remote-SSH: Connect to Host…" from the command
palette and pick `vibe-of-code-gpu`. Open the folder `/workspace`, and install the extensions you need when VS Code
offers them "in SSH: vibe-of-code-gpu": they then run on the pod.

**PyCharm Professional:** Remote Development (JetBrains Gateway), SSH with `HOST`, `PORT` and `root`. PyCharm
Community has no remote development.

## 3. Where things are

| Path | What | Lasts |
| --- | --- | --- |
| `/workspace` | your work: 200 GB | as long as the pod exists, restarts included |
| `/workspace/vibe-of-code-data` | the workshop's data, shared by every repository on the pod | as long as the pod exists |
| `/workspace/.cache/huggingface` | models downloaded from Hugging Face | as long as the pod exists |
| everything else (`/root`, `/tmp`, the system) | 50 GB, including what `pip` installs outside `/workspace` | wiped on a restart |

`/workspace` may be network storage. For work that reads many files fast, a copy on the local disk (e.g.
`cp -r /workspace/vibe-of-code-data/<folder> /root/`) can be quicker, but it doesn't survive a restart.

## 4. Your repository and the data

**Your team's repository,** in `/workspace`. A public one:

```
cd /workspace
git clone https://github.com/OWNER/REPO.git
```

**A private one, with your own key** (nothing stored on the pod): connect with `ForwardAgent yes` (section 2) or
`ssh -A root@HOST -p PORT`, with your GitHub key loaded on your laptop (`ssh-add ~/.ssh/id_ed25519`; on macOS
`ssh-add --apple-use-keychain ~/.ssh/id_ed25519`). Then, on the pod:

```
git clone git@github.com:OWNER/REPO.git
```

While you're connected this way, whoever is root on the pod (your team, the organisers) could use your key too; if
that matters to you, use a token instead.

**A private one, with a token:** on GitHub, Settings, Developer settings, Fine-grained tokens, with access to this
repository only, Contents read and write, and an expiry date. Clone over HTTPS and give the token as the password.
The organisers can read the pod's files, so store no token there that opens anything sensitive, and revoke it after
the workshop.

**Your git identity,** inside the repository, when several members share the pod:

```
git config user.name "Your Name"
git config user.email "you@example.org"
```

**The data is on the pod already,** in `/workspace/vibe-of-code-data`, where it lasts and every repository on the
pod finds it. In your repository, `./fetch.sh` (or `./run.sh`) links it as `data`, without a `.env`:

```
./fetch.sh
```

If the folder is empty (your team asked for a pod without the data), get it as on your laptop: `cp .env.example
.env`, the link and its password from the organisers' mail in `.env`, then `./fetch.sh`. It goes into the same
folder.

## 5. Seeing your application

The pod opens no web ports. To open in your laptop's browser an application that runs on the pod, say on port 8000,
keep a tunnel open in a terminal on your laptop:

```
ssh -N -L 8000:localhost:8000 root@HOST -p PORT
```

and open `http://localhost:8000`. VS Code connected to the pod does this by itself: its "Ports" tab lists what it
forwards. Never open a port to the internet.

## 6. Copying files

`scp` takes the port as `-P` (capital), `ssh` as `-p`.

| To do | Command (on your laptop) |
| --- | --- |
| a file to the pod | `scp -P PORT model.pt root@HOST:/workspace/` |
| a folder to the pod | `scp -P PORT -r results root@HOST:/workspace/` |
| a file from the pod | `scp -P PORT root@HOST:/workspace/results/scores.json .` |
| a folder, resumable, only what changed | `rsync -avP -e "ssh -p PORT" results/ root@HOST:/workspace/results/` |
| with the shortcut | `scp model.pt vibe-of-code-gpu:/workspace/` |

In VS Code, drag files into the explorer, or right-click one and choose Download.

## 7. Python

**Ready to use:** `python3` is Python 3.12 with PyTorch 2.12.1 (CUDA 12.9).

```
python3 -c "import torch; print(torch.cuda.get_device_name(), torch.cuda.mem_get_info())"
```

**Your own environment, keeping that PyTorch,** in `/workspace` so that it survives a restart:

```
python3 -m venv --system-site-packages /workspace/venv
source /workspace/venv/bin/activate
pip install transformers sentence-transformers
```

**Another Python version with pyenv:** building one takes a few minutes.

```
pyenv install 3.11
cd /workspace/project
pyenv local 3.11
python -m venv .venv
source .venv/bin/activate
pip install torch
```

**PyTorch on this GPU:** the RTX PRO 6000 needs PyTorch 2.7 or newer, built for CUDA 12.8 or newer. `pip install
torch` gives such a build; an older version fails with "no kernel image is available".

**Hugging Face:** models download into `/workspace/.cache/huggingface`. For gated models,
`pip install -U huggingface_hub`, then `hf auth login` with a read token.

**Workers and threads:** `os.cpu_count()` and `nproc` report the host's CPUs, not your 31. Use `$POD_CPUS` (set on the
pod) for data loaders, e.g. `num_workers=int(os.environ["POD_CPUS"]) - 1`.

## 8. Your coding agent on the pod

An agent in VS Code connected to the pod runs on the pod; a command-line agent is installed there as on a laptop.
Either way, its login or API key is then stored on the pod, where your team and the organisers are root: prefer a key
with a spending limit, and log out or delete the key at the end. Tell it that the pod has one GPU your team shares.

## 9. Long jobs and Jupyter

**tmux** keeps a job running when you disconnect:

| To do | Keys or command |
| --- | --- |
| start a session | `tmux new -s train` |
| leave it running | `Ctrl-b`, then `d` |
| come back | `tmux attach -t train` |
| list sessions | `tmux ls` |
| scroll | `Ctrl-b`, then `[`; arrows or PgUp; `q` to stop |

Keep a log: `python train.py 2>&1 | tee /workspace/train.log`.

**Notebooks:** the simplest is VS Code over Remote-SSH (section 2). For JupyterLab in your browser, start it on the
pod, inside tmux:

```
jupyter lab --no-browser --allow-root --port 8888 --notebook-dir /workspace
```

then, on your laptop, `ssh -N -L 8888:localhost:8888 root@HOST -p PORT`, and open the
`http://localhost:8888/lab?token=…` link Jupyter printed.

## 10. Checking the machine

| What | Command |
| --- | --- |
| system | `hostname`, `cat /etc/os-release`, `uname -r` |
| your CPUs | `echo $POD_CPUS` (`nproc` shows the host's) |
| your memory, used and limit | `cat /sys/fs/cgroup/memory.current /sys/fs/cgroup/memory.max` (`free` shows the host's) |
| processes | `htop` |
| GPU | `nvidia-smi`; live: `nvtop` or `watch -n 2 nvidia-smi` |
| GPU, compact, every 5 s | `nvidia-smi --query-gpu=memory.used,memory.total,utilization.gpu --format=csv -l 5` |
| your disk use | `du -sh /workspace` (your limit is 200 GB; `df` shows the whole shared storage) |
| the biggest folders | `du -sh /workspace/* | sort -h` |
| the system disk (50 GB) | `df -h /` |

## 11. Costs

A pod costs about $2.70 an hour, about $65 for 24 hours. Only the organisers see the costs, but you can work it out
from the running time:

```
ps -o etimes= -p 1 | awk '{ printf "running for %.1f h: about $%.0f at $2.70/h\n", $1 / 3600, $1 / 3600 * 2.70 }'
```

## 12. Good practice and troubleshooting

- Push your code often and copy out your results: the pod is deleted after the workshop.
- The GPU is your team's: agree who runs what. `nvidia-smi` shows which processes hold memory.
- No web services open to the internet: use SSH tunnels (section 5).
- Ask the organisers before anything that would restart the pod.

| You see | What to do |
| --- | --- |
| `Permission denied (publickey)` | your key isn't the one you sent: `ssh -i ~/.ssh/id_ed25519 …`, or send the right `.pub` |
| `Connection refused`, or a timeout | the pod was restarted or replaced: ask the organisers for its current line |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | `ssh-keygen -R "[HOST]:PORT"`, then connect again |
| `git@github.com: Permission denied` | connect with `ssh -A` (or `ForwardAgent yes`), after `ssh-add` on your laptop |
| `./fetch.sh` says "no link" | copy `.env.example` to `.env` and fill in the link and password from the mail, as on your laptop |
| `no kernel image is available` | PyTorch too old for this GPU: 2.7 or newer, CUDA 12.8 or newer |
| `CUDA out of memory` | `nvidia-smi` for other processes (a teammate's job, an idle notebook), `kill PID`; a smaller batch |
| `No space left on device` | the 50 GB system disk is full: move caches and environments to `/workspace`; `du -sh /root/.cache` |
| a job slow, CPUs at 100% | too many workers or threads: at most `$POD_CPUS` |
