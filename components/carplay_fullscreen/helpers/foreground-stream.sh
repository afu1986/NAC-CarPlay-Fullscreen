#!/bin/sh
set -eu

started=$(date '+%Y/%m/%d %H:%M:%S')
latest_log() {
    ls -t /tmp/dltoffline/*.dlt 2>/dev/null | head -1
}

follow_latest() {
    watcher=
    trap 'if [ -n "$watcher" ]; then kill "$watcher" 2>/dev/null || :; fi' EXIT
    trap 'exit 0' HUP INT TERM
    while :; do
        current=$(latest_log)
        if [ -z "$current" ]; then
            sleep 1
            continue
        fi
        dlt-convert -w -a "$current" 2>/dev/null &
        watcher=$!
        while kill -0 "$watcher" 2>/dev/null; do
            [ "$(latest_log)" = "$current" ] || break
            sleep 1
        done
        kill "$watcher" 2>/dev/null || :
        wait "$watcher" 2>/dev/null || :
        watcher=
        sleep 1
    done
}

follow_latest | awk -v started="$started" '
    ($2 " " substr($3,1,8)) <= started {next}
    $3 ~ /^[0-9][0-9]:[0-9][0-9]:[0-9][0-9]\./ {
        second = substr($3,1,8)
        if (second != last_second) {
            print "PULSE"
            fflush()
            last_second = second
        }
    }
    /CarP HMI-.*HMIAdaptor::sltMainScreenVisible\(bool\)/ {
        if ($0 ~ /visible = +TRUE/) { print "VISIBLE"; fflush() }
        if ($0 ~ /visible = +FALSE/) { print "HIDDEN"; fflush() }
        next
    }
    /UIAP FWKT.*CCarouselHandler::getCurrentApp\(\)/ {
        if ($0 ~ /"INTERNET_0008"/) print "APP_CARPLAY";
        else print "APP_OEM";
        fflush()
    }
'
