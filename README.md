# Learning with Claude

Lessons Claude writes for me after we work through something together: what we did, in the order we did it, with every command, its exact output, and what it means. The goal is that next time I can do it myself.

Each folder is one lesson.

- [HP Color LaserJet CP1215 on macOS](HP-CP1215/): CUPS, foomatic, Ghostscript.
- [Can cims run a program?](cims-CGI/): static files, POST, CGI.
- [Networking](networking/): the tailnet, direct paths and relays, private addresses; a smart plug on the LAN; sharing one machine, Funnel, and Cloudflare WARP as a proxy beside Tailscale.
- [Where should an app keep its files?](XDG-base-dirs/): dot folders, the XDG base directories, a home for eink's data.
- [How I work with Claude](working-with-claude/): one home per project, shared Claude and Codex instructions and memory, PARA in Dropbox, and local codex-ui builds.
- [Three harnesses, one set of rules](working-with-agents/): what Codex and OpenCode read from Claude's files, the per-harness differences in transcripts and closing, and the minimal agreement for all three.
- [One figure file, several cached pictures](tikz-externalisation/): TikZ caches by name and source text, not by flag, so each variant needs its own name.
- [Two names for one file](links/): hard links and symbolic links, `du` and how `uv` shares packages between environments.
- [Local coding: OpenCode on the Mac, the model on AlfSPARK](local-coding/): vLLM in a container on the Spark, an SSH tunnel over the tailnet, OpenCode reading the same Claude rules.
- [AlfDROID](alfdroid/): a OnePlus 6 as an always-on server on the tailnet, Debian in Termux.
- [Self-hosting](self-hosting/): my music after Spotify, from exporting the playlists through Lidarr, Soularr, and slskd to Navidrome and Cassette, and what runs where on AlfDROID.
- [Radio](radio/): eight stations in the Mac's terminal and on the iPhone, three minutes behind live from AlfDROID's tapes over HLS.
- [Taskwarrior](taskwarrior/): who waits on whom, with one task list for both Macs, an owner for each task, PARA projects with lessons as `<project>.lesson`, and Tab completion.
- [Garden](garden/): stepping stones on gravel between three raised beds, the drip pipe, where the rain goes, and measuring the ground's height with two poles and a board.
- [Sealed pour adapter](soda-pour-adapter/): pouring sparkling water from an upside-down bottle that stays closed, with the section drawing, the parts to print, the parts to buy, and a 3D animation of the assembly.
- [What is on Muse's machine?](muse-vm/): the folders of the Muse VM, their sizes, and the clones of my own repositories that live there.

## Building

Lessons are LaTeX. Run `./install.sh` once per Mac first: it fetches and runs alfdoc's own installer, which clones or updates the shared style at `~/Library/texmf/tex/latex/alfdoc/`, where the build finds it. From the root, `make build networking` runs `latexmk` in that lesson's folder; the PDF lands in its `build/`, named after the folder (`networking/build/networking.pdf`). A lesson also answers to its short key in `.keys` (`make build net`, or just `make net`). `make list` names the lessons with their keys, `make help` the commands. Shared colours, boxes and rules come from [alfdoc](https://github.com/Atcold/alfdoc), which `alfdoc.pl` finds or fetches.
