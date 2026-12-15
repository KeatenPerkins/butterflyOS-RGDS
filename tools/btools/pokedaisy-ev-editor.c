// SPDX-License-Identifier: GPL-2.0-or-later
#include <SDL.h>
#include <fcntl.h>
#include <glob.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <strings.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

#include "pd_canvas.h"
#include "pd_save.h"

enum { WIDTH = 320, HEIGHT = 240, ROW_Y = 47, ROW_H = 25, BAR_X = 90, BAR_W = 119 };
static const char *labels[] = {"HP", "Attack", "Defense", "Speed", "Sp. Attack", "Sp. Defense"};
static const char *layouts[] = {"AXVE", "AXPE", "BPEE", "BPRE", "BPGE"};
static const char *titles[] = {"Ruby", "Sapphire", "Emerald", "FireRed", "LeafGreen"};
static struct {
    char path[PATH_MAX];
    const struct pd_save_layout *layout;
    const char *title, *card;
    char trainer[32];
} games[128];
static int generation, count, selected, box = -1, at = PD_AT_NONE, drag = -1;
static int evs[6], ivs[6], level, species, nature;
static bool editing, confirming;
static struct pd_save save;
static unsigned char bytes[PD_SAVE_MAX_SIZE + 1];
static struct pd_mon mon;
static char notice[160];
static uint32_t pixels[WIDTH * HEIGHT];
static char ds_titles[128][32], ds_digest[65], ds_trainer[32], ds_helper[PATH_MAX];
static struct ds_mon {
    int species, level, nature, egg, evs[6], ivs[6], base[6];
    char name[32];
} ds_mons[25][30], *ds_selected;

static int box_count(void) { return generation == 3 ? 14 : generation == 4 ? 18 : 24; }


static bool emulator_running(void) {
    return system("pgrep -x 'retroarch|retroarch32|pokedaisy-linux|mgba|mednafen|vba-m' >/dev/null 2>&1") == 0;
}

static size_t read_save(const char *path) {
    FILE *file = fopen(path, "rb");
    if (!file) return 0;
    size_t n = fread(bytes, 1, sizeof bytes, file);
    if (ferror(file)) n = 0;
    fclose(file);
    return n;
}

static void collect(const char *root, const char *card) {
    char pattern[PATH_MAX];
    snprintf(pattern, sizeof pattern, "%s/*.[gG][bB][aA]", root);
    glob_t matches = {0};
    if (glob(pattern, 0, NULL, &matches)) { globfree(&matches); return; }
    for (size_t i = 0; i < matches.gl_pathc && count < 128; i++) {
        const char *rom = matches.gl_pathv[i];
        FILE *f = fopen(rom, "rb");
        char code[5] = {0};
        if (!f) continue;
        bool valid = !fseek(f, 0xac, SEEK_SET) && fread(code, 1, 4, f) == 4;
        fclose(f);
        if (!valid) continue;
        int game = 0;
        while (game < 5 && strncmp(code, layouts[game], 3)) game++;
        const struct pd_save_layout *layout = pd_save_layout_for(code);
        if (game == 5 || !layout) continue;
        for (int ext = 0; ext < 2 && count < 128; ext++) {
            char path[PATH_MAX], real[PATH_MAX];
            int n = snprintf(path, sizeof path, "%.*s.%s", (int) strlen(rom)-4, rom, ext ? "sav" : "srm");
            if (n < 0 || n >= PATH_MAX || !realpath(path, real)) continue;
            bool dup = false;
            for (int j = 0; j < count; j++) dup |= !strcmp(real, games[j].path);
            size_t len = read_save(real);
            if (dup || !len || pd_save_parse(&save, bytes, len, layout) || pd_save_mismatch(&save)) continue;
            strcpy(games[count].path, real);
            games[count].layout = layout;
            games[count].title = titles[game];
            games[count].card = card;
            pd_save_trainer_name(&save, games[count].trainer, sizeof games[count].trainer);
            count++;
        }
    }
}

static void message(const char *s) { snprintf(notice, sizeof notice, "%.159s", s ? s : ""); }

static FILE *ds_call(pid_t *child, const char *action, const char *path, char (*values)[16]) {
    int channel[2];
    if (pipe(channel)) return NULL;
    *child = fork();
    if (*child == 0) {
        close(channel[0]);
        dup2(channel[1], STDOUT_FILENO);
        dup2(channel[1], STDERR_FILENO);
        close(channel[1]);
        const char *gen = generation == 4 ? "4" : "5";
        if (values)
            execlp("python3", "python3", ds_helper, action, gen, path, ds_digest,
                   values[0], values[1], values[2], values[3], values[4], values[5],
                   values[6], values[7], (char *)NULL);
        else
            execlp("python3", "python3", ds_helper, action, gen, path, (char *)NULL);
        _exit(127);
    }
    close(channel[1]);
    if (*child < 0) { close(channel[0]); return NULL; }
    FILE *stream = fdopen(channel[0], "r");
    if (!stream) { close(channel[0]); waitpid(*child, NULL, 0); }
    return stream;
}

static bool ds_done(FILE *stream, pid_t child) {
    fclose(stream);
    int status;
    return waitpid(child, &status, 0) == child && WIFEXITED(status) && !WEXITSTATUS(status);
}

static void choose_generation(int gen) {
    generation = gen;
    count = 0;
    message("");
    if (gen == 3) {
        collect("/storage/roms/gba", "OS");
        collect("/storage/games-external/roms/gba", "Game card");
        return;
    }
    pid_t child;
    FILE *stream = ds_call(&child, "list", NULL, NULL);
    if (!stream) { message("Could not open DS save reader."); return; }
    char line[PATH_MAX + 64];
    while (fgets(line, sizeof line, stream)) {
        char *path = strchr(line, '\t');
        if (!path) { message(line); continue; }
        *path++ = 0;
        char *trainer = strchr(path, '\t');
        if (!trainer) continue;
        *trainer++ = 0;
        trainer[strcspn(trainer, "\n")] = 0;
        path[strcspn(path, "\n")] = 0;
        if (count == 128 || strlen(path) >= sizeof games[0].path) continue;
        snprintf(ds_titles[count], sizeof ds_titles[count], "%.31s", line);
        strcpy(games[count].path, path);
        games[count].title = ds_titles[count];
        games[count].card = strstr(path, "/games-external/") ? "Game card" : "OS";
        snprintf(games[count].trainer, sizeof games[count].trainer, "%.31s", trainer);
        count++;
    }
    if (!ds_done(stream, child) && !notice[0]) message("Could not read DS saves.");
}

static bool open_ds(const char *path) {
    pid_t child;
    FILE *stream = ds_call(&child, "read", path, NULL);
    if (!stream) { message("Could not open DS save reader."); return false; }
    memset(ds_mons, 0, sizeof ds_mons);
    char line[512];
    ds_digest[0] = ds_trainer[0] = 0;
    bool header = fgets(line, sizeof line, stream) && sscanf(line, "%64[0-9a-f]\t%31[^\n]", ds_digest, ds_trainer) >= 1
                  && strlen(ds_digest) == 64 && line[64] == '\t';
    if (!header) message("Could not validate this DS save.");
    while (fgets(line, sizeof line, stream)) {
        int fields[24], used = 0;
        char *field = line;
        while (used < 24) {
            char *end;
            long value = strtol(field, &end, 10);
            if (end == field || *end != '\t' || value < -1 || value > 1000) break;
            fields[used++] = (int)value;
            field = end + 1;
        }
        if (!header || used != 24 || fields[0] < -1 || fields[0] >= box_count() ||
            fields[1] < 0 || fields[1] >= 30) continue;
        struct ds_mon *entry = &ds_mons[fields[0]+1][fields[1]];
        entry->species = fields[2];
        entry->level = fields[3];
        entry->nature = fields[4];
        entry->egg = fields[5];
        memcpy(entry->evs, fields + 6, sizeof entry->evs);
        memcpy(entry->ivs, fields + 12, sizeof entry->ivs);
        memcpy(entry->base, fields + 18, sizeof entry->base);
        field[strcspn(field, "\n")] = 0;
        snprintf(entry->name, sizeof entry->name, "%.31s", field);
    }
    return ds_done(stream, child) && header;
}

static bool open_game(int index) {
    message("");
    if (generation != 3) {
        if (!open_ds(games[index].path)) return false;
    } else {
        size_t n = read_save(games[index].path);
        const char *error = pd_save_parse(&save, bytes, n, games[index].layout);
        if (!error) error = pd_save_mismatch(&save);
        message(error);
        if (error) return false;
    }
    selected = index;
    box = -1;
    at = PD_AT_NONE;
    return true;
}

static void select_mon(int slot) {
    if (generation != 3) {
        ds_selected = &ds_mons[box+1][slot];
        if (!ds_selected->species) return;
        if (ds_selected->egg) { message("Eggs cannot be edited."); return; }
        at = slot;
        species = ds_selected->species;
        nature = ds_selected->nature;
        level = ds_selected->level;
        memcpy(evs, ds_selected->evs, sizeof evs);
        memcpy(ivs, ds_selected->ivs, sizeof ivs);
        editing = true;
        message("");
        return;
    }
    int location = box < 0 ? PD_AT_PARTY(slot) : PD_AT_BOX(box, slot);
    const char *error = pd_save_editable(&save, location);
    message(error);
    if (error || !pd_save_mon_at(&save, location, &mon)) return;
    struct pd_box_mon record;
    if (!pd_save_record_at(&save, location, &record)) return;
    at = location;
    species = pd_box_mon_species(&record);
    nature = pd_box_mon_personality(&record) % 25;
    level = pd_save_level_at(&save, at);
    pd_box_mon_evs(&record, evs);
    pd_box_mon_ivs(&record, ivs);
    editing = true;
}

static int total(void) {
    return evs[0] + evs[1] + evs[2] + evs[3] + evs[4] + evs[5];
}

static void set_ev(int i, int value) {
    int limit = 510 - total() + evs[i];
    if (limit > 255) limit = 255;
    if (limit < 0) limit = 0;
    evs[i] = value < 0 ? 0 : value > limit ? limit : value;
    message("");
}

// Keep the original file and replace it only after the new save has been written.
static bool write_copy(char *template, const void *data, size_t len, mode_t mode) {
    int fd = mkstemp(template);
    if (fd < 0) return false;
    FILE *file = fdopen(fd, "wb");
    if (!file) { close(fd); unlink(template); return false; }
    bool ok = !fchmod(fd, mode & 0777) && fwrite(data, 1, len, file) == len &&
              !fflush(file) && !fsync(fd);
    if (fclose(file)) ok = false;
    if (!ok) unlink(template);
    return ok;
}

static void apply(void) {
    confirming = false;
    const char *path = games[selected].path;
    if (emulator_running()) { message("Close the game before applying."); return; }
    if (generation != 3) {
        char values[8][16];
        snprintf(values[0], sizeof values[0], "%d", box);
        snprintf(values[1], sizeof values[1], "%d", at);
        for (int i = 0; i < 6; i++) snprintf(values[i+2], sizeof values[0], "%d", evs[i]);
        pid_t child;
        FILE *stream = ds_call(&child, "apply", path, values);
        if (!stream) { message("Could not open DS save writer."); return; }
        char reply[160] = "Could not update the DS save.";
        char line[160];
        while (fgets(line, sizeof line, stream)) snprintf(reply, sizeof reply, "%s", line);
        if (ds_done(stream, child)) {
            int current_box = box;
            open_game(selected);
            box = current_box;
            editing = false;
        }
        reply[strcspn(reply, "\n")] = 0;
        message(reply);
        return;
    }
    size_t len = read_save(path);
    if (len != save.rawLen || memcmp(bytes, save.raw, len)) {
        message("Save changed. Reopen it before editing.");
        return;
    }
    const char *error = pd_save_set_evs(&save, at, evs);
    if (!error) error = pd_save_build(&save, bytes);
    if (error) { message(error); return; }
    char backup[PATH_MAX + 32], temp[PATH_MAX + 32];
    snprintf(backup, sizeof backup, "%s.ev-backup.XXXXXX", path);
    snprintf(temp, sizeof temp, "%s.ev-edit.XXXXXX", path);
    struct stat status;
    if (stat(path, &status) || !write_copy(backup, save.raw, len, status.st_mode) ||
        !write_copy(temp, bytes, len, status.st_mode)) {
        message("Unable to back up or write the save.");
        return;
    }
    if (emulator_running() || read_save(path) != len || memcmp(bytes, save.raw, len) || rename(temp, path)) {
        unlink(temp);
        message("Save changed or could not be replaced.");
        return;
    }
    open_game(selected);
    editing = false;
    message("EVs saved. Original backed up.");
}

static void text(struct pd_canvas *c, int x, int y, const char *s) {
    pd_text_fit(c, x, y, WIDTH - x - 5, s, 0xEDF2F8, PD_NO_SHADOW);
}

static void button(struct pd_canvas *c, int x, int y, int w, const char *s) {
    pd_round_rect(c, x, y, w, 23, 3, 0x29445E);
    pd_text_fit(c, x + 5, y + 5, w - 9, s, 0xFFFFFF, PD_NO_SHADOW);
}

static void draw(struct pd_canvas *c, int game, int page) {
    char label[128];
    pd_fill(c, 0, 0, WIDTH, HEIGHT, 0x141F2B);
    if (editing) {
        snprintf(label, sizeof label, "Edit EVs   %s   Lv%d", generation == 3 ? mon.nickname : ds_selected->name, level);
        text(c, 8, 7, label);
        snprintf(label, sizeof label, "%d / 510 EVs   |   %d remaining", total(), 510-total());
        text(c, 8, 24, label);
        text(c, 255, 40, "EV  Stat");
        int stats[6];
        if (generation == 3) pd_save_stats(species, level, ivs, evs, nature, stats);
        else for (int i = 0; i < 6; i++) {
            int value = (2 * ds_selected->base[i] + ivs[i] + evs[i]/4) * level / 100;
            int bias = (i == 1 + nature/5) - (i == 1 + nature%5);
            stats[i] = i ? (value + 5) * (100 + 10 * bias) / 100 : species == 292 ? 1 : value + level + 10;
        }
        for (int i = 0; i < 6; i++) {
            int y = ROW_Y + i * ROW_H;
            text(c, 8, y + 5, labels[i]);
            pd_fill(c, BAR_X, y + 10, BAR_W, 5, 0x405269);
            int knob = BAR_X + evs[i] * (BAR_W - 1) / 255;
            pd_fill(c, BAR_X, y + 10, knob - BAR_X + 1, 5, 0x69BCD5);
            pd_round_rect(c, knob - 3, y + 4, 7, 17, 2, 0xF0D983);
            if (generation != 3 && !ds_selected->base[0])
                snprintf(label, sizeof label, "%3d   --", evs[i]);
            else snprintf(label, sizeof label, "%3d  %3d", evs[i], stats[i]);
            button(c, 216, y, 17, "-");
            button(c, 235, y, 17, "+");
            text(c, 255, y + 5, label);
        }
        button(c, 8, 209, 90, "Reset all");
        button(c, 110, 209, 91, "Cancel");
        button(c, 215, 209, 97, "Apply");
        if (confirming) {
            pd_fill(c, 20, 65, 280, 101, 0x24394D);
            text(c, 32, 79, "Apply these EVs to the save?");
            text(c, 32, 99, "An original copy will be kept.");
            button(c, 35, 130, 105, "Cancel");
            button(c, 171, 130, 109, "Confirm");
        }
    } else if (!generation) {
        text(c, 8, 7, "Choose a generation");
        button(c, 8, 40, 304, "Gen 3   Ruby / Sapphire / Emerald / FireRed / LeafGreen");
        button(c, 8, 84, 304, "Gen 4   Diamond / Pearl / Platinum / HeartGold / SoulSilver");
        button(c, 8, 128, 304, "Gen 5   Black / White / Black 2 / White 2");
        button(c, 111, 209, 88, "Exit");
    } else if (game < 0) {
        snprintf(label, sizeof label, "Choose a Gen %d game and save", generation);
        text(c, 8, 7, label);
        if (!count) text(c, 8, 45, "No compatible ROM and save pairs.");
        for (int i = 0; i < 7 && page*7+i < count; i++) {
            int j = page*7+i;
            const char *base = strrchr(games[j].path, '/');
            snprintf(label, sizeof label, "%s | %s | %s",
                     games[j].trainer[0] ? games[j].trainer : "Unknown", games[j].card,
                     base ? base+1 : games[j].path);
            button(c, 8, 26+i*25, 304, label);
        }
        button(c, 8, 209, 91, "Previous");
        button(c, 111, 209, 88, "Back");
        button(c, 213, 209, 99, "Next");
    } else {
        char trainer[32];
        if (generation == 3) pd_save_trainer_name(&save, trainer, sizeof trainer);
        else snprintf(trainer, sizeof trainer, "%s", ds_trainer);
        snprintf(label, sizeof label, "%s  |  %s", games[game].title, trainer);
        text(c, 8, 7, label);
        if (box < 0) strcpy(label, "Party");
        else snprintf(label, sizeof label, "Box %d  |  Page %d / 3", box+1, page+1);
        text(c, 8, 24, label);
        int slots = box < 0 ? 6 : 10;
        for (int i = 0; i < slots; i++) {
            struct pd_mon entry;
            int slot = box < 0 ? PD_AT_PARTY(i) : PD_AT_BOX(box, page*10+i);
            const struct ds_mon *ds = &ds_mons[box+1][box < 0 ? i : page*10+i];
            if (generation == 3 ? pd_save_mon_at(&save, slot, &entry) : ds->species) {
                snprintf(label, sizeof label, "%s Lv%d", generation == 3 ? entry.nickname : ds->name,
                         generation == 3 ? entry.level : ds->level);
                button(c, 8+(i%2)*155, 44+(i/2)*29, 147, label);
            }
        }
        button(c, 8, 209, 91, "Previous");
        button(c, 111, 209, 88, "Save list");
        button(c, 213, 209, 99, "Next");
    }
    if (!confirming) text(c, 8, 195, notice);
}

static void tap(int x, int y, int *game, int *page, bool *running) {
    if (!generation) {
        if (x >= 8 && x < 312)
            for (int i = 0; i < 3; i++)
                if (y >= 40 + i*44 && y < 63 + i*44) choose_generation(3+i);
        if (y >= 209 && x >= 111 && x < 199) *running = false;
        return;
    }
    if (confirming) {
        if (y >= 130 && y < 154) {
            if (x >= 171 && x < 280) apply();
            else if (x >= 35 && x < 140) confirming = false;
        }
        return;
    }
    if (editing) {
        if (y >= ROW_Y && y < ROW_Y + 6 * ROW_H && x >= BAR_X-8 && x <= BAR_X+BAR_W+5) {
            drag = (y - ROW_Y)/ROW_H;
            set_ev(drag, (x - BAR_X) * 255 / (BAR_W - 1));
        } else if (y >= ROW_Y && y < ROW_Y + 6 * ROW_H && x >= 216 && x < 252) {
            int row = (y - ROW_Y) / ROW_H;
            set_ev(row, evs[row] + (x < 234 ? -1 : 1));
        } else if (y >= 209) {
            if (x < 99) memset(evs, 0, sizeof evs);
            else if (x < 202) { editing = false; message(""); }
            else confirming = true;
        }
        return;
    }
    if (y >= 209) {
        if (x >= 110 && x < 202) {
            if (*game < 0) { generation = 0; *page = 0; message(""); }
            else { *game = -1; *page = 0; message(""); }
            return;
        }
        int direction = x < 110 ? -1 : 1;
        if (*game < 0) {
            if (*page + direction >= 0 && (*page + direction)*7 < count) *page += direction;
        } else {
            int position = box < 0 ? 0 : box*3 + *page + 1;
            position += direction;
            if (position >= 0 && position <= box_count()*3) {
                box = position ? (position-1)/3 : -1;
                *page = position ? (position-1)%3 : 0;
            }
        }
    } else if (*game < 0 && y >= 26 && y < 201) {
        int index = *page*7+(y-26)/25;
        if (index < count && open_game(index)) { *game = index; *page = 0; }
    } else if (*game >= 0 && y >= 44 && y < 189) {
        int i = (y-44)/29*2 + (x >= 160);
        if (i < (box < 0 ? (generation == 3 ? pd_save_party_count(&save) : 6) : 10)) select_mon(box < 0 ? i : *page*10+i);
    }
}

static void draw_brand(SDL_Renderer *renderer) {
    SDL_SetRenderDrawColor(renderer, 0, 0, 0, 255);
    SDL_RenderClear(renderer);
    char *base = SDL_GetBasePath();
    char path[PATH_MAX];
    int length = base ? snprintf(path, sizeof path, "%spokedaisy-ev-logo.bmp", base) : -1;
    SDL_free(base);
    SDL_Surface *logo = length > 0 && (size_t)length < sizeof path ? SDL_LoadBMP(path) : NULL;
    if (logo) {
        SDL_Texture *icon = SDL_CreateTextureFromSurface(renderer, logo);
        int width, height;
        if (icon && SDL_GetRendererOutputSize(renderer, &width, &height) == 0) {
            int size = (width < height ? width : height) * 3 / 5;
            SDL_Rect center = {(width - size) / 2, (height - size) / 2, size, size};
            SDL_RenderCopy(renderer, icon, NULL, &center);
        }
        if (icon) SDL_DestroyTexture(icon);
        SDL_FreeSurface(logo);
    }
    SDL_RenderPresent(renderer);
}

int main(int argc, char **argv) {
    if (SDL_Init(SDL_INIT_VIDEO)) {
        fprintf(stderr, "Video: %s\n", SDL_GetError());
        return 1;
    }
    SDL_SetHint(SDL_HINT_TOUCH_MOUSE_EVENTS, "1");
    int display = SDL_GetNumVideoDisplays() > 1 ? 1 : 0;
    for (int i = 0; i < SDL_GetNumVideoDisplays(); i++)
        if (SDL_GetDisplayName(i) && strstr(SDL_GetDisplayName(i), "DSI-1")) display = i;
    SDL_Renderer *brand = NULL;
    if (SDL_GetNumVideoDisplays() == 2) {
        int upper = SDL_WINDOWPOS_CENTERED_DISPLAY(1 - display);
        SDL_Window *brand_window = SDL_CreateWindow("PokeDaisy", upper, upper,
                                                   WIDTH, HEIGHT, SDL_WINDOW_FULLSCREEN_DESKTOP);
        if (brand_window) brand = SDL_CreateRenderer(brand_window, -1, 0);
        if (brand) draw_brand(brand);
    }
    int center = SDL_WINDOWPOS_CENTERED_DISPLAY(display);
    SDL_Window *window = SDL_CreateWindow("PokeDaisy EV Editor", center, center,
                                          WIDTH, HEIGHT, SDL_WINDOW_FULLSCREEN_DESKTOP);
    SDL_Renderer *renderer = window ? SDL_CreateRenderer(window, -1, 0) : NULL;
    if (!renderer) { fprintf(stderr, "%s\n", SDL_GetError()); SDL_Quit(); return 1; }
    SDL_RenderSetLogicalSize(renderer, WIDTH, HEIGHT);
    SDL_Texture *texture = SDL_CreateTexture(renderer, SDL_PIXELFORMAT_RGB888,
                                             SDL_TEXTUREACCESS_STREAMING, WIDTH, HEIGHT);
    if (!texture) { SDL_Quit(); return 1; }
    SDL_ShowCursor(SDL_DISABLE);
    char *base = SDL_GetBasePath();
    snprintf(ds_helper, sizeof ds_helper, "%s%s", base ? base : "./", "pokedaisy-ev-nds.py");
    SDL_free(base);
    int game = -1, page = 0;
    bool running = true;
    bool exit_tool = false;
    struct pd_canvas canvas;
    pd_canvas_init(&canvas, WIDTH, HEIGHT, pixels);
    while (running) {
        draw(&canvas, game, page);
        SDL_UpdateTexture(texture, NULL, pixels, WIDTH * sizeof pixels[0]);
        SDL_RenderClear(renderer);
        SDL_RenderCopy(renderer, texture, NULL, NULL);
        SDL_RenderPresent(renderer);
        SDL_Event e;
        if (!SDL_WaitEventTimeout(&e, 50)) continue;
        if (e.type == SDL_QUIT ||
            (e.type == SDL_WINDOWEVENT && e.window.event == SDL_WINDOWEVENT_CLOSE &&
             e.window.windowID == SDL_GetWindowID(window))) {
            exit_tool = true;
            running = false;
        }
        if (brand && e.type == SDL_WINDOWEVENT && e.window.event == SDL_WINDOWEVENT_EXPOSED &&
            e.window.windowID == SDL_GetWindowID(SDL_RenderGetWindow(brand))) draw_brand(brand);
        if (e.type == SDL_KEYDOWN && (e.key.keysym.sym == SDLK_ESCAPE || e.key.keysym.sym == SDLK_BACKSPACE)) {
            if (confirming) confirming = false;
            else if (editing) editing = false;
            else if (game >= 0) { game = -1; page = 0; }
            else if (generation) { generation = 0; page = 0; message(""); }
            else running = false;
        }
        if (e.type == SDL_MOUSEBUTTONDOWN && e.button.button == SDL_BUTTON_LEFT)
            tap(e.button.x, e.button.y, &game, &page, &running);
        if (e.type == SDL_MOUSEMOTION && drag >= 0)
            set_ev(drag, (e.motion.x - BAR_X) * 255 / (BAR_W - 1));
        if (e.type == SDL_MOUSEBUTTONUP) drag = -1;
    }
    SDL_Quit();
    if (argc == 3 && !exit_tool) {
        execl(argv[1], argv[1], "--data", argv[2], (char *)NULL);
        perror(argv[1]);
        return 1;
    }
    return 0;
}
