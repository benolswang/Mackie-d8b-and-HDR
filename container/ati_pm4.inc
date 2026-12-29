/* SPDX-License-Identifier: GPL-2.0-or-later */
/* Rage 128 drawing packets, added to QEMU by patch_ati.py in December 2026. */
/*
 * Rage 128 PM4 type-3 2D packets, 8/16/24/32bpp, as used by the SciTech
 * Nucleus driver. Layouts were taken from the traffic the driver sends.
 */
typedef struct Pm4Ctx {
    uint32_t gmc, fg, bg;
    uint32_t doff, dstride, soff, sstride;
    int bypp, x0, y0, x1, y1; /* clip, inclusive */
    int dl, dt, dr, db;       /* dirty box */
} Pm4Ctx;

static inline int sx14(uint32_t v)
{
    return sextract32(v, 0, 14);
}

static uint32_t rop3(uint8_t rop, uint32_t p, uint32_t s, uint32_t d)
{
    uint32_t r = 0;
    for (int i = 0; i < 8; i++) {
        if (rop & (1 << i)) {
            r |= (i & 4 ? p : ~p) & (i & 2 ? s : ~s) & (i & 1 ? d : ~d);
        }
    }
    return r;
}

static void pm4_px(ATIVGAState *s, Pm4Ctx *c, int x, int y, uint32_t src)
{
    if (x < c->x0 || x > c->x1 || y < c->y0 || y > c->y1) {
        return;
    }
    uint64_t o = (uint64_t)c->doff + (uint64_t)y * c->dstride + x * c->bypp;
    if (o + c->bypp > s->vga.vram_size) {
        return;
    }
    uint8_t *p = s->vga.vram_ptr + o, rop = c->gmc >> 16;
    uint32_t v = rop == 0xcc ? src : rop == 0xf0 ? c->fg :
                 rop3(rop, c->fg, src, ldn_le_p(p, c->bypp));
    stn_le_p(p, c->bypp, v);
    c->dt = MIN(c->dt, y);
    c->db = MAX(c->db, y);
}

/* parse master control word and the optional fields it announces */
static uint32_t pm4_setup(ATIVGAState *s, Pm4Ctx *c, uint32_t *d, uint32_t n)
{
    static const int bpps[16] = { [2] = 1, [3] = 2, [4] = 2, [5] = 3, [6] = 4 };
    uint32_t i = 0;
    c->gmc = d[i++];
    c->bypp = bpps[(c->gmc >> 8) & 15];
    c->doff = c->soff = s->regs.default_offset;
    c->dstride = c->sstride = (s->regs.default_pitch & 0x3ff) * 8 * c->bypp;
    c->x0 = c->y0 = 0;
    c->x1 = c->y1 = 0x1fff;
    c->dt = INT_MAX;
    c->db = -1;
    if (c->gmc & 1 && i < n) {
        c->soff = (d[i] & 0x1fffff) << 5;
        c->sstride = ((d[i++] >> 21) & 0x3ff) * 8 * c->bypp;
    }
    if (c->gmc & 2 && i < n) {
        c->doff = (d[i] & 0x1fffff) << 5;
        c->dstride = ((d[i++] >> 21) & 0x3ff) * 8 * c->bypp;
    }
    if (c->gmc & 4) {
        i++; /* source clip */
    }
    if (c->gmc & 8 && i + 1 < n) {
        c->x0 = sx14(d[i]);
        c->y0 = sx14(d[i++] >> 16);
        c->x1 = sx14(d[i]);
        c->y1 = sx14(d[i++] >> 16);
    }
    if (((c->gmc >> 4) & 15) == 13 && i < n) {
        c->fg = d[i++]; /* solid brush */
    }
    return i;
}

static void pm4_done(ATIVGAState *s, Pm4Ctx *c)
{
    if (c->db >= c->dt) {
        uint64_t a = c->doff + (uint64_t)c->dt * c->dstride;
        uint64_t e = c->doff + (uint64_t)(c->db + 1) * c->dstride;
        e = MIN(e, s->vga.vram_size);
        if (a < e) {
            memory_region_set_dirty(&s->vga.vram, a, e - a);
        }
    }
}

static void pm4_blit(ATIVGAState *s, Pm4Ctx *c, int sx, int sy, int dx, int dy,
                     int w, int h, bool key, uint32_t keyclr)
{
    if (w <= 0 || h <= 0 || w > 0x1fff || h > 0x1fff) {
        return;
    }
    /* copy the source first: overlapping moves are the common case */
    g_autofree uint8_t *t = g_malloc0((size_t)w * h * c->bypp);
    int sl = w * c->bypp;
    for (int y = 0; y < h; y++) {
        int64_t o = (int64_t)c->soff + (int64_t)(sy + y) * c->sstride +
                    sx * c->bypp;
        if (o >= 0 && o + sl <= s->vga.vram_size) {
            memcpy(t + (size_t)y * sl, s->vga.vram_ptr + o, sl);
        }
    }
    for (int y = 0; y < h; y++) {
        for (int x = 0; x < w; x++) {
            uint32_t v = ldn_le_p(t + (size_t)y * sl + x * c->bypp, c->bypp);
            if (!key || v != keyclr) {
                pm4_px(s, c, dx + x, dy + y, v);
            }
        }
    }
}

static void pm4_line(ATIVGAState *s, Pm4Ctx *c, int x, int y, int x2, int y2)
{
    int ax = abs(x2 - x), ay = -abs(y2 - y), e = ax + ay;
    int ix = x < x2 ? 1 : -1, iy = y < y2 ? 1 : -1;
    while (1) {
        pm4_px(s, c, x, y, c->fg);
        if (x == x2 && y == y2) {
            break;
        }
        int e2 = 2 * e;
        if (e2 >= ay) {
            e += ay;
            x += ix;
        }
        if (e2 <= ax) {
            e += ax;
            y += iy;
        }
    }
}

void ati_pm4_type3(ATIVGAState *s, uint32_t op, uint32_t *d, uint32_t n)
{
    Pm4Ctx c = { 0 };
    uint32_t i;
    bool ok = false;

    if (op == 0x10 || op == 0x1f || op == 0x26) {
        return; /* NOP, setup and wait packets: nothing to draw */
    }
    i = pm4_setup(s, &c, d, n);
    if (c.bypp && c.dstride) {
        uint32_t brush = (c.gmc >> 4) & 15, srct = (c.gmc >> 12) & 3;
        switch (op) {
        case 0x9a: /* PAINT_MULTI: x|y, w|h pairs */
            ok = brush == 13;
            for (; ok && i + 1 < n; i += 2) {
                int x = sx14(d[i] >> 16), y = sx14(d[i]);
                int w = d[i + 1] >> 16 & 0x3fff, h = d[i + 1] & 0x3fff;
                for (int yy = 0; yy < h; yy++) {
                    for (int xx = 0; xx < w; xx++) {
                        pm4_px(s, &c, x + xx, y + yy, c.fg);
                    }
                }
            }
            break;
        case 0x95: /* POLYLINE: y|x points */
            ok = brush == 13;
            for (; ok && i + 1 < n; i++) {
                pm4_line(s, &c, sx14(d[i]), sx14(d[i] >> 16),
                         sx14(d[i + 1]), sx14(d[i + 1] >> 16));
            }
            break;
        case 0x94: /* HOSTDATA_BLT: [fg bg] y|x h|w dwords data */
        {
            uint32_t fg = 0, bg = 0;
            if (srct < 2) {
                fg = d[i++];
                bg = d[i++];
            }
            if (i + 3 > n) {
                break;
            }
            int x = sx14(d[i]), y = sx14(d[i] >> 16);
            int w = d[i + 1] & 0x3fff, h = d[i + 1] >> 16 & 0x3fff;
            uint32_t cnt = MIN(d[i + 2], n - i - 3);
            uint8_t *p = (uint8_t *)&d[i + 3], *e = p + cnt * 4;
            bool ba = (c.gmc >> 24 & 7) == 4; /* rows are byte aligned */
            ok = true;
            if (srct < 2) {
                uint32_t bit = 0;
                for (int yy = 0; yy < h; yy++) {
                    for (int xx = 0; xx < w; xx++, bit++) {
                        if (p + bit / 8 >= e) {
                            break;
                        }
                        int b = c.gmc & 0x4000 ? bit & 7 : 7 - (bit & 7);
                        bool on = p[bit / 8] >> b & 1;
                        if (on || srct == 0) {
                            pm4_px(s, &c, x + xx, y + yy, on ? fg : bg);
                        }
                    }
                    bit = ba ? ROUND_UP(bit, 8) : bit;
                }
            } else {
                for (int yy = 0; yy < h; yy++) {
                    for (int xx = 0; xx < w && p + c.bypp <= e; xx++) {
                        pm4_px(s, &c, x + xx, y + yy, ldn_le_p(p, c.bypp));
                        p += c.bypp;
                    }
                    if (!ba) {
                        p = (uint8_t *)&d[i + 3] + ROUND_UP(p -
                                             (uint8_t *)&d[i + 3], 4);
                    }
                }
            }
            break;
        }
        case 0x9b: /* BITBLT_MULTI: src x|y, dst x|y, w|h */
            for (; i + 2 < n; i += 3) {
                ok = true;
                pm4_blit(s, &c, sx14(d[i] >> 16), sx14(d[i]),
                         sx14(d[i + 1] >> 16), sx14(d[i + 1]),
                         d[i + 2] >> 16 & 0x3fff, d[i + 2] & 0x3fff, false, 0);
            }
            break;
        }
        pm4_done(s, &c);
    }
    if (!ok || qemu_loglevel_mask(CPU_LOG_EXEC)) {
        g_autoptr(GString) t = g_string_new(NULL);
        for (i = 0; i < n && i < 16; i++) {
            g_string_append_printf(t, " %08x", d[i]);
        }
        qemu_log("PM4%s op %02x n %u:%s\n", ok ? "" : " TODO", op, n, t->str);
    }
}
