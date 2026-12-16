#!/bin/sh
set -eu
cd "$1"
stage=$PWD
. "$stage/mounts.sh"
mode=$2
unit=nac-carplay-sidebar-picking.service
unit_file=etc/systemd/system/$unit
unit_link=etc/systemd/system/multi-user.target.wants/$unit
directory=/opt/nac-carplay-fullscreen
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket

event() { printf 'NAC_STATUS %s\n' "$1" >&2; }
digest() { sha256sum "$1" | cut -d ' ' -f 1; }
actual() {
    if [ -f "/$1" ] && [ ! -L "/$1" ]; then
        digest "/$1"
    elif [ ! -e "/$1" ] && [ ! -L "/$1" ]; then
        printf '%s\n' absent
    else
        event UNEXPECTED_TYPE
        return 1
    fi
}
link_state() {
    if [ -L "/$unit_link" ] && [ "$(readlink "/$unit_link")" = "../$unit" ]; then
        printf '%s\n' enabled
    elif [ ! -e "/$unit_link" ] && [ ! -L "/$unit_link" ]; then
        printf '%s\n' disabled
    else
        event UNEXPECTED_SERVICE
        return 1
    fi
}

[ "$(id -u)" = 0 ]
display_mode=$(cat /sys/class/graphics/fb0/mode)
case "$display_mode" in U:1920x720*) event PANEL_OK ;; *) event UNSUPPORTED_PANEL; exit 2;; esac
if ! root_mount=$(detect_root_mount any); then
    printf 'Root mount (source type options): %s\n' "$(mount_entry / /proc/mounts || true)" >&2
    event ROOT_MOUNT_MISMATCH
    exit 2
fi
read -r root_device root_fs root_mode <<EOF
$root_mount
EOF
if ! verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip ro; then
    printf 'Datastore mount (source type options): %s\n' "$(mount_entry /mnt/mmc_ovip /proc/mounts || true)" >&2
    event MEDIA_MOUNT_MISMATCH
    exit 2
fi
if [ "$root_mode" = rw ]; then
    event ROOT_ALREADY_RW
else
    event READ_ONLY
fi
if [ "$(readlink -f /media/datastore)" != "$(readlink -f /mnt/mmc_ovip/media/datastore)" ]; then
    event DATASTORE_MISMATCH
    exit 2
fi
if [ -L "$directory" ] || { [ -e "$directory" ] && [ ! -d "$directory" ]; }; then
    event UNEXPECTED_TYPE
    exit 2
fi
# Bind mounts can hide the disk versions from the preflight.
while read -r _target _perms _hash _allowed; do
    if awk -v n="/$_target" -v m="/mnt/mmc_ovip/$_target" '$2==n || $2==m { found=1 } END {exit !found}' /proc/mounts; then
        event TEST_OVERLAY
        exit 2
    fi
done < profile.tsv

snapshot() {
    : > before.tsv
    set --
    while read -r target perms expected allowed; do
        old=$(actual "$target")
        case ",$allowed,$expected," in
            *,"$old",*) ;;
            *) event UNSUPPORTED_VERSION; return 1 ;;
        esac
        [ "$(digest "$stage/payload/$target")" = "$expected" ]
        printf '%s %s\n' "$target" "$old" >> before.tsv
        if [ "$old" != absent ]; then set -- "$@" "$target"; fi
    done < profile.tsv
    link_state > before-link
    if [ -d "$directory" ]; then echo present; else echo absent; fi > before-dir
    tar -cf backup.tar -C / "$@"
}

case "$mode" in
    check|backup)
        snapshot
        installed=0
        pending_count=0
        while read -r target perms after allowed; do
            old=$(awk -v p="$target" '$1==p {print $2}' before.tsv)
            if [ "$old" = "$after" ]; then
                installed=$((installed + 1))
            else
                pending_count=$((pending_count + 1))
            fi
        done < profile.tsv
        printf '%s %s %s\n' "$installed" "$pending_count" "$(cat before-link)"
        exit
        ;;
    install|restore) ;;
    *) exit 2 ;;
esac

# A second deployment must not interleave its writes or rollback.
lock=/tmp/nac-fullscreen-install.lock
root_writable=0
media_writable=0
committed=0
stopped=0
pending=
: > changed.tsv
mkdir original
tar -xf backup.tar -C original
prior_link=$(link_state)
if [ -d "$directory" ]; then prior_dir=present; else prior_dir=absent; fi

replace() {
    source_file=$1
    file=$2
    perms=$3
    metadata=$4
    pending=$(mktemp "$file.nac-XXXXXX") || return 1
    if [ "$metadata" = preserve ]; then
        cp -p "$file" "$pending" &&
        cat "$source_file" > "$pending" || return 1
    else
        cp -p "$source_file" "$pending" || return 1
    fi
    if [ "$perms" != preserve ]; then chmod "$perms" "$pending" || return 1; fi
    cmp -s "$source_file" "$pending" && mv -f "$pending" "$file" || return 1
    pending=
}

set_link() {
    if [ "$1" = enabled ]; then
        if [ ! -L "/$unit_link" ]; then ln -s "../$unit" "/$unit_link"; fi
    elif [ -L "/$unit_link" ]; then
        rm -f "/$unit_link"
    fi
}

restore_previous() {
    while read -r file perms old; do
        if [ "$mode" = restore ]; then
            if [ ! -d "$(dirname "/$file")" ]; then mkdir -p "$(dirname "/$file")" || return 1; fi
            if [ -f "/$file" ]; then metadata=preserve; else metadata=payload; fi
            replace "$stage/payload/$file" "/$file" "$perms" "$metadata" || return 1
        elif [ "$old" = absent ]; then
            rm -f "/$file" || return 1
        else
            replace "$stage/original/$file" "/$file" preserve original || return 1
        fi
    done < changed.tsv
    if [ "$root_writable" -eq 1 ]; then
        set_link "$prior_link" || return 1
        if [ "$prior_dir" = absent ] && [ -d "$directory" ]; then rmdir "$directory" || return 1; fi
    fi
}

cleanup() {
    status=$?
    trap - EXIT HUP INT TERM
    if [ -n "$pending" ]; then rm -f "$pending" || status=2; fi
    if [ "$status" -ne 0 ] && [ "$committed" -eq 0 ] &&
       { [ "$root_writable" -eq 1 ] || [ "$media_writable" -eq 1 ]; }; then
        if restore_previous; then event ROLLED_BACK; else event ROLLBACK_FAILED; status=2; fi
    fi
    sync
    if [ "$media_writable" -eq 1 ]; then
        mount -o remount,ro /dev/mmcblk1p2 /mnt/mmc_ovip &&
        verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip ro &&
        event MEDIA_RO || status=2
    fi
    if [ "$root_writable" -eq 1 ] && [ "$root_mode" = ro ]; then
        remount_root ro && verify_root_mount ro &&
        event ROOT_RO || status=2
    elif [ "$root_writable" -eq 1 ]; then
        verify_root_mount rw || status=2
    fi
    if [ "$stopped" -eq 1 ]; then
        event SERVICES_START
        systemctl daemon-reload &&
        systemctl start oip-pi-dipo.service &&
        systemctl start ovip-sys-conn-carplayapplication.service || status=2
        if [ -f "/$unit_file" ]; then systemctl start "$unit" || status=2; fi
    fi
    rmdir "$lock" || status=2
    exit "$status"
}
mkdir "$lock" || { event DEPLOYMENT_BUSY; exit 2; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

: > pending.tsv
while read -r target perms after allowed; do
    old=$(awk -v p="$target" '$1==p {print $2}' before.tsv)
    [ -n "$old" ]
    case ",$allowed,$after," in *,"$old",*) ;; *) exit 2;; esac
    if [ "$old" != absent ]; then [ "$(digest "$stage/original/$target")" = "$old" ]; fi
    current=$(actual "$target")
    if [ "$mode" = install ]; then
        [ "$current" = "$old" ] || { event CHANGED_SINCE_BACKUP; exit 2; }
        [ "$(digest "$stage/payload/$target")" = "$after" ] || exit 2
        desired=$after
    else
        if [ "$current" != "$after" ] && [ "$current" != "$old" ]; then
            event CHANGED_SINCE_BACKUP
            exit 2
        fi
        if [ "$current" != "$old" ]; then
            [ "$(digest "$stage/payload/$target")" = "$current" ] || exit 2
        fi
        desired=$old
    fi
    if [ "$current" != "$desired" ]; then printf '%s %s %s\n' "$target" "$perms" "$old" >> pending.tsv; fi
done < profile.tsv

if [ "$mode" = install ]; then
    [ "$prior_link" = "$(cat before-link)" ]
    next_link=enabled
else
    next_link=$(cat before-link)
    [ "$prior_link" = enabled ] || [ "$prior_link" = "$next_link" ] ||
        { event CHANGED_SINCE_BACKUP; exit 2; }
fi
if [ ! -s pending.tsv ] && [ "$prior_link" = "$next_link" ]; then
    event UP_TO_DATE
    exit
fi

stopped=1
event SERVICES_STOP
if [ -f "/$unit_file" ]; then systemctl stop "$unit"; fi
systemctl stop ovip-sys-conn-carplayapplication.service oip-pi-dipo.service
verify_root_mount "$root_mode" || { event ROOT_MOUNT_MISMATCH; exit 2; }
if [ "$root_mode" = ro ]; then
    event ROOT_RW
    remount_root rw
    root_writable=1
    verify_root_mount rw
else
    root_writable=1
fi
if grep -q '^media/' pending.tsv; then
    event MEDIA_RW
    mount -o remount,rw /dev/mmcblk1p2 /mnt/mmc_ovip
    media_writable=1
    verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip rw
fi

if [ "$mode" = install ] && [ ! -d "$directory" ]; then mkdir -m 755 "$directory"; fi
if [ "$next_link" = disabled ]; then set_link disabled; fi
if [ "$mode" = install ]; then event WRITE; else event RESTORE; fi
while read -r target perms old; do
    printf '%s %s %s\n' "$target" "$perms" "$old" >> changed.tsv
    if [ "$mode" = install ]; then
        if [ "$old" = absent ]; then metadata=payload; else metadata=preserve; fi
        replace "$stage/payload/$target" "/$target" "$perms" "$metadata"
    elif [ "$old" = absent ]; then
        rm -f "/$target"
    else
        replace "$stage/original/$target" "/$target" preserve original
    fi
done < pending.tsv
set_link "$next_link"
if [ "$next_link" = enabled ]; then event TOUCH_ENABLED; else event TOUCH_DISABLED; fi
if [ "$mode" = restore ] && [ "$(cat before-dir)" = absent ] && [ -d "$directory" ]; then rmdir "$directory"; fi
while read -r target perms after allowed; do
    if [ "$mode" = restore ]; then after=$(awk -v p="$target" '$1==p {print $2}' before.tsv); fi
    [ "$(actual "$target")" = "$after" ]
done < profile.tsv
committed=1
event WRITE_VERIFIED
