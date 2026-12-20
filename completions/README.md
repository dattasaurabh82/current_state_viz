# Completions

Tab completion for [main.py](../main.py) in bash and zsh. Fish is not covered.

| File Name | Highlights | Why it matters |
|---|---|---|
| [main.py.bash](main.py.bash) | Plain `complete -F`, no other file needed | Bash completion for `./main.py` and `main.py` |
| [_main.py](_main.py) | `#compdef`, `_arguments`, help text as description | Zsh completion for `./main.py` and `main.py` |

## What it completes

- **Commands:** `build`, `check`, `preview`.
- **Arguments:** for each command only its own arguments, as listed by `./main.py <command> --help`.
- **Years:** after `--year` we get the folders of the repo that have four digits and a `report.toml`.
- **Dates, seconds and ports:** nothing is offered, we type them.
- **Used arguments:** an argument already on the line is not offered again.
- **Audio:** `--audio-skip` and the two other audio arguments hide each other, as in the tool.

## Switch it on in bash

Add this line to `~/.bashrc`, with the path of this repo:

```bash
source ~/Documents/Projects/current_state_viz/completions/main.py.bash
```

Open a new terminal. Then `./main.py b` and Tab gives `build`.

## Switch it on in zsh

Add these lines to `~/.zshrc`, with the path of this repo. The `fpath` line has to come before `compinit`.

```bash
fpath=(~/Documents/Projects/current_state_viz/completions $fpath)
autoload -Uz compinit && compinit
```

Open a new terminal. If zsh does not know the command yet, delete the cache once and open another terminal:

```bash
rm -f ~/.zcompdump*
```

## After a change to the arguments

The lists of arguments are written by hand in both files. When [main.py](../main.py) gets, loses or renames an argument, we change both files and test them again. The commands and arguments are described in [TOOL.md](../docs/TOOL.md#arguments).
