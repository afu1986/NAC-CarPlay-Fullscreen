#!/bin/sh
set -eu
cd "$1"
stage=$PWD
. "$stage/mounts.sh"
mode=$2
info_path=media/datastore/ui/HMIApplications/Swl/qml/SwlHMILib
manage_info=0
if grep -q "^$info_path/UPDATE_0122SkinLogic.qml " profile.tsv; then manage_info=1; fi
unit=nac-carplay-sidebar-picking.service
unit_file=etc/systemd/system/$unit
unit_link=etc/systemd/system/multi-user.target.wants/$unit
directory=/opt/nac-carplay-fullscreen
manage_sidebar=0
if grep -q "^$unit_file " profile.tsv; then manage_sidebar=1; fi
multi_user_dropin=/etc/systemd/system/multi-user.target.d
aa_unit=nac-aa-auto-open.service
aa_app=ovip-sys-connsrv-androidauto.service
aa_player=oip-pi-androidauto.service
manage_aa=0
if grep -q '^usr/bin/conn_AndroidAutoProjection.out ' profile.tsv; then manage_aa=1; fi
aa_usb_rule=etc/udev/rules.d/91-nac-aa-usb.rules
manage_aa_usb=0
if grep -q "^$aa_usb_rule " profile.tsv; then manage_aa_usb=1; fi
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
shared_info() {
    case "$1" in "$info_path"/UPDATE_012[26]SkinLogic.qml) return 0 ;; esac
    return 1
}
module_remains_after_restore() {
    # Selected markers use their backed-up state. Other modules keep their current state.
    # Include already installed modules and this transaction's backed-up marker.
    set -- "$info_path/NacModule-02-fullscreen.txt" "/$info_path"/NacModule-*.txt
    for marker do
        target=${marker#/}
        case "$target" in *\**) continue ;; esac
        previous=$(awk -v p="$target" '$1==p {print $2}' before.tsv)
        if [ -z "$previous" ]; then previous=$(actual "$target") || return 2; fi
        if [ "$previous" != absent ]; then return 0; fi
    done
    return 1
}
link_state() {
    if [ "$manage_sidebar" -eq 0 ]; then
        printf '%s\n' disabled
        return
    fi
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
if [ "$manage_info" -eq 1 ]; then
    if [ -e /etc/systemd/system/nac-vehicle-monitor.service ] ||
       [ -L /etc/systemd/system/nac-vehicle-monitor.service ]; then
        event SYSTEM_INFO_EXPERIMENT
        exit 2
    fi
fi
if [ "$manage_aa" -eq 1 ]; then
    if [ ! -x /usr/bin/dbus-send ] || [ ! -x /usr/bin/dlt-convert ] ||
       [ ! -f "/etc/systemd/system/$aa_app" ] || [ ! -f "/etc/systemd/system/$aa_player" ]; then
        event ANDROID_AUTO_SOURCE_MISMATCH
        exit 2
    fi
    if [ "$manage_aa_usb" -eq 1 ] &&
       { [ ! -x /usr/bin/udevadm ] || [ ! -x /usr/bin/flock ] ||
         [ ! -d /etc/udev/rules.d ] || [ -L /etc/udev/rules.d ]; }; then
        event ANDROID_AUTO_SOURCE_MISMATCH
        exit 2
    fi
    if [ -e "/run/systemd/system/$aa_unit" ] || [ -L "/run/systemd/system/$aa_unit" ] ||
       [ -e /run/nac-aa-usb-experiment ]; then
        event ANDROID_AUTO_EXPERIMENT
        exit 2
    fi
fi
if [ "$manage_aa" -eq 1 ]; then
    if [ -L "$multi_user_dropin" ] || { [ -e "$multi_user_dropin" ] && [ ! -d "$multi_user_dropin" ]; }; then
        event UNEXPECTED_TYPE
        exit 2
    fi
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
        if shared_info "$target"; then
            [ "$(digest "$stage/stock/$target")" = "${allowed%%,*}" ]
        fi
        printf '%s %s\n' "$target" "$old" >> before.tsv
        if [ "$old" != absent ]; then set -- "$@" "$target"; fi
    done < profile.tsv
    link_state > before-link
    if [ -d "$directory" ]; then echo present; else echo absent; fi > before-dir
    if [ "$#" -gt 0 ]; then
        tar -cf backup.tar -C / "$@"
    else
        dd if=/dev/zero of=backup.tar bs=512 count=2 2>/dev/null
    fi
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
    install) printf '%s\n' "$root_mode" ;;
    restore) ;;
    *) exit 2 ;;
esac

# A second deployment must not interleave its writes or rollback.
lock=/tmp/nac-fullscreen-install.lock
root_writable=0
media_writable=0
committed=0
stopped=0
stopped_aa=
pending=
created_dropin=
created_multi_user_dropin=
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
    if [ "$manage_sidebar" -eq 0 ]; then return 0; fi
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
        if [ -n "$created_dropin" ]; then rmdir "$created_dropin" || return 1; fi
        if [ -n "$created_multi_user_dropin" ]; then rmdir "$created_multi_user_dropin" || return 1; fi
        set_link "$prior_link" || return 1
        if [ "$manage_sidebar" -eq 1 ] && [ "$prior_dir" = absent ] && [ -d "$directory" ]; then rmdir "$directory" || return 1; fi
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
        if mount -o remount,ro /dev/mmcblk1p2 /mnt/mmc_ovip &&
           verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip ro; then
            event MEDIA_RO
        elif [ "$status" -eq 0 ] && [ "$committed" -eq 1 ] &&
             [ "$mode" = install ] && [ -f "$stage/reboot-after-install" ] &&
             verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip rw; then
            event MEDIA_RO_DEFERRED
        else
            status=2
        fi
    fi
    if [ "$root_writable" -eq 1 ] && [ "$root_mode" = ro ]; then
        if remount_root ro && verify_root_mount ro; then
            event ROOT_RO
        elif [ "$status" -eq 0 ] && [ "$committed" -eq 1 ] &&
             [ "$mode" = install ] && [ -f "$stage/reboot-after-install" ] &&
             verify_root_mount rw; then
            event ROOT_RO_DEFERRED
        else
            status=2
        fi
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
    if [ "$manage_aa_usb" -eq 1 ] && [ "$committed" -eq 1 ]; then
        /usr/bin/udevadm control --reload-rules || status=2
    fi
    for service in $stopped_aa; do
        # The automatic requester loads with the matching HMI on the next boot.
        if [ "$service" != "$aa_unit" ] || [ "$committed" -eq 0 ]; then
            systemctl start "$service" || status=2
        fi
    done
    rmdir "$lock" || status=2
    exit "$status"
}
mkdir "$lock" || { event DEPLOYMENT_BUSY; exit 2; }
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
if [ "$manage_info" -eq 1 ] && pidof opkg >/dev/null; then
    event SYSTEM_INFO_UPDATE_BUSY
    exit 2
fi

keep_info=0
if [ "$mode" = restore ] && [ "$manage_info" -eq 1 ]; then
    if module_remains_after_restore; then
        keep_info=1
    else
        [ "$?" -eq 1 ] || exit 2
    fi
fi
: > pending.tsv
: > planned.tsv
while read -r target perms after allowed; do
    old=$(awk -v p="$target" '$1==p {print $2}' before.tsv)
    [ -n "$old" ]
    case ",$allowed,$after," in *,"$old",*) ;; *) exit 2;; esac
    if [ "$old" != absent ]; then [ "$(digest "$stage/original/$target")" = "$old" ]; fi
    current=$(actual "$target")
    if [ "$mode" = install ]; then
        [ "$current" = "$old" ] || { event CHANGED_SINCE_BACKUP; exit 2; }
        expected_payload=$after
        desired=$after
    else
        expected_payload=$current
        desired=$old
        if shared_info "$target"; then
            stock_hash=${allowed%%,*}
            [ "$(digest "$stage/stock/$target")" = "$stock_hash" ]
            # Keep a shared module screen while any markers remain. If this
            # install upgraded it, unwind the layout upgrade with its backup.
            if [ "$keep_info" -eq 0 ]; then
                desired=$stock_hash
            elif [ "$old" = "$stock_hash" ]; then
                desired=$after
            fi
        fi
    fi
    if [ "$mode" = restore ] && [ "$current" != "$after" ] && [ "$current" != "$desired" ]; then
        event CHANGED_SINCE_BACKUP
        exit 2
    fi
    if [ "$mode" = install ] || [ "$current" != "$desired" ]; then
        [ "$(digest "$stage/payload/$target")" = "$expected_payload" ] || exit 2
    fi
    printf '%s %s\n' "$target" "$desired" >> planned.tsv
    if [ "$current" != "$desired" ]; then printf '%s %s %s\n' "$target" "$perms" "$old" >> pending.tsv; fi
done < profile.tsv

if [ "$manage_sidebar" -eq 0 ]; then
    next_link=$prior_link
elif [ "$mode" = install ]; then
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

if [ "$manage_sidebar" -eq 1 ]; then
    stopped=1
    event SERVICES_STOP
    if [ -f "/$unit_file" ]; then systemctl stop "$unit"; fi
    systemctl stop ovip-sys-conn-carplayapplication.service oip-pi-dipo.service
fi
if [ "$manage_aa" -eq 1 ]; then
    for service in "$aa_unit" "$aa_app" "$aa_player"; do
        if systemctl is-active --quiet "$service"; then
            stopped_aa="$service $stopped_aa"
            systemctl stop "$service"
        fi
    done
fi
if grep -qv '^media/' pending.tsv || [ "$prior_link" != "$next_link" ]; then
    verify_root_mount "$root_mode" || { event ROOT_MOUNT_MISMATCH; exit 2; }
    if [ "$root_mode" = ro ]; then
        event ROOT_RW
        remount_root rw
        root_writable=1
        verify_root_mount rw
    else
        root_writable=1
    fi
fi
if grep -q '^media/' pending.tsv; then
    event MEDIA_RW
    mount -o remount,rw /dev/mmcblk1p2 /mnt/mmc_ovip
    media_writable=1
    verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip rw
fi

if [ "$manage_sidebar" -eq 1 ] && [ "$mode" = install ] && [ ! -d "$directory" ]; then mkdir -m 755 "$directory"; fi
if [ "$next_link" = disabled ]; then set_link disabled; fi
if [ "$mode" = install ]; then event WRITE; else event RESTORE; fi
while read -r target perms old; do
    printf '%s %s %s\n' "$target" "$perms" "$old" >> changed.tsv
    if [ "$mode" = install ]; then
        if [ "$old" = absent ]; then metadata=payload; else metadata=preserve; fi
        case "$target" in
            etc/systemd/system/ovip-sys-conn-carplayapplication.service.d/30-nac-sidebar-events.conf)
                parent=$(dirname "/$target")
                if [ -L "$parent" ]; then event UNEXPECTED_TYPE; exit 2; fi
                if [ ! -d "$parent" ]; then
                    mkdir -m 755 "$parent"
                    created_dropin=$parent
                fi
                ;;
            etc/systemd/system/multi-user.target.d/45-nac-aa-auto-open.conf)
                if [ ! -d "$multi_user_dropin" ]; then
                    mkdir -m 755 "$multi_user_dropin"
                    created_multi_user_dropin=$multi_user_dropin
                fi
                ;;
        esac
        replace "$stage/payload/$target" "/$target" "$perms" "$metadata"
    elif shared_info "$target"; then
        desired=$(awk -v p="$target" '$1==p {print $2}' planned.tsv)
        source=$stage/stock/$target
        if [ "$desired" = "$old" ] && [ "$keep_info" -eq 1 ]; then
            source=$stage/original/$target
        fi
        replace "$source" "/$target" preserve original
    elif [ "$old" = absent ]; then
        rm -f "/$target"
    else
        replace "$stage/original/$target" "/$target" preserve original
    fi
done < pending.tsv
set_link "$next_link"
if [ "$manage_sidebar" -eq 1 ]; then
    if [ "$next_link" = enabled ]; then event TOUCH_ENABLED; else event TOUCH_DISABLED; fi
    if [ "$mode" = restore ] && [ "$(cat before-dir)" = absent ] && [ -d "$directory" ]; then rmdir "$directory"; fi
fi
while read -r target after; do
    [ "$(actual "$target")" = "$after" ]
done < planned.tsv
committed=1
event WRITE_VERIFIED
