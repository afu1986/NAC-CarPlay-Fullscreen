#!/bin/sh
set -eu

directory=/opt/nac-carplay-fullscreen
marker=/run/nac-carplay-hide-sidebars
gate=/run/nac-aa-foreground-safe
backdrop_marker=/run/nac-carplay-sidebar-background

hmi_pid() {
    ps | awk '$5 == "/usr/bin/ovip/HMIInternalApplication/HMIInternalAppl" ||
        $5 == "/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication" {
            print $1; exit
        }'
}

set_threshold() {
    timeout -t 3 "$directory/sidebar-picking" "$1" "$2"
}

restore() {
    rm -f "$marker" "$backdrop_marker" "$gate"
    pid=$(hmi_pid)
    if [ -n "$pid" ]; then
        set_threshold "$pid" 0
    fi
}

if [ "${1:-}" = restore ]; then
    restore
    exit
fi

umask 022
rm -f "$marker" "$backdrop_marker" "$gate"
runtime=$(mktemp -d /tmp/nac-carplay-picker.XXXXXX)
producer=
cleanup() {
    trap - EXIT
    rm -f "$marker" "$backdrop_marker" "$gate"
    if [ -n "$producer" ]; then
        kill "$producer" 2>/dev/null || :
        wait "$producer" 2>/dev/null || :
    fi
    restore || :
    rm -f "$runtime/events"
    rmdir "$runtime"
}

trap cleanup EXIT
trap 'exit 0' HUP INT TERM
mkfifo "$runtime/events"
"$directory/foreground-stream.sh" "$runtime" > "$runtime/events" &
producer=$!
exec 3<"$runtime/events"

applied=
wanted=0
refresh_in=0
while read -r -t 8 event <&3; do
    case "$event" in
        HIDE)
            wanted=1
            if [ ! -f "$marker" ]; then
                : > "$marker"
            fi
            ;;
        SHOW)
            wanted=0
            rm -f "$marker"
            ;;
        AA_GATE\ *)
            record=${event#AA_GATE }
            stage=$(mktemp /run/nac-aa-gate.XXXXXX)
            if ! { printf '%s\n' "$record" > "$stage" && mv -f "$stage" "$gate"; }; then
                rm -f "$stage" "$gate"
                exit 1
            fi
            continue
            ;;
        BACKDROP_ON)
            if [ ! -f "$backdrop_marker" ]; then
                : > "$backdrop_marker"
            fi
            continue
            ;;
        BACKDROP_OFF)
            rm -f "$backdrop_marker"
            continue
            ;;
        READY) applied= ;;
        PULSE)
            # A compositor surface can attach again after the initial success.
            if [ "$wanted" -eq 1 ] && [ "$refresh_in" -gt 0 ]; then
                refresh_in=$((refresh_in - 1))
            fi
            ;;
        *) continue ;;
    esac
    if [ "$applied" = "$wanted" ]; then
        [ "$wanted" -eq 1 ] && [ "$refresh_in" -eq 0 ] || continue
    fi
    pid=$(hmi_pid)
    if [ -n "$pid" ] && set_threshold "$pid" "$wanted"; then
        if [ "$applied" != "$wanted" ]; then
            printf 'Sidebar picking threshold %s applied to HMI PID %s (%s)\n' "$wanted" "$pid" "$event"
        fi
        applied=$wanted
        refresh_in=3
    fi
done
exit 1
