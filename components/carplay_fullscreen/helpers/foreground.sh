#!/bin/sh
set -eu

directory=$(dirname "$0")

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
    pid=$(hmi_pid)
    if [ -n "$pid" ]; then
        set_threshold "$pid" 0
    fi
}

if [ "${1:-}" = restore ]; then
    restore
    exit
fi

runtime=$(mktemp -d /tmp/nac-carplay-picker.XXXXXX)
producer=
cleanup() {
    trap - EXIT
    if [ -n "$producer" ]; then
        kill "$producer" 2>/dev/null || :
    fi
    restore || :
    rm -f "$runtime/events"
    rmdir "$runtime"
}
trap cleanup EXIT
trap 'exit 0' HUP INT TERM
mkfifo "$runtime/events"
"$directory/foreground-stream.sh" > "$runtime/events" &
producer=$!
exec 3<"$runtime/events"

applied=
last_pid=
app=oem
visible=unknown
while :; do
    if ! read -r -t 5 event <&3; then
        app=oem
        visible=unknown
        event=STALE
        if ! kill -0 "$producer" 2>/dev/null; then
            exit 1
        fi
    fi
    case "$event" in
        APP_CARPLAY) app=carplay ;;
        APP_OEM) app=oem ;;
        VISIBLE) visible=yes; app=carplay ;;
        HIDDEN) visible=no; app=oem ;;
        STALE|PULSE) ;;
        *) continue ;;
    esac
    wanted=0
    if [ "$app" = carplay ] && [ "$visible" != no ]; then
        wanted=1
    fi
    pid=$(hmi_pid)
    if [ "$applied" = "$wanted" ] && [ "$last_pid" = "$pid" ]; then
        continue
    fi
    if [ -n "$pid" ] && set_threshold "$pid" "$wanted"; then
        applied=$wanted
        last_pid=$pid
        printf 'Sidebar picking threshold %s applied to HMI PID %s (%s)\n' "$wanted" "$pid" "$event"
    fi
done
