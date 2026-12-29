# SPDX-License-Identifier: GPL-2.0-or-later
# Changes to QEMU 10.0 (https://www.qemu.org), made in December 2026. Contains and modifies code from
# hw/display/ati.c, Copyright (c) 2019 BALATON Zoltan. The other files it edits are MIT-licensed.
# Adds the Rage 128 PLL register file (CLOCK_CNTL_INDEX/DATA) that QEMU's ati-vga lacks.
import sys
r=sys.argv[1]+'/hw/display/'
p=r+'ati_int.h'; s=open(p).read()
s=s.replace("    ATIVGARegs regs;","    ATIVGARegs regs;\n    uint32_t clock_cntl_index;\n    uint32_t pll[64];",1); assert 'pll[64]' in s; open(p,'w').write(s)
p=r+'ati.c'; s=open(p).read()
rd='''    case CLOCK_CNTL_INDEX ... CLOCK_CNTL_INDEX + 3:
        val = ati_reg_read_offs(s->clock_cntl_index,
                                addr - CLOCK_CNTL_INDEX, size);
        break;
    case CLOCK_CNTL_DATA ... CLOCK_CNTL_DATA + 3:
        val = ati_reg_read_offs(s->pll[s->clock_cntl_index & 0x3f],
                                addr - CLOCK_CNTL_DATA, size);
        break;
'''
wr='''    case CLOCK_CNTL_INDEX ... CLOCK_CNTL_INDEX + 3:
        ati_reg_write_offs(&s->clock_cntl_index,
                           addr - CLOCK_CNTL_INDEX, data, size);
        break;
    case CLOCK_CNTL_DATA ... CLOCK_CNTL_DATA + 3:
        if (s->clock_cntl_index & PLL_WR_EN) {
            int i = s->clock_cntl_index & 0x3f;
            ati_reg_write_offs(&s->pll[i], addr - CLOCK_CNTL_DATA, data, size);
            if (i == PPLL_REF_DIV) {
                /* atomic update completes at once */
                s->pll[i] &= ~PPLL_ATOMIC_UPDATE_R;
            }
        }
        break;
'''
a=s.index('static uint64_t ati_mm_read('); k=s.index('    case BIOS_0_SCRATCH ...',a); s=s[:k]+rd+s[k:]
a=s.index('static void ati_mm_write('); k=s.index('    case BIOS_0_SCRATCH ...',a); s=s[:k]+wr+s[k:]
a=s.index('static void ati_vga_reset('); k=s.index('    s->mode = VGA_MODE;',a)
s=s[:k]+'''    /* Clocks as left by a card BIOS: 27 MHz reference, ~143 MHz memory clock */
    memset(s->pll, 0, sizeof(s->pll));
    s->clock_cntl_index = 0;
    s->pll[PPLL_REF_DIV] = 0x3b;
    s->pll[X_MPLL_REF_FB_DIV] = 0x009c9c3b;
    s->pll[0x0d] = 1; /* XCLK_CNTL: post divider 1 */
'''+s[k:]
open(p,'w').write(s)

# ---- PM4 command engine in PIO mode: packet parser ----
p=r+'ati_int.h'; s=open(p).read()
s=s.replace("    uint32_t pll[64];","    uint32_t pll[64];\n    uint32_t pm4_cntl;\n    uint32_t pm4_hdr;\n    uint32_t pm4_n;\n    uint32_t pm4_len;\n    uint32_t *pm4_buf;",1)
s=s.replace("void ati_2d_blt(ATIVGAState *s);","void ati_2d_blt(ATIVGAState *s);\nvoid ati_pm4_push(ATIVGAState *s, uint32_t v);\nvoid ati_pm4_type3(ATIVGAState *s, uint32_t op, uint32_t *d, uint32_t n);",1); assert 'ati_pm4_push' in s
open(p,'w').write(s)
p=r+'ati.c'; s=open(p).read()
s=s.replace("    case RBBM_STATUS:\n    case GUI_STAT:","    case PM4_BUFFER_CNTL:\n        val = s->pm4_cntl;\n        break;\n    case 0x07b8: /* PM4_STAT: whole FIFO free, engine idle */\n        val = 192;\n        break;\n    case RBBM_STATUS:\n    case GUI_STAT:",1)
a=s.index('static void ati_mm_write('); k=s.index('    case BIOS_0_SCRATCH ...',a)
s=s[:k]+'''    case PM4_BUFFER_CNTL:
        s->pm4_cntl = data;
        s->pm4_len = s->pm4_n = 0;
        break;
    case 0x1000: /* PM4_FIFO_DATA_EVEN */
    case 0x1004: /* PM4_FIFO_DATA_ODD */
        ati_pm4_push(s, data);
        break;
'''+s[k:]
a=s.index('static const MemoryRegionOps ati_mm_ops')
s=s[:a]+'''void ati_pm4_push(ATIVGAState *s, uint32_t v)
{
    if (!s->pm4_buf) {
        s->pm4_buf = g_new(uint32_t, 0x4000);
    }
    if (!s->pm4_len) {
        if (v >> 30 == 2) {
            return; /* type 2: filler */
        }
        s->pm4_hdr = v;
        s->pm4_n = 0;
        s->pm4_len = v >> 30 == 1 ? 2 : ((v >> 16) & 0x3fff) + 1;
        return;
    }
    s->pm4_buf[s->pm4_n++] = v;
    if (s->pm4_n < s->pm4_len) {
        return;
    }
    uint32_t h = s->pm4_hdr, n = s->pm4_len, i;
    s->pm4_len = 0;
    switch (h >> 30) {
    case 0:
        for (i = 0; i < n; i++) {
            uint32_t reg = (h & 0x7ff) * 4 + (h & 0x8000 ? 0 : i * 4);
            ati_mm_write(s, reg, s->pm4_buf[i], 4);
        }
        break;
    case 1:
        ati_mm_write(s, (h & 0x7ff) * 4, s->pm4_buf[0], 4);
        ati_mm_write(s, ((h >> 11) & 0x7ff) * 4, s->pm4_buf[1], 4);
        break;
    case 3:
        ati_pm4_type3(s, (h >> 8) & 0xff, s->pm4_buf, n);
        break;
    }
}

'''+s[a:]
open(p,'w').write(s)
import os
extra=os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'ati_pm4.inc')
p=r+'ati_2d.c'; s=open(p).read(); s+='\n'+open(extra).read(); open(p,'w').write(s)

# ---- CRTC_STATUS: 60 Hz vertical blank ----
p=r+'ati.c'; s=open(p).read()
s=s.replace("    case PM4_BUFFER_CNTL:\n        val = s->pm4_cntl;","    case 0x005c: /* CRTC_STATUS */\n        val = qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) % 16666667 > 15600000;\n        break;\n    case PM4_BUFFER_CNTL:\n        val = s->pm4_cntl;",1); assert "CRTC_STATUS" in s
open(p,'w').write(s)

# ---- Cycle counter: a steady 400 MHz. The software measures it at start and aborts
# ("Zen Timer not supported for smx.") when the speed overflows a signed 32-bit Hz value.
p=sys.argv[1]+'/hw/i386/x86-cpu.c'; s=open(p).read()
if 'QEMU_CLOCK_VIRTUAL' not in s:
    s=s.replace("    return cpus_get_elapsed_ticks();","    return qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) * 2 / 5;",1)
    s=s.replace('#include "qemu/osdep.h"\n','#include "qemu/osdep.h"\n#include "qemu/timer.h"\n',1); assert '* 2 / 5' in s; open(p,'w').write(s)

# ---- Mouse bytes 1 ms apart, as on a real PS/2 port. The original interrupt handler
# re-enables interrupts before storing each byte, so instant delivery reverses the packet.
p=sys.argv[1]+'/hw/input/pckbd.c'; s=open(p).read()
if 'mouse bytes too' not in s:
    s=s.replace('''            s->obdata = ps2_read_data(PS2_DEVICE(&s->ps2mouse));''','''            if (s->throttle_timer) { /* mouse bytes too */
                timer_mod(s->throttle_timer,
                          qemu_clock_get_us(QEMU_CLOCK_VIRTUAL) + 1000);
            }
            s->obdata = ps2_read_data(PS2_DEVICE(&s->ps2mouse));''',1); assert 'mouse bytes too' in s; open(p,'w').write(s)

# ---- Pointer follows the viewer's pointer exactly. The software only takes relative motion
# and accelerates it. MACKIE_POINTER="POS,SCALE" gives the guest addresses of its pointer
# variables (int x,y,buttons; int16 x*scale,y*scale / int16 scale); before each mouse packet
# the position is set there. Skipped unless the variables are consistent.
p=sys.argv[1]+'/ui/vnc.c'; s=open(p).read()
if 'mackie_pointer' not in s:
    s=s.replace('static void pointer_event(VncState *vs,','''static bool mackie_pointer(int x, int y, int w, int h)
{
    static int state;
    static unsigned long pos, scl;
    int32_t p[2];
    int16_t f[2], k;

    if (!state) {
        const char *e = getenv("MACKIE_POINTER");
        state = e && sscanf(e, "%lx,%lx", &pos, &scl) == 2 ? 1 : -1;
    }
    if (state < 0) {
        return false;
    }
    cpu_physical_memory_read(pos, p, sizeof(p));
    cpu_physical_memory_read(pos + 12, f, sizeof(f));
    cpu_physical_memory_read(scl, &k, sizeof(k));
    if (k < 1 || k > 24 || p[0] < 0 || p[0] >= w || p[1] < 0 || p[1] >= h ||
        f[0] / k != p[0] || f[1] / k != p[1]) {
        return false;
    }
    p[0] = MIN(MAX(x, 0), w - 1);
    p[1] = MIN(MAX(y, 0), h - 1);
    f[0] = p[0] * k;
    f[1] = p[1] * k;
    cpu_physical_memory_write(pos, p, sizeof(p));
    cpu_physical_memory_write(pos + 12, f, sizeof(f));
    return true;
}

static void pointer_event(VncState *vs,''',1)
    s=s.replace('#include "vnc.h"\n','#include "vnc.h"\n#include "exec/cpu-common.h"\n',1)
    assert 'mackie_pointer(int x' in s and 'cpu-common.h' in s; open(p,'w').write(s)

# ---- Hold each mouse button change for at least 50 ms: the software polls the buttons and
# misses the near-instant clicks that trackpads produce. It also reads position and buttons at
# separate moments, so movement waits in the same queue; otherwise a quick click followed by a
# move turns into a drag.
p=sys.argv[1]+'/ui/vnc.c'; s=open(p).read()
if 'mackie_event' not in s:
    s=s.replace('static void pointer_event(VncState *vs,','''#define MACKIE_HOLD_MS 50
typedef struct {
    int mask, x, y, w, h;
} MackieEvent;
static struct {
    QEMUTimer *timer;
    QemuConsole *con;
    uint32_t *map;
    int sent, n, x, y;
    bool moved;
    int64_t last;
    MackieEvent q[64];
} mb;

static void mackie_run(void *opaque)
{
    while (mb.n) {
        MackieEvent e = mb.q[0];
        int64_t now = qemu_clock_get_ms(QEMU_CLOCK_REALTIME);

        if (now - mb.last < MACKIE_HOLD_MS) {
            timer_mod(mb.timer, mb.last + MACKIE_HOLD_MS);
            return;
        }
        memmove(mb.q, mb.q + 1, --mb.n * sizeof(mb.q[0]));
        if (mackie_pointer(e.x, e.y, e.w, e.h)) {
            qemu_input_queue_rel(mb.con, INPUT_AXIS_X, 0);
        } else if (mb.moved) {
            qemu_input_queue_rel(mb.con, INPUT_AXIS_X, e.x - mb.x);
            qemu_input_queue_rel(mb.con, INPUT_AXIS_Y, e.y - mb.y);
        }
        qemu_input_event_sync();
        mb.x = e.x;
        mb.y = e.y;
        mb.moved = true;
        if (e.mask != mb.sent) {
            qemu_input_update_buttons(mb.con, mb.map, mb.sent, e.mask);
            qemu_input_event_sync();
            mb.sent = e.mask;
            mb.last = now;
        }
    }
}

static void mackie_event(QemuConsole *con, uint32_t *map, MackieEvent e)
{
    int before = mb.n > 1 ? mb.q[mb.n - 2].mask : mb.sent;

    if (!mb.timer) {
        mb.timer = timer_new_ms(QEMU_CLOCK_REALTIME, mackie_run, NULL);
    }
    mb.con = con;
    mb.map = map;
    /* only the latest of several waiting moves matters; never merge into a button change */
    if (mb.n && ((e.mask == mb.q[mb.n - 1].mask && e.mask == before) ||
                 mb.n == ARRAY_SIZE(mb.q))) {
        mb.n--;
    }
    mb.q[mb.n++] = e;
    mackie_run(NULL);
}

static void pointer_event(VncState *vs,''',1)
    a=s.index('static void pointer_event(')
    t=s[a:].replace('''    if (vs->last_bmask != button_mask) {
''','''    if (!vs->absolute && !vnc_has_feature(vs, VNC_FEATURE_POINTER_TYPE_CHANGE)) {
        mackie_event(con, bmap, (MackieEvent){ button_mask, x, y, width, height });
        vs->last_bmask = button_mask;
        return;
    }

    if (vs->last_bmask != button_mask) {
''',1)
    s=s[:a]+t; assert s.count('mackie_event(con, bmap') == 1; open(p,'w').write(s)
