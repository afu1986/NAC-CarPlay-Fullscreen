#!/bin/sh
set -eu

directory=$(dirname "$0")
raw=$1/raw-dlt
watcher=
reader=

cleanup() {
    trap - EXIT
    if [ -n "$watcher" ]; then
        kill "$watcher" 2>/dev/null || :
        wait "$watcher" 2>/dev/null || :
    fi
    if [ -n "$reader" ]; then
        kill "$reader" 2>/dev/null || :
        wait "$reader" 2>/dev/null || :
    fi
    rm -f "$raw"
}

trap cleanup EXIT
trap 'exit 0' HUP INT TERM
mkfifo "$raw"
awk -f "$directory/sidebar-state.awk" < "$raw" &
reader=$!
exec 4>"$raw"

latest_log() {
    ls -t /tmp/dltoffline/*.dlt 2>/dev/null | head -1
}

# Offline logs live on tmpfs. Replay older files from this boot on a late start.
# The newest file is replayed by the live follower below.
while [ -z "$(latest_log)" ] && kill -0 "$reader" 2>/dev/null; do
    sleep 1
done
initial=$(latest_log)
for past in /tmp/dltoffline/*.dlt; do
    [ -f "$past" ] || continue
    [ "$past" = "$initial" ] && break
    dlt-convert -a "$past" >&4 2>/dev/null || :
done

while kill -0 "$reader" 2>/dev/null; do
    current=$(latest_log)
    if [ -z "$current" ]; then
        sleep 1
        continue
    fi
    dlt-convert -w -a "$current" >&4 2>/dev/null &
    watcher=$!
    next=
    while kill -0 "$watcher" 2>/dev/null && kill -0 "$reader" 2>/dev/null; do
        next=$(latest_log)
        [ "$next" = "$current" ] || break
        sleep 1
    done
    kill "$watcher" 2>/dev/null || :
    wait "$watcher" 2>/dev/null || :
    watcher=
    # A ready successor can be opened immediately. Keep the backoff if the
    # converter failed or the directory temporarily has no log.
    if [ -z "$next" ] || [ "$next" = "$current" ]; then
        sleep 1
    fi
done
exit 1
