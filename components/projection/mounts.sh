# Shared by deployment and post-reboot verification.
mount_entry() {
    # /proc/mounts on NAC can list the initial rootfs before the active root.
    awk -v path="$1" '$2 == path {device=$1; fs=$3; options=$4}
        END {if (device == "") exit 1; print device, fs, options}' "$2"
}

detect_root_mount() {
    entry=$(mount_entry / "${2:-/proc/mounts}") || return 1
    case "$entry" in
        'ubi0_51 ubifs '*|'/dev/ubi0_51 ubifs '*|'/dev/mmcblk1p6 ext4 '*) ;;
        *) return 1 ;;
    esac
    case ",${entry##* }," in
        *,ro,*) access=ro ;;
        *,rw,*) access=rw ;;
        *) return 1 ;;
    esac
    [ "$1" = any ] || [ "$1" = "$access" ] || return 1
    printf '%s %s\n' "${entry% *}" "$access"
}

verify_mount() {
    entry=$(mount_entry "$2" "${5:-/proc/mounts}") || return 1
    [ "${entry%% *}" = "$1" ] || return 1
    fs_options=${entry#* }
    [ -z "${4:-}" ] || [ "${fs_options%% *}" = "$4" ] || return 1
    case ",${entry##* }," in *,"$3",*) return 0 ;; *) return 1 ;; esac
}

verify_root_mount() {
    verify_mount "$root_device" / "$1" "$root_fs"
}

remount_root() {
    mount -t "$root_fs" -o "remount,$1" "$root_device" /
}
