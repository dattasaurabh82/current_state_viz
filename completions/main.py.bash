# Bash completion for main.py of current_state_viz.
# Switch on: source this file from ~/.bashrc. See README.md in this folder.

_current_state_viz() {
    local cur prev cmd i w opts used repo y
    COMPREPLY=()
    cur="${COMP_WORDS[COMP_CWORD]}"
    prev=""
    [ "$COMP_CWORD" -gt 0 ] && prev="${COMP_WORDS[COMP_CWORD-1]}"

    # the command is the first word after main.py that does not start with a dash
    cmd=""
    for ((i = 1; i < COMP_CWORD; i++)); do
        w="${COMP_WORDS[i]}"
        case "$w" in
            build|check|preview) cmd="$w"; break ;;
        esac
    done

    if [ -z "$cmd" ]; then
        case "$cur" in
            -*) COMPREPLY=($(compgen -W "--help -h" -- "$cur")) ;;
            *) COMPREPLY=($(compgen -W "build check preview" -- "$cur")) ;;
        esac
        return 0
    fi

    # a value is expected after these
    case "$prev" in
        --year)
            # year folders of the repo: four digits and a report.toml
            repo="."
            case "${COMP_WORDS[0]}" in
                */*) repo="$(dirname "${COMP_WORDS[0]}")" ;;
            esac
            for y in "$repo"/[0-9][0-9][0-9][0-9]; do
                [ -f "$y/report.toml" ] && COMPREPLY+=("$(basename "$y")")
            done
            COMPREPLY=($(compgen -W "${COMPREPLY[*]}" -- "$cur"))
            return 0
            ;;
        --window-first-day|--window-last-day|--audio-seconds-per-day|--audio-slice-from-second|--preview-port)
            return 0
            ;;
    esac

    case "$cmd" in
        build) opts="--year --window-first-day --window-last-day --source-reuse-downloads --audio-seconds-per-day --audio-slice-from-second --audio-skip --help" ;;
        check) opts="--year --help" ;;
        preview) opts="--year --preview-port --help" ;;
    esac

    # offer only what is not on the line yet
    used=" "
    for ((i = 1; i < ${#COMP_WORDS[@]}; i++)); do
        [ "$i" -eq "$COMP_CWORD" ] && continue
        used="$used${COMP_WORDS[i]} "
    done
    local left=""
    for w in $opts; do
        case "$used" in *" $w "*) continue ;; esac
        # --audio-skip and the two other audio arguments exclude each other
        case "$w" in
            --audio-skip)
                case "$used" in *" --audio-seconds-per-day "*|*" --audio-slice-from-second "*) continue ;; esac ;;
            --audio-seconds-per-day|--audio-slice-from-second)
                case "$used" in *" --audio-skip "*) continue ;; esac ;;
        esac
        left="$left $w"
    done
    COMPREPLY=($(compgen -W "$left" -- "$cur"))
    return 0
}

complete -F _current_state_viz ./main.py
complete -F _current_state_viz main.py
