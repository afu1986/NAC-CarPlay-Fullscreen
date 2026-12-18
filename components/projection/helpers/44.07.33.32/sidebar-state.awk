BEGIN { publish() }

# Keep the watchdog alive while unrelated DLT messages continue to arrive.
$3 ~ /^[0-9][0-9]:[0-9][0-9]:[0-9][0-9]\./ && $4 ~ /^[0-9]+$/ {
    tick = $4 + 0
    if (tick > maxTick) {
        gearWasClear = clearGear()
        maxTick = tick
        if (gearWasClear && !clearGear() &&
            $0 !~ /SNS_CLIENT RGR: RGR_SNS [0-9]+ VALID NO_REVERSE_GEAR([^A-Z_]|$)/)
            publish()
        if (prearmUntil && maxTick >= prearmUntil) {
            prearmUntil = 0
            publish()
        }
        if (cameraExitUntil && maxTick >= cameraExitUntil) {
            cameraExitUntil = 0
            publish()
        }
    }
    second = int(tick / 10000)
    if (second > lastSecond) {
        if ($0 !~ /RGR_SNS|NAC_SIDEBAR_EVENT| GS: |CarP (Zone|HMI-)|PARK PAL-/) publish()
        print "PULSE"
        fflush()
        lastSecond = second
    }
}

# Add a short-lived permission for automatic Android Auto only. The factory
# foreground request still controls the actual screen transition.
function publishGate(    second, allowed) {
    second = int(maxTick / 10000)
    allowed = clearGear() && !reverse && !menu && !carplay && !zoneCarPlay() && !activeCameras &&
              !cameraExitUntil && prearmUntil <= maxTick && nativeMain && !overlays
    # A denied gate stays denied. Only a positive grant needs a fresh stamp.
    if (!gateInitialized || allowed != lastGateAllowed || (allowed && second != lastGateSecond)) {
        printf "AA_GATE %d %s\n", second, allowed ? "yes" : "no"
        fflush()
        gateInitialized = 1
        lastGateSecond = second
        lastGateAllowed = allowed
    }
}

# On 44, normal boot can log focus transitions without the later GS rows.
/UIAP Zone .*ZoneManager::focusPriv\(.* , (TRUE|FALSE) , [^,]+ \)/ {
    detail = $0
    sub(/^.*ZoneManager::focusPriv\(.* , /, "", detail)
    sub(/ \).*$/, "", detail)
    gained = $0 ~ / , TRUE , [^,]+ \)/
    if (detail !~ /^[A-Za-z][A-Za-z0-9_]*(\.qml)?$/ ||
        $4 + 0 < lastMainTick) next
    if (gained || detail == lastMain) {
        lastMainTick = $4 + 0
        lastMain = gained ? detail : ""
        nativeMain = lastMain ~ /^(AUDIO|MEDIA|RADIO|NAVIGATION|PHONE|SETTINGS)_[0-9]/
        if (gained && nativeMain) nativeFocusTick = lastMainTick
        publish()
    }
}

# The screen's own process and other apps can emit GS snapshots. On .121,
# AAPP reports the CarPlay popup as the bare INTERNET_6003 name in zone 7.
$4 ~ /^[0-9]+$/ && $8 == "Zone" && / GS: / {
    split(substr($0, index($0, " GS: ") + 5), item, /[[:space:]]+/)
    zone = item[4]
    name = item[7]
    shown = item[8]
    cover = item[10]
    if (zone !~ /^([0-4]|7)$/ || item[6] !~ /\.surfaces\.zones\.uifwk\.ovip$/ ||
        name !~ /^[A-Za-z][A-Za-z0-9_]*(\.qml)?$/ || shown !~ /^(TRUE|FALSE)$/ || cover == "") next
    framework = $7 ~ /^(UIAP|WFAP|PHAP)$/
    popup = zone == 7 && name ~ /^INTERNET_6003(Skin(Logic)?(\.qml)?)?$/
    projection = popup || (zone == 0 && name ~ /^INTERNET_0008Skin(Logic)?(\.qml)?$/)
    if (projection && !framework && $7 != "CarP" && !(popup && $7 == "AAPP")) next
    if (popup) name = "INTERNET_6003"
    if (fresh("zone:" zone ":" name, tick, shown ":" cover) && tick >= zoneTick[zone]) {
        if (shown == "TRUE" && cover == "--") {
            zoneTick[zone] = tick
            zoneFront[zone] = name
            zoneProjection[zone] = projection
        } else if (zoneFront[zone] == name) {
            zoneTick[zone] = tick
            zoneFront[zone] = ""
            zoneProjection[zone] = 0
        }
    }
    # Preserve the framework-only inputs for Android Auto's native state.
    if (!framework || !fresh("aa-zone:" zone ":" name, tick, shown ":" cover)) {
        publish()
        next
    }
    if (zone == 0 && $4 + 0 >= lastMainTick) {
        # DCI records describe visible surfaces covered by another zone-0 screen.
        if (shown == "TRUE" && cover == "--") {
            lastMainTick = $4 + 0
            lastMain = name
            nativeMain = name ~ /^(AUDIO|MEDIA|RADIO|NAVIGATION|PHONE|SETTINGS)_[0-9]/ || name == "INTERNET_0006Skin"
        } else if (lastMain == name) {
            lastMainTick = $4 + 0
            lastMain = ""
            nativeMain = 0
        }
    } else if (zone ~ /^[1-4]$/) {
        key = zone ":" name
        if (shown == "TRUE" && !overlay[key]) {
            overlay[key] = 1
            overlays++
        } else if (shown == "FALSE" && overlay[key]) {
            delete overlay[key]
            overlays--
        }
    }
    publish()
}

function clearGear() {
    return gearClear && maxTick - lastGearSample <= 350000
}

function zoneCarPlay() {
    # A current, uncovered zone can fill in a missing visibility event.
    # An explicit visibility event wins over an older or same-tick snapshot.
    return (zoneTick[0] > latest["carplay"] && zoneTick[0] > nativeFocusTick && zoneProjection[0]) ||
           (zoneTick[7] > latest["carplay"] && zoneProjection[7])
}

# CarPlay visibility owns the base state. OEM overlays take precedence.
function publish(    hide, background, fallback) {
    background = menu || reverse || activeCameras > 0 || cameraExitUntil > maxTick
    publishGate()
    fallback = clearGear() && zoneCarPlay() &&
               !zoneFront[1] && !zoneFront[2] && !zoneFront[3] && !zoneFront[4]
    hide = (carplay || prearmUntil > maxTick || fallback) && !background
    if (background != previousBackground) {
        print background ? "BACKDROP_ON" : "BACKDROP_OFF"
        fflush()
        previousBackground = background
    }
    if (!initialized || hide != previous) {
        print hide ? "HIDE" : "SHOW"
        fflush()
        previous = hide
        initialized = 1
    }
}

function fresh(stream, tick, value) {
    if (stream in latest) {
        if (tick < latest[stream] || (tick == latest[stream] && value == known[stream]))
            return 0
    }
    latest[stream] = tick
    known[stream] = value
    return 1
}

# A confirmed request to raise the main layer also covers a missed UI event.
# Only arm briefly and let actual menu/parking state override it.
/CarP Zone .*ZoneManager::showSubsurfaceFront.*QPair\( CARPLAY_MAIN_ZONE , QRect/ {
    if (tick >= maxTick && tick >= latest["carplay"] && fresh("carplay-layer", tick, 1) && !carplay)
        prearmUntil = tick + 15000
    publish()
    next
}
/CarP HMI-.*HMIAdaptor::sltMainScreenVisible\(bool\).*visible = +TRUE/ {
    if (!fresh("carplay", $4 + 0, 1)) next
    prearmUntil = 0
    carplay = 1
    publish()
    next
}
/CarP HMI-.*HMIAdaptor::sltMainScreenVisible\(bool\).*visible = +FALSE/ {
    if (!fresh("carplay", $4 + 0, 0)) next
    prearmUntil = 0
    carplay = 0
    publish()
    next
}
/SNS_CLIENT RGR: RGR_SNS [0-9]+ / {
    sample = "unknown"
    if ($0 ~ / VALID REVERSE_GEAR([^A-Z_]|$)/) sample = "reverse"
    if ($0 ~ / VALID NO_REVERSE_GEAR([^A-Z_]|$)/) sample = "clear"
    if (lastGearSample == "" || tick > lastGearSample ||
        (tick == lastGearSample && sample != "clear")) {
        lastGearSample = tick
        gearClear = sample == "clear"
    }
    if (sample != "unknown" && !(tick == latest["gear"] && reverse && sample == "clear") &&
        fresh("gear", tick, sample)) {
        if (sample == "reverse") {
            reverse = 1
            cameraExitUntil = 0
        } else if (reverse) {
            reverse = 0
            cameraExitStarted = tick
            # Keep the backdrop through the observed parking view handoff.
            cameraExitUntil = tick + 100000
        }
    }
    publish()
    next
}
# The parking module sees CarPlay return when its camera view hands off.
# Normal surface ordering messages from UISM are also sent during reverse.
/PARK PAL-.*\[front:[[:space:]]*[0-9]+[[:space:]]*"CARPLAY_MAIN_ZONE"/ {
    if (!reverse && cameraExitUntil && $4 + 0 >= cameraExitStarted) {
        cameraExitUntil = 0
        publish()
    }
    next
}
/NAC_SIDEBAR_EVENT CARPLAY (SHOW|HIDE)([^A-Z_]|$)/ {
    showing = ($0 ~ /NAC_SIDEBAR_EVENT CARPLAY SHOW/)
    if (!fresh("carplay", $4 + 0, showing)) next
    prearmUntil = 0
    carplay = showing
    publish()
    next
}
/NAC_SIDEBAR_EVENT MENU (SHOW|HIDE)([^A-Z_]|$)/ {
    showing = ($0 ~ /NAC_SIDEBAR_EVENT MENU SHOW/)
    if (!fresh("menu", $4 + 0, showing)) next
    menu = showing
    publish()
    next
}
/NAC_SIDEBAR_EVENT CAMERA DRIVE_[0-9][0-9][0-9][0-9] (SHOW|HIDE)([^A-Z_]|$)/ {
    match($0, /NAC_SIDEBAR_EVENT CAMERA DRIVE_[0-9][0-9][0-9][0-9] (SHOW|HIDE)/)
    split(substr($0, RSTART, RLENGTH), event, " ")
    screen = event[3]
    if (!fresh(screen, $4 + 0, event[4])) next
    if (event[4] == "SHOW" && !cameras[screen]) {
        cameras[screen] = 1
        activeCameras++
    } else if (event[4] == "HIDE" && cameras[screen]) {
        delete cameras[screen]
        activeCameras--
    }
    publish()
    next
}
/NAC_SIDEBAR_EVENT READY([^A-Z_]|$)/ {
    if (!fresh("ready", $4 + 0, "ready")) next
    print "READY"
    fflush()
    next
}

