/* Minimal Linux ARM EABI client for the NAC IVI alpha-picking interface. */
typedef unsigned int u32;
typedef unsigned char u8;

enum { display = 1, registry = 2, shell = 4, first_observer = 6, max_slots = 9 };

struct discovery {
    u32 global;
    u32 registered;
    u32 sidebars;
    u32 group;
    int carplay;
    int observer_count;
    int observer_slot[max_slots];
};

static inline int linux_call(int number, int a, int b, int c)
{
    register int r0 asm("r0") = a;
    register int r1 asm("r1") = b;
    register int r2 asm("r2") = c;
    register int r7 asm("r7") = number;
    asm volatile("svc #0" : "+r"(r0) : "r"(r1), "r"(r2), "r"(r7) : "memory");
    return r0;
}

static int transfer(int syscall, int fd, void *buffer, int size)
{
    u8 *bytes = buffer;
    while (size > 0) {
        int count = linux_call(syscall, fd, (int)bytes, size);
        if (count <= 0)
            return 0;
        size -= count;
        bytes += count;
    }
    return 1;
}

static u32 append_text(u32 *words, const char *name)
{
    char *output = (char *)(words + 1);
    u32 length = 0;
    do {
        output[length] = name[length];
    } while (name[length++]);
    words[0] = length;
    while (length & 3)
        output[length++] = 0;
    return 1 + length / 4;
}

static int matches(const u32 *wire, u32 available, const char *name)
{
    const char *text = (const char *)(wire + 1);
    u32 length = wire[0];
    if (!length || length > available || text[length - 1])
        return 0;
    for (u32 i = 0; i < length; i++) {
        if (text[i] != name[i])
            return 0;
        if (!name[i])
            return i + 1 == length;
    }
    return 1;
}

static int send_request(int fd, u32 *message, u32 object, u32 opcode, u32 words)
{
    const u32 size = 4 * words;
    message[0] = object;
    message[1] = (size << 16) | opcode;
    return transfer(4, fd, message, size);
}

static int sync_until(int fd, u32 callback, char names[max_slots][40],
                      struct discovery *found)
{
    u32 request[3] = {0, 0, callback};
    if (!send_request(fd, request, display, 0, 3))
        return 0;
    for (;;) {
        u32 header[2];
        u32 event[256];
        if (!transfer(3, fd, header, sizeof(header)))
            return 0;
        u32 size = header[1] >> 16;
        u32 opcode = header[1] & 65535;
        if (size < 8 || size > sizeof(event) + 8)
            return 0;
        if (!transfer(3, fd, event, size - 8))
            return 0;
        if (header[0] == callback && opcode == 0)
            return 1;
        if (opcode == 0 && header[0] == display)
            return 0;
        if (opcode == 1 && found->group && header[0] == found->group)
            return 0;
        if (opcode != 0)
            continue;
        if (header[0] == registry && size >= 20 &&
            matches(event + 1, size - 16, "wl_ivi_shell"))
            found->global = event[0];
        if (header[0] == shell && size >= 12) {
            for (int slot = 0; slot < max_slots; slot++) {
                if (matches(event, size - 12, names[slot]))
                    found->registered |= 1 << slot;
            }
            if (matches(event, size - 12, "CARPLAY_MAIN_ZONE"))
                found->carplay = 1;
        }
        if (header[0] >= first_observer &&
            header[0] < first_observer + (u32)found->observer_count && size == 24 &&
            event[2] == 320 && event[3] == 720)
            found->sidebars |= 1 << found->observer_slot[header[0] - first_observer];
    }
}

static int surface_name(char *result, char side, const char *pid)
{
    const char *suffix = ".surfaces.zones.uifwk.ovip";
    result[0] = side;
    result[1] = '.';
    int count = 0;
    while (*pid >= '0' && *pid <= '9' && count < 9)
        result[2 + count++] = *pid++;
    if (*pid || count == 0)
        return 0;
    do {
        result[2 + count++] = *suffix;
    } while (*suffix++);
    return 1;
}

static int set_threshold(int fd, u32 group, const char *name, u32 threshold)
{
    u32 request[32];
    u32 index = 2 + append_text(request + 2, name);
    request[index++] = 11;  /* IVI alpha-picking property */
    request[index++] = 0;
    request[index++] = 0;
    request[index++] = threshold;
    request[index++] = 0;
    request[index++] = 0;
    return send_request(fd, request, group, 5, index);
}

static int run(const char **argv, int argc)
{
    char names[max_slots][40];
    struct discovery found;
    found.global = 0;
    found.registered = 0;
    found.sidebars = 0;
    found.group = 0;
    found.carplay = 0;
    found.observer_count = 0;
    if (argc != 3)
        return 2;
    for (int slot = 0; slot < max_slots; slot++) {
        if (!surface_name(names[slot], '1' + slot, argv[1]))
            return 2;
    }
    const char *value = argv[2];
    if ((value[0] != '0' && value[0] != '1') || value[1])
        return 2;
    const u32 threshold = value[0] - '0';
    const u32 wayland_address[] = {0x742f0001, 0x772f706d, 0x616c7961, 0x302d646e, 0};
    const int fd = linux_call(281, 1, 1, 0);  /* AF_UNIX, SOCK_STREAM */
    if (fd < 0 || linux_call(283, fd, (int)wayland_address, 17) < 0)
        return 3;

    u32 request[32];
    request[2] = registry;
    if (!send_request(fd, request, display, 1, 3) ||
        !sync_until(fd, 3, names, &found) || !found.global)
        return 4;
    request[2] = found.global;
    u32 index = 3 + append_text(request + 3, "wl_ivi_shell");
    request[index++] = 1;
    request[index++] = shell;
    if (!send_request(fd, request, registry, 0, index) ||
        !sync_until(fd, 5, names, &found))
        return 4;
    if (!found.registered || (threshold && !found.carplay))
        return 5;

    for (int slot = 0; slot < max_slots; slot++) {
        if (!(found.registered & (1 << slot)))
            continue;
        request[2] = first_observer + found.observer_count;
        index = 3 + append_text(request + 3, names[slot]);
        request[index++] = 1;  /* report the attached buffer geometry */
        if (!send_request(fd, request, shell, 3, index))
            return 4;
        found.observer_slot[found.observer_count++] = slot;
    }
    u32 callback = first_observer + found.observer_count;
    if (!sync_until(fd, callback++, names, &found))
        return 4;
    int side_count = 0;
    for (int slot = 0; slot < max_slots; slot++) {
        if (found.sidebars & (1 << slot))
            side_count++;
    }
    if (side_count != 2)
        return 5;

    found.group = callback++;
    request[2] = found.group;
    if (!send_request(fd, request, shell, 0, 3))
        return 4;
    for (int slot = 0; slot < max_slots; slot++) {
        if ((found.sidebars & (1 << slot)) &&
            !set_threshold(fd, found.group, names[slot], threshold))
            return 4;
    }
    if (!send_request(fd, request, found.group, 0, 2) ||
        !sync_until(fd, callback++, names, &found) ||
        !send_request(fd, request, found.group, 2, 2) ||
        !sync_until(fd, callback, names, &found))
        return 4;
    return 0;
}

__attribute__((used, noinline, noreturn))
static void launch(u32 *stack)
{
    const int status = run((const char **)(stack + 1), stack[0]);
    linux_call(1, status, 0, 0);
    __builtin_unreachable();
}

__attribute__((naked, used, section(".text.start")))
void _start(void)
{
    asm volatile("mov r0, sp\nb launch");
}
