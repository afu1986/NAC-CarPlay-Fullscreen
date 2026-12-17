"""Double-click menu for the standalone Windows installer."""

import ipaddress
import os
import sys

import main as installer


def configure_windows_console():
    if sys.platform != "win32":
        return

    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    if getattr(sys, "frozen", False):
        # Keep the PyInstaller DLL search path out of the external OpenSSH clients.
        kernel.SetDllDirectoryW(None)

    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty():
            stream.reconfigure(encoding="utf-8")

    if sys.stdout.isatty() and "NO_COLOR" not in os.environ:
        kernel.GetStdHandle.argtypes = (wintypes.DWORD,)
        kernel.GetStdHandle.restype = wintypes.HANDLE
        kernel.GetConsoleMode.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        kernel.SetConsoleMode.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        handle = kernel.GetStdHandle(wintypes.DWORD(-11))  # STD_OUTPUT_HANDLE
        mode = wintypes.DWORD()
        if not (kernel.GetConsoleMode(handle, ctypes.byref(mode))
                and kernel.SetConsoleMode(handle, mode.value | 0x0004)):
            os.environ["NO_COLOR"] = "1"


def menu_arguments():
    installer.LANG = installer.choose_language()
    translate = installer.t
    if sys.platform == "win32":
        import ctypes

        set_title = ctypes.windll.kernel32.SetConsoleTitleW
        set_title.argtypes = (ctypes.c_wchar_p,)
        set_title(translate(installer.TITLE))
    installer.show_banner()
    choices = {
        "1": ("--check", "Check compatibility and installation status."),
        "2": ("--install", "Back up and install the component."),
        "3": ("--restore", "Restore a backup from this NAC."),
        "4": ("--validate-payload", "Validate the offline recipe and helpers."),
    }
    print()
    for number, (_, label) in choices.items():
        print(f"{number}. {translate(label)}")
    print(f"0. {translate('Exit')}")
    while True:
        selected = input(translate("Select an operation [0–4, Enter = 1]: ")).strip() or "1"
        if selected == "0":
            return None
        if selected in choices:
            break

    operation, _ = choices[selected]
    argv = ["--lang", installer.LANG, "--details", operation]
    if operation == "--validate-payload":
        return argv
    if operation == "--restore":
        backup = input(translate("Backup folder path [Enter to cancel]: ")).strip().strip('"')
        if not backup or backup.startswith("-"):
            return None
        argv.append(backup)
    else:
        print(f"1. {translate('Centered CarPlay')}")
        print(f"2. {translate('CarPlay screen offset correction (8 px right margin and sidebar touch fix)')}")
        while True:
            layout = input(translate("Select CarPlay layout [1–2, Enter = 1]: ")).strip() or "1"
            if layout in {"1", "2"}:
                break
        if layout == "2":
            argv.append("--fix-carplay-offset")

    while True:
        address = input(translate("Current NAC IPv4 address: ")).strip()
        if not address:
            return None
        try:
            host = str(ipaddress.IPv4Address(address))
            break
        except ipaddress.AddressValueError:
            print(translate("Enter a valid NAC IPv4 address."))

    if operation in {"--install", "--restore"}:
        print(translate("This operation writes to the NAC at {host}. Park the vehicle and keep power stable.",
                        host=host))
        if input(translate("Type 1 to confirm or press Enter to cancel: ")).strip() != "1":
            print(translate("Operation cancelled."))
            return None
    return [*argv, host]


def launch(argv=None):
    configure_windows_console()
    argv = sys.argv[1:] if argv is None else argv
    if argv:
        return installer.run_cli(argv)

    try:
        args = menu_arguments()
        if args is None:
            return 0
        status = installer.run_cli(args, banner=False)
        try:
            input(installer.t("Press Enter to close this window."))
        except EOFError:
            pass
        return status
    except (EOFError, KeyboardInterrupt):
        print(installer.t("Operation cancelled."))
        return 1


if __name__ == "__main__":
    raise SystemExit(launch())
