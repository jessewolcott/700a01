/* Animated self-test screen for the 700A01 BIOS.
 *
 * Runs from RAM at 803F0000. The BIOS only redraws a few times between long tests, so
 * all drawing happens in the vertical blank callback. The BIOS's own frame code just
 * hands over its text list. Video memory is 2 MB; the BIOS tests it one half at a time,
 * so the screen is shown from whichever half is not being tested.
 */
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef short s16;
#include "layout.h"

#define REG(a) (*(volatile u32 *)(a))
#define GP0 REG(0xBF801810)
#define GP1 REG(0xBF801814)
#define D2_MADR REG(0xBF8010A0)
#define D2_BCR  REG(0xBF8010A4)
#define D2_CHCR REG(0xBF8010A8)

/* routines and data in the stock BIOS program */
typedef struct { s16 x, y, w, h; } RECT;
#define LoadImage     ((int (*)(RECT *, const void *))0x803C4E0C)
#define StoreImage    ((int (*)(RECT *, void *))0x803C4E6C)
#define DrawSync      ((int (*)(int))0x803C4B60)
#define PutDispEnv    ((void *(*)(void *))0x803C5390)
#define VSyncCallback ((void *(*)(void (*)(void)))0x803C8194)
#define stock_load_ui ((void (*)(void))0x803C08D0)
#define KICK_WATCHDOG() (*(volatile u16 *)0xBF5C0000 = 0)
#define FONT_CLUT  ((const void *)0x803CEDAC)
#define FONT_IMAGE ((const void *)0x803CE1AC)
#define DISP_ENV   ((void *)0x803D2500)
#define ART_RAM    ((u32 *)0x80300000)      /* outside the pattern buffers of the VRAM test */

#define LIST_WORDS 6144
static u32 list[LIST_WORDS];
static struct {
	volatile int paused, want, shown;
	int half, fb, drawn;
	volatile u32 *volatile text;
	int t;
} S;
static u32 *p, *tag;

static const s16 SIN[65] = { SINE_QUARTER };
static int sin_(int a) {                    /* 65536 = one turn, result +-4096 */
	int q = (a >> 14) & 3, r = a & 0x3FFF, i, f, v;
	if (q & 1) r = 0x4000 - r;
	i = r >> 8; f = r & 255;
	v = i >= 64 ? SIN[64] : SIN[i] + (((SIN[i + 1] - SIN[i]) * f) >> 8);
	return q & 2 ? -v : v;
}
#define cos_(a) sin_((a) + 0x4000)

static u32 *node(int n) {
	u32 *w = p;
	tag = p; p += n + 1;
	*w = (n << 24) | ((u32)p & 0xFFFFFF);
	return w + 1;
}
#define XY(x, y) (((u32)(y) << 16) | ((x) & 0xFFFF))
static void mode(u32 tpage) { *node(1) = 0xE1000000 | 0x200 | tpage | (S.half ? 0x800 : 0); }
static void rect(u32 cmd_col, int x, int y, int w, int h) {
	u32 *w_ = node(3); w_[0] = cmd_col; w_[1] = XY(x, y); w_[2] = XY(w, h);
}
static u32 scale(u32 c, int k) {            /* colour * k / 256, clamped */
	u32 r = (c & 255) * k >> 8, g = (c >> 8 & 255) * k >> 8, b = (c >> 16 & 255) * k >> 8;
	if (r > 255) r = 255; if (g > 255) g = 255; if (b > 255) b = 255;
	return r | g << 8 | b << 16;
}
/* clut: 0 = normal, 1 = white mask, 2 = blendable colours */
static u32 clut(int n) { return (u32)((ART_CLUT_Y + n + (S.half ? 512 : 0)) << 6 | ART_X >> 4) << 16; }

static void sprite(u32 cmd_col, int c, int x, int y, int v, int w, int h) {
	u32 *q;
	if (x >= 320 || x + w <= 0) return;
	q = node(4); q[0] = cmd_col; q[1] = XY(x, y); q[2] = clut(c) | v << 8; q[3] = XY(w, h);
}

/* a slanted band of light, clipped to the letters by the white mask */
static void sweep(int pos, int x, int y, int v, int w, int h, int y_off) {
	int top = pos - (y_off >> 2), bot = pos - ((y_off + h) >> 2), k;
	for (k = 0; k < 3; k++) {
		int in = k == 0 ? 0 : k == 1 ? 5 : 10, wd = 30 - 2 * in;
		int a = top + in, b = a + wd, c = bot + in, d = c + wd;
		u32 *q;
		if (c < 0) { if (d <= 0) return; }
		if (a < 0) a = 0; if (c < 0) c = 0; if (b > w) b = w; if (d > w) d = w;
		if (a >= b || c >= d) continue;
		q = node(9);
		q[0] = 0x2E404040;
		q[1] = XY(x + a, y);     q[2] = clut(1) | v << 8 | a;
		q[3] = XY(x + b, y);     q[4] = (u32)(ART_TPAGE | 0x20 | (S.half ? 0x800 : 0)) << 16 | v << 8 | b;
		q[5] = XY(x + c, y + h); q[6] = (v + h) << 8 | c;
		q[7] = XY(x + d, y + h); q[8] = (v + h) << 8 | d;
	}
}

static void star(u32 col, int cx, int cy, int r, int waist, int a) {
	int i, x0 = 0, y0 = 0, x, y, d;
	for (i = 0; i <= 8; i++) {
		d = i & 1 ? waist : (i & 2 ? r * 4 / 5 : r);
		x = cx + ((sin_(a + i * 0x2000) * d + 2048) >> 12);
		y = cy - ((cos_(a + i * 0x2000) * d + 2048) >> 12);
		if (i) { u32 *q = node(4); q[0] = 0x20000000 | col; q[1] = XY(cx, cy); q[2] = XY(x0, y0); q[3] = XY(x, y); }
		x0 = x; y0 = y;
	}
}

#define IMPACT 17
static void build(void) {
	static const u8 line_y[4] = { 15, 30, 45, 57 }, line_w[4] = { 40, 58, 30, 48 };
	int t = S.t, i, ox, sx, bounce, beat, glow, flash, fy = S.fb * 240 + S.half * 512;
	u32 *q;

	p = list;
	q = node(3);
	q[0] = 0xE3000000 | fy << 10; q[1] = 0xE4000000 | (fy + 239) << 10 | 319; q[2] = 0xE5000000 | fy << 11;
	mode(0);

	/* motion: DDR flies in from the left, SHINE from the right, both land by IMPACT */
	i = t < 12 ? 12 - t : 0;               ox = -(i * i * 9 / 4);
	i = t < IMPACT ? IMPACT - t : 0; if (i > 12) i = 12; sx = i * i * 9 / 4;
	if (t >= 12 && t < 20) ox = (20 - t) * (t - 12) / 3;
	if (t >= IMPACT && t < IMPACT + 8) sx = -((IMPACT + 8 - t) * (t - IMPACT) / 3);
	flash = t >= IMPACT && t < IMPACT + 14 ? IMPACT + 14 - t : 0;
	beat = t > 45 ? (t - 45) % 30 : 29;    /* 120 BPM */
	beat = beat < 10 ? 10 - beat : 0;
	bounce = flash ? (flash & 2 ? flash >> 2 : -(flash >> 2)) : -(beat >> 2);
	glow = 256 + beat * 14 + flash * 34;

	/* stage: slowly turning rays */
	rect(0x60000000 | COL_BG, 0, 0, 320, 240);
	for (i = 0; i < 12; i++) {
		int a = t * 90 + i * 65536 / 12;
		q = node(6);
		q[0] = 0x30000000 | scale(COL_RAY_IN, glow); q[1] = XY(160, 135);
		q[2] = scale(COL_RAY_OUT, glow); q[3] = XY(160 + (cos_(a) * 225 >> 12), 135 + (sin_(a) * 225 >> 12));
		q[4] = q[2]; a += 2300;          q[5] = XY(160 + (cos_(a) * 225 >> 12), 135 + (sin_(a) * 225 >> 12));
	}

	/* speed lines: long streaks while the words fly in, then a gentle flicker */
	for (i = 0; i < 4; i++) {
		int w = line_w[i] + (sin_(t * 1500 + i * 17000) >> 10), x = DDR_X - 4 - i * 3 + ox, y = DDR_Y + line_y[i];
		if (t < 26) w += (26 - t) * 12;
		rect(0x60000000 | 0x882EFF, x - w, y + 1, w, 2);
		rect(0x60000000 | 0x882EFF, x - w + 1, y, w - 2, 4);
	}

	/* sparks thrown out on impact */
	if (t >= IMPACT && t < IMPACT + 34) {
		static const u32 pal[3] = { 0x6BF3FF, 0x882EFF, 0xFFC827 };
		int n = t - IMPACT, r = 60 + n * 9 - n * n / 8, k = 1 + ((34 - n) >> 3);
		for (i = 0; i < 20; i++) {
			int a = i * 3277 + (i & 3) * 700, rr = r * (12 + (i * 7 & 7)) >> 4;
			rect(0x60000000 | pal[i % 3], 164 + (cos_(a) * rr >> 12), 140 + (sin_(a) * rr * 3 >> 14), k, k);
		}
	}

	/* the words, with motion trails while they move */
	mode(ART_TPAGE | 0x20);
	if (t < IMPACT + 1) for (i = 3; i > 0; i--) {
		u32 c = 0x66000000 | (0x101010 * (4 - i));
		if (ox < -8) sprite(c, 2, DDR_X + ox - i * 14, DDR_Y, DDR_V, DDR_W, DDR_H);
		if (sx > 8)  sprite(c, 2, SHINE_X + sx + i * 14, SHINE_Y, SHINE_V, SHINE_W, SHINE_H);
	}
	sprite(0x65000000, 0, SHINE_X + sx, SHINE_Y + bounce, SHINE_V, SHINE_W, SHINE_H);
	sprite(0x65000000, 0, DDR_X + ox, DDR_Y + bounce, DDR_V, DDR_W, DDR_H);
	if (flash) {
		u32 c = 0x66000000 | 0x010101 * (flash * 9);
		sprite(c, 1, SHINE_X + sx, SHINE_Y + bounce, SHINE_V, SHINE_W, SHINE_H);
		sprite(c, 1, DDR_X + ox, DDR_Y + bounce, DDR_V, DDR_W, DDR_H);
	}
	i = t < 34 ? -1 : (t - 34) % 110;       /* band of light */
	if (i >= 0 && i < 34) {
		int pos = i * 8 - 30;
		sweep(pos, DDR_X, DDR_Y + bounce, DDR_V, DDR_W, DDR_H, 0);
		sweep(pos + DDR_X - SHINE_X, SHINE_X, SHINE_Y + bounce, SHINE_V, SHINE_W, SHINE_H, SHINE_Y - DDR_Y);
	}

	/* sparkles */
	if (t >= IMPACT + 3) {
		int n = t - IMPACT - 3, r, tw = (n + 60) % 110, a;
		r = n < 6 ? STAR_R * n / 4 : n < 12 ? STAR_R + (12 - n) * STAR_R / 12 : STAR_R + (sin_(n * 900) * 3 >> 12);
		a = n < 14 ? (14 - n) * (14 - n) * 80 : 0;
		if (tw < 16) { r += (tw < 8 ? tw : 16 - tw); a += tw * 1024; }
		star(COL_INK, STAR_X, STAR_Y + bounce, r + 5, r * 18 / 100 + 3, a);
		star(0xFFFFFF, STAR_X, STAR_Y + bounce, r, r * 18 / 100 + 1, a);
		if (n >= 5) {
			r = STAR_R * 2 / 5 + (sin_(n * 1400 + 0x8000) * 3 >> 12);
			star(COL_INK, STAR_X + 20, STAR_Y + 17 + bounce, r + 3, 4, 0);
			star(0x6BF3FF, STAR_X + 20, STAR_Y + 17 + bounce, r, 2, 0);
		}
	}
	if (flash > 6) rect(0x62000000 | 0x010101 * ((flash - 6) * 14), 0, 0, 320, 240);

	/* the BIOS's own text goes on top */
	{
		volatile u32 *n = S.text;
		if (!n) *tag |= 0xFFFFFF;
		else if (!S.half) *tag = (*tag & 0xFF000000) | ((u32)n & 0xFFFFFF);
		else {                           /* copy it, pointing at the font in the upper half */
			int guard = 2000;
			while (guard--) {
				u32 h = *n, len = h >> 24, k;
				if (len && p + len + 1 < list + LIST_WORDS) {
					q = node(len);
					for (k = 0; k < len; k++) q[k] = n[k + 1];
					if (q[0] >> 24 == 0xE1) q[0] |= 0x800;
					else if ((q[0] >> 26 & 0x39) == 0x19) q[2] |= 0x80000000;   /* textured rectangle */
				}
				if ((h & 0xFFFFFF) == 0xFFFFFF) break;
				n = (volatile u32 *)(0x80000000 | (h & 0xFFFFFF));
			}
			*tag |= 0xFFFFFF;
		}
	}
}

static int gpu_idle(void) { return !(D2_CHCR & 0x01000000) && (GP1 & 0x04000000); }

static void vblank(void) {
	S.t++;
	if (S.paused || !gpu_idle()) return;
	if (S.drawn) {                           /* show the finished frame, draw into the other */
		GP1 = 0x05000000 | (S.fb * 240 + S.half * 512) << 10;
		S.shown = S.half;
		S.fb ^= 1;
	}
	S.half = S.want;
	build();
	S.drawn = 1;
	GP1 = 0x04000002;
	D2_MADR = (u32)list & 0xFFFFFF; D2_BCR = 0; D2_CHCR = 0x01000401;
}

static void wait_idle(void) { int n = 2000000; while (!gpu_idle() && --n); }

static void load_half(int h) {
	RECT r; int y = h * 512;
	S.paused = 1; wait_idle();
	r.x = 768; r.y = y + 384; r.w = 80; r.h = 1;    LoadImage(&r, FONT_CLUT);  DrawSync(0);
	r.x = 768; r.y = y + 256; r.w = 32; r.h = 128;  LoadImage(&r, FONT_IMAGE); DrawSync(0);
	r.x = ART_X; r.y = y; r.w = 128; r.h = ART_H;   LoadImage(&r, ART_RAM);    DrawSync(0);
	r.x = ART_X; r.y = y + ART_CLUT_Y; r.w = 256; r.h = 3; LoadImage(&r, ART_RAM + ART_H * 64); DrawSync(0);
	S.paused = 0;
}

static void show_half(int h) {
	int n = 4000000;                         /* a stuck interrupt must not hang the self-test */
	S.want = h;
	while (S.shown != h && --n);
	KICK_WATCHDOG();
}

/* replaces the load_ui_graphics call in init_display */
void hook_init(void) {
	const u32 *s = (const u32 *)ART_ROM; u32 *d = ART_RAM; int i;
	stock_load_ui(); DrawSync(0);
	for (i = 0; i < ART_WORDS; i++) d[i] = s[i];
	KICK_WATCHDOG();
	S.paused = 1; S.want = S.shown = S.half = S.fb = S.drawn = 0; S.text = 0; S.t = 0;
	load_half(0); load_half(1);
	KICK_WATCHDOG();
	PutDispEnv(DISP_ENV);
	GP1 = 0x05000000 | 240 << 10;
	S.t = 0;
	VSyncCallback(vblank);
}

/* replaces DrawOTag in begin_frame */
void hook_text(u32 *ot) {
	S.text = ot;
	if (!S.paused) wait_idle();              /* the BIOS reuses the previous list next */
}

/* replace LoadImage / StoreImage / load_ui_graphics in the VRAM test */
void hook_test_load(RECT *r, void *data) {
	if (r->y) { load_half(0); show_half(0); } else show_half(1);
	S.paused = 1; wait_idle();
	LoadImage(r, data); DrawSync(0);
	S.paused = 0;
}
void hook_test_store(RECT *r, void *data) {
	S.paused = 1; wait_idle();
	StoreImage(r, data); DrawSync(0);
	S.paused = 0;
}
void hook_test_done(void) {}
