// SPDX-License-Identifier: GPL-3.0-or-later
// Draw only while paused. Coordinates are in Peel's 640 x 480 logical panels.
#define BOS_EDGE     (pm_light ? 0xB4CDE7u : 0x2D4972u)
#define BOS_SELECTED (pm_light ? 0xD8F2FFu : 0x134268u)
#define BOS_PINK     (pm_light ? 0xAD3368u : 0xFF91C4u)

static void bos_canvas(void) {
    const uint32_t color=pm_light?0xEAF3FF:0x071127;
    for (int y=pm_oy;y<pm_oy+pm_H/2;y++) {
        uint32_t *row=pm_px+(size_t)y*pm_pitch;
        for (int x=0;x<pm_W;x++) row[x]=color;
    }
    const unsigned colors[]={0x54DAFF,0x5AA9FF,0x997CFF,0xF082C3};
    for (int i=0;i<4;i++) pm_box(i*160,0,160,3,0,colors[i],255,0,0);
}

static void bos_emblem(void) {
    static const unsigned char rgba[]={
#include "emblem.inc"
    };
    int side=pm_u(60);
    for (int y=0;y<side;y++) for (int x=0;x<side;x++) {
        const unsigned char *p=rgba+4*((y*96/side)*96+x*96/side);
        pm_blend(pm_u(17)+x,pm_u(13)+y,(p[0]<<16)|(p[1]<<8)|p[2],p[3]);
    }
}

static void pm_draw_top(const struct pm_view *v) {
    pm_oy=0;
    bos_canvas();
    bos_emblem();
    pm_row_text(86,30,0,30,1,PM_INK,"Peel");
    pm_row_text(87,60,0,16,1,PM_ACCENT,"ButterflyOS Edition");
    char status[48];
    if (v->battery>=0) snprintf(status,sizeof status,"%s    %d%%",v->clock,v->battery);
    else snprintf(status,sizeof status,"%s",v->clock);
    pm_row_text(614,42,2,18,1,PM_INK,status);
    pm_box(360,26,100,32,16,BOS_SELECTED,255,BOS_EDGE,255);
    for (int i=0;i<2;i++) pm_box(374+i*6,36,3,12,1,PM_ACCENT,255,0,0);
    pm_row_text(418,42,1,15,1,PM_ACCENT,pm_pick(v->lang,"Paused","일시정지","已暂停","已暫停"));

    // The preview and timestamp follow the selected save slot in Save / Load.
    pm_box(20,83,600,132,13,PM_PANEL,255,BOS_EDGE,255);
    pm_thumb(34,97,173,104,8,v);
    if (pm_textw(22,1,v->title)<=pm_u(380))
        pm_row_text(224,119,0,22,1,PM_INK,v->title);
    else pm_para(224,94,378,18,22,2,PM_INK,v->title);
    pm_row_text(224,156,0,17,0,PM_ACCENT,v->sub);
    char cpu[32], gpu[32];
    pm_temperature(cpu,sizeof cpu,"CPU",v->temperatures.cpu);
    pm_temperature(gpu,sizeof gpu,"GPU",v->temperatures.gpu);
    pm_row_text(224,187,0,16,1,PM_DIM,cpu);
    pm_row_text(360,187,0,16,1,PM_DIM,gpu);

    pm_box(20,227,600,122,13,PM_HERO,255,BOS_EDGE,255);
    char label[256];
    snprintf(label,sizeof label,"%.248s",v->label[v->sel]?v->label[v->sel]:"");
    int width=560;
    if (v->stepper[v->sel] && *v->value[v->sel]) {
        char value[96];
        snprintf(value,sizeof value,"%s",v->value[v->sel]);
        pm_fit(value,18,1,220);
        width-=20+(int)ceil(pm_textw(18,1,value)/pm_X);
        pm_row_text(600,252,2,18,1,PM_ACCENT,value);
    }
    pm_fit(label,21,1,width);
    pm_row_text(40,252,0,21,1,PM_INK,label);
    pm_para(40,272,558,17,22,3,PM_DIM,v->help[v->sel]?v->help[v->sel]:"");

    if (v->options && v->keys) {
        pm_box(20,361,600,103,13,PM_PANEL,255,BOS_EDGE,255);
        pm_row_text(320,394,1,17,1,PM_INK,v->keys);
        pm_row_text(320,432,1,16,1,PM_ACCENT,"Left / Right   Adjust       A   Change       L1 / R1   Tabs");
        return;
    }
    const char *keys[]={"M + R1","M + L1","M + R2","M + Y","M + SELECT","M + START"};
    const char *actions[]={"Save state","Load state","Fast-forward","FPS","Screenshot","Quit game"};
    pm_box(20,361,600,103,13,PM_PANEL,255,BOS_EDGE,255);
    for (int i=0;i<6;i++) {
        int x=120+(i%3)*200, y=378+(i/3)*49;
        pm_row_text(x,y,1,15,1,i==5?BOS_PINK:PM_ACCENT,keys[i]);
        pm_row_text(x,y+20,1,15,0,PM_INK,actions[i]);
    }
    for (int i=1;i<3;i++) pm_box(20+200*i,374,1,77,0,BOS_EDGE,255,0,0);
}
