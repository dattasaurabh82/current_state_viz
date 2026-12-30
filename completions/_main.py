#compdef main.py ./main.py
# Zsh completion for main.py of current_state_viz.
# Switch on: put this folder on fpath before compinit. See README.md in this folder.

_current_state_viz_years() {
    local repo="." y
    local -a years
    [[ $words[1] == */* ]] && repo="${words[1]:h}"
    for y in $repo/[0-9][0-9][0-9][0-9](N/); do
        [[ -f $y/report.toml ]] && years+=("${y:t}")
    done
    compadd -a years
}

_current_state_viz() {
    local context state state_descr line
    typeset -A opt_args
    local -a common
    common=('(- *)'{-h,--help}'[show the help and exit]')

    _arguments -C \
        '1: :->command' \
        '*:: :->args'

    case $state in
        command)
            local -a commands
            commands=(
                'build:fetch the year, write data.json and year.mp3, copy the template, draw the tote print'
                'check:test a built year folder, changes nothing'
                'preview:serve the year folder on this Mac'
            )
            _describe -t commands 'command' commands
            ;;
        args)
            case $line[1] in
                build)
                    _arguments \
                        $common \
                        '--year[the year to make, for example 2026]:year:_current_state_viz_years' \
                        '--window-first-day[first day shown (default: first day with a news file)]:day (YYYY-MM-DD): ' \
                        '--window-last-day[last day shown (default: last day with data)]:day (YYYY-MM-DD): ' \
                        '--source-reuse-downloads[use the files already downloaded, do not ask Dropbox again]' \
                        '(--audio-skip)--audio-seconds-per-day[length of each day in the year audio (default 1.0)]:seconds: ' \
                        '(--audio-skip)--audio-slice-from-second[where in each 30 second piece the slice starts (default 10)]:second: ' \
                        '(--audio-seconds-per-day --audio-slice-from-second)--audio-skip[build without the year audio, the page hides the play row]'
                    ;;
                check)
                    _arguments \
                        $common \
                        '--year[the year to check]:year:_current_state_viz_years'
                    ;;
                preview)
                    _arguments \
                        $common \
                        '--year[the year to serve]:year:_current_state_viz_years' \
                        '--preview-port[port (default 8000)]:port: '
                    ;;
            esac
            ;;
    esac
}

_current_state_viz "$@"
