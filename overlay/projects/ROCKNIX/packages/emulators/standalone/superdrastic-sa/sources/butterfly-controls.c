#define _GNU_SOURCE
#include <SDL2/SDL.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>

void menu_butterfly_command(const char *action);
void dsflip_log(const char *fmt, ...);
static int fd = -1, modifier;
static SDL_JoystickID primary = -1;
static SDL_GameController *pads[16];
int butterfly_controls_event(void *event);

int butterfly_controls_enabled(void) {
    const char *value = getenv("DSFLIP_BUTTERFLY_CONTROLS");
    return value && !strcmp(value, "1");
}

void butterfly_controls_primary(int id) {
    if (primary < 0) primary = id;
}

void butterfly_controls_poll(void) {
    if (!butterfly_controls_enabled()) return;
    butterfly_controls_event(NULL);
    if (fd < 0) {
        struct sockaddr_un address = { .sun_family = AF_UNIX };
        snprintf(address.sun_path, sizeof address.sun_path,
                 "/run/butterflyos-superdrastic-%d.sock", getpid());
        fd = socket(AF_UNIX, SOCK_DGRAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0);
        if (fd < 0) return;
        unlink(address.sun_path);
        if (bind(fd, (void *)&address, sizeof address)) {
            close(fd); fd = -1; return;
        }
        chmod(address.sun_path, 0600);
        dsflip_log("[butterfly] controller bridge ready\n");
    }
    char command[64];
    ssize_t size;
    while ((size = recv(fd, command, sizeof command - 1, 0)) > 0) {
        command[size] = 0;
        if (!strncmp(command, "MODIFIER ", 9)) modifier = atoi(command + 9);
        else menu_butterfly_command(command);
    }
}

/* Normalize SDL controller buttons to the existing DraStic profile. */
int butterfly_controls_event(void *event) {
    if (!butterfly_controls_enabled()) return 0;
    SDL_Event *e = event;
    if (e && e->type >= SDL_CONTROLLERAXISMOTION && e->type <= SDL_CONTROLLERDEVICEREMAPPED)
        return 1;
    if (e && e->type != SDL_JOYBUTTONDOWN && e->type != SDL_JOYBUTTONUP &&
        e->type != SDL_JOYAXISMOTION && e->type != SDL_JOYHATMOTION) return 0;
    static int (*count)(void);
    static SDL_JoystickID (*instance)(int);
    static SDL_GameController *(*open_pad)(int);
    static SDL_Joystick *(*joystick)(SDL_GameController *);
    static SDL_JoystickID (*get_id)(SDL_Joystick *);
    static SDL_bool (*attached)(SDL_GameController *);
    static void (*close_pad)(SDL_GameController *);
    static SDL_GameControllerButtonBind (*bind_button)(SDL_GameController *, SDL_GameControllerButton);
    if (!count) {
        count = dlsym(RTLD_NEXT, "SDL_NumJoysticks");
        instance = dlsym(RTLD_NEXT, "SDL_JoystickGetDeviceInstanceID");
        open_pad = dlsym(RTLD_NEXT, "SDL_GameControllerOpen");
        joystick = dlsym(RTLD_NEXT, "SDL_GameControllerGetJoystick");
        get_id = dlsym(RTLD_NEXT, "SDL_JoystickInstanceID");
        attached = dlsym(RTLD_NEXT, "SDL_GameControllerGetAttached");
        close_pad = dlsym(RTLD_NEXT, "SDL_GameControllerClose");
        bind_button = dlsym(RTLD_NEXT, "SDL_GameControllerGetBindForButton");
    }
    if (!count || !instance || !open_pad || !joystick || !get_id || !attached || !close_pad || !bind_button)
        return 0;
    static int initialized;
    static time_t scanned;
    if (!initialized) {
        int (*init)(Uint32) = dlsym(RTLD_NEXT, "SDL_InitSubSystem");
        if (!init || init(SDL_INIT_GAMECONTROLLER)) return 0;
        initialized = 1;
    }
    time_t now = time(NULL);
    if (now != scanned) {
        scanned = now;
        for (int j = 0; j < 16; j++)
            if (pads[j] && !attached(pads[j])) { close_pad(pads[j]); pads[j] = NULL; }
        for (int i = 0; i < count(); i++) {
            int found = 0;
            for (int j = 0; j < 16; j++)
                if (pads[j] && get_id(joystick(pads[j])) == instance(i)) found = 1;
            if (!found) for (int j = 0; j < 16; j++) if (!pads[j]) {
                pads[j] = open_pad(i); break;
            }
        }
    }
    if (!e) return 0;
    SDL_GameController *pad = NULL;
    for (int j = 0; j < 16; j++)
        if (pads[j] && get_id(joystick(pads[j])) == e->jbutton.which) pad = pads[j];
    if (!pad) return 0;
    if (e->type == SDL_JOYBUTTONDOWN || e->type == SDL_JOYBUTTONUP) {
        static const int target[] = {0, 1, 3, 2, 8, -1, 9, -1, -1, 4, 5, 13, 14, 15, 16};
        int button = -1;
        for (int i = 0; i < (int)(sizeof target / sizeof target[0]); i++) {
            SDL_GameControllerButtonBind binding = bind_button(pad, i);
            if (binding.bindType == SDL_CONTROLLER_BINDTYPE_BUTTON && binding.value.button == e->jbutton.button) {
                button = target[i]; break;
            }
        }
        if (button < 0 || (modifier && e->type == SDL_JOYBUTTONDOWN)) return 1;
        e->jbutton.button = button;
    } else if (modifier && e->type == SDL_JOYHATMOTION && e->jhat.value) return 1;
    else if (modifier && e->type == SDL_JOYAXISMOTION && e->jaxis.value) return 1;
    if (primary >= 0) e->jbutton.which = primary;
    return 0;
}
