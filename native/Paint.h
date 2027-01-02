#pragma once
#include "Run.h"
#include "Temple.h"
#include "Foes.h"
#include "Boss.h"
#include "Scarf.h"
#include "Storm.h"
#include "Lightning.h"
#include "Crumble.h"
#include "Lanterns.h"
#include "Climb.h"
#include "Haunt.h"
#include "Reborn.h"
namespace blast
{
// When he rises from the dead in Undead.h, and when the picture goes dark before his title card.
constexpr float risesAt = 3.1f, darkenAt = 4.05f;
constexpr int ivory = 0xfffee9, cyan = 0x75faff, amber = 0xffcf4d, scarlet = 0xff354b, navy = 0x060921;
inline Tile frameOf(Tile q, int i, int w)
{
    return {q.x + i * w, q.y, w, q.h};
}
inline void Run::sprite(Tile q, float a, float b, float w, float h, float rot, int tint, float alpha,
                        int sheet)
{
    if (!w)
        w = float(q.w);
    if (!h)
        h = float(q.h);
    if (count < 3200)
        list[count++] = {a, b, w, h, rot, alpha, q.x, q.y, q.w, q.h, tint, sheet};
}
// Draws frame i of a reel with its origin at a, b. A frame is turned before it is mirrored.
inline void Run::show(const Reel &q, int i, float a, float b, int dir, float rot, float size, int tint, float alpha)
{
    const float k = size * .5f, w = q.art.w * k;
    sprite(frameOf(q.art, (i % q.frames + q.frames) % q.frames, q.art.w), a - (dir > 0 ? q.x * k : w - q.x * k),
           b - q.y * k, w * dir, q.art.h * k, rot, tint, alpha, foeSheet);
}
inline void Run::box(float a, float b, float w, float h, int color, float alpha)
{
    if (w > 0 && h > 0)
        sprite(White, a, b, w, h, 0, color, alpha);
}
// The font sheet only has capitals.
inline void Run::label(const char *str, float a, float b, float size, int tint, bool center)
{
    int n = 0;
    while (str[n])
        ++n;
    if (center)
        a -= size * (n * 6 - 1) / 2;
    for (int i = 0; i < n; ++i)
    {
        if (str[i] != ' ')
            sprite(frameOf(Alphabet, str[i] - 32, 7), rounded(a + i * 6 * size) - size, b - size, 7 * size,
                   9 * size, 0, tint);
    }
}
inline void Run::number(int n, int digits, float a, float b, int tint)
{
    char buf[12] = {};
    for (int i = digits; i > 0; --i)
    {
        buf[i - 1] = char(48 + n % 10);
        n /= 10;
    }
    label(buf, a, b, 1, tint, false);
}
inline void Run::button(int a, int b, const char *str, bool active)
{
    bool hover = inside(float(a), float(b), 179, 31);
    sprite(active ? (hover ? Select : Play) : (hover ? Focus : Sub), float(a), float(b));
    label(str, float(a + 90), float(b + 7), 2, ivory);
}
struct Prop
{
    int strip;
    float x;
    Tile art;
    float scale;
};
// Scenery standing on the temple terraces: strip index, distance from its left edge, art and scale.
inline constexpr Prop templeProps[] = {
    {0, 64, temple::House, .7f},     {0, 150, temple::Torii, .62f},  {0, 330, temple::House, .7f},
    {2, 52, temple::Maple, .75f},    {2, 20, temple::Stone, .42f},   {2, 300, temple::Stone, .42f},
    {5, 44, temple::Gallery, .75f},  {7, 22, temple::Fox, .42f},     {7, 92, temple::Ema, .5f},
    {7, 184, temple::Stone, .42f},   {10, 16, temple::Maple, .7f},   {12, 92, temple::Bell, .56f},
    {19, 110, temple::Maple, .6f},   {21, 20, temple::Fox, .42f},    {21, 88, temple::Torii, .4f},
    {28, 24, temple::House, .7f},    {28, 118, temple::Ema, .5f},    {30, 20, temple::Stone, .42f},
    {30, 96, temple::Maple, .5f},    {30, 193, temple::Hall, .75f},
    {13, 30, temple::Stone, .42f},   {14, 60, temple::Maple, .6f},   {14, 224, temple::Stone, .42f},
    {15, 66, temple::House, .7f},    {16, 60, temple::Fox, .42f},    {22, 36, temple::Fox, .42f},
    {23, 120, temple::Bell, .56f},   {24, 30, temple::Maple, .7f},   {25, 70, temple::Ema, .5f}};
inline void Run::templeBack()
{
    const Tile sky = temple::Sky;
    sprite(sky, -60 * cam / (end - 640), 0, 700, 360, 0, 0xffffff, 1, templeSheet);
    if (layered)
        return;
    // A nearer tree line scrolls faster than the sky.
    const float shift = float(int(cam * .28f) % 612);
    for (float a = -shift; a < 640; a += 612)
        sprite(temple::Trees, a, 246, 612, 126, 0, 0xffffff, 1, templeSheet);
    for (int i = 0; i < 5; ++i)
    {
        float a = float(int(i * 211 + 9000 - cam * .28f + world * (5 + i % 3 * 3)) % 1000) - 300;
        sprite(Glow, a, 232.f + i % 2 * 26, 300, 64, 0, 0x4f7ef0, .32f);
    }
}
inline void Run::templeDecor(float offset)
{
    // Pond behind the terraces. Its tile is aligned to the world so it scrolls with the stone.
    for (float a = -float(int(offset) % 192); !layered && a < 640; a += 192)
        sprite(temple::Water, a, 320, 192, 60, 0, 0xffffff, 1, templeSheet);
    for (int i = 0; i < (layered ? 0 : 26); ++i)
    {
        float a = float(int(i * 97 + 9700 - offset) % 700);
        a = a < 0 ? a + 670 : a - 30;
        box(a, float(325 + i * 7 % 30), float(8 + i % 4 * 5), 1, i % 3 ? 0x6fb4ff : ivory,
            .3f + .3f * sine(world * 2.2f + i * 1.7f));
    }
    for (const auto &p : templeProps)
    {
        const float w = rounded(p.art.w * p.scale), h = rounded(p.art.h * p.scale);
        float a = plats[p.strip].x + p.x - offset, b = plats[p.strip].y + 2 - h, lean = 0;
        if (a + w < -60 || a > 700)
            continue;
        uproot(p.strip, p.x + w / 2, a, b, lean);
        if (b > 364)
            continue;
        sprite(p.art, a, b, w, h, lean, 0xffffff, 1, templeSheet);
        if (p.art.y == temple::Stone.y && p.art.x == temple::Stone.x)
            sprite(Glow, a + w / 2 - 34, b + h * .39f - 34, 68, 68, 0, amber, .42f + .05f * sine(world * 5 + p.x));
        if (p.art.y == temple::Gallery.y && p.art.x == temple::Gallery.x)
            for (int j = 0; j < 2; ++j)
                sprite(Glow, a + w * (j ? .66f : .34f) - 30, b + h * .53f - 30, 60, 60, 0, amber,
                       .38f + .05f * sine(world * 4 + j));
        if (p.art.y == temple::Hall.y && p.art.x == temple::Hall.x)
        {
            sprite(Glow, a + 92, b + 104, 82, 82, 0, amber, .4f + .05f * sine(world * 5));
            sprite(Glow, a + 210, b + 104, 82, 82, 0, amber, .4f + .05f * sine(world * 5 + 1));
            sprite(Glow, a + 144, b + 156, 98, 80, 0, 0xff8a33, .42f + .08f * sine(world * 9));
        }
    }
}
// Fills an area with wall blocks. Blocks are aligned to the world, so neighbours always join up.
inline void Run::masonry(float a, float b, float w, float h, float offset)
{
    const Tile wall = temple::Wall;
    const int left = int(a + offset), top = int(b), right = left + int(w), bottom = top + int(h);
    for (int yy = top; yy < bottom;)
    {
        const int v = (yy % 120 + 120) % 120, dh = int(low(120 - v, bottom - yy));
        for (int xx = left; xx < right;)
        {
            const int u = xx % 192, dw = int(low(192 - u, right - xx));
            sprite({wall.x + u * 2, wall.y + v * 2, dw * 2, dh * 2}, xx - offset, float(yy), float(dw),
                   float(dh), 0, 0xffffff, 1, templeSheet);
            xx += dw;
        }
        yy += dh;
    }
}
inline void Run::templeGround(const Platform &q, int i, float offset)
{
    const float a = q.x - offset, b = q.y;
    const auto coping = [&](float from, float y, float width) {
        for (float j = 0; j < width; j += 192)
        {
            Tile cap = temple::Cap;
            const float part = low(width - j, 192);
            cap.w = int(part) * 2;
            sprite(cap, from + j, y, part, 15, 0, 0xffffff, 1, templeSheet);
        }
        box(from - 1, y + 1, 1, 13, navy);
        box(from + width, y + 1, 1, 13, navy);
    };
    const auto shade = [&](float from, float y, float width) {
        sprite(temple::Shade, from, y, width, 130, 0, 0xffffff, 1, templeSheet);
        box(from, y + 130, width, 236 - y, 0x030518, .92f);
    };
    if (q.type == 3)
    {
        Tile beam = temple::Beam;
        beam.w = int(q.w - 20) * 2;
        box(a + 9, b + 13, q.w - 18, 10, navy);
        sprite(beam, a + 10, b + 14, q.w - 20, 8, 0, 0xffffff, 1, templeSheet);
        coping(a, b, q.w);
    }
    else if (q.type == 5)
    {
        for (float j = 0; j < q.w; j += 12)
        {
            const float y = float(int(q.top(q.x + j + 6)));
            masonry(a + j, y + 8, 12, 364 - y, offset);
            shade(a + j, y + 8, 12);
            sprite(temple::Step, a + j, y, 12, 9, 0, 0xffffff, 1, templeSheet);
        }
    }
    else
    {
        const float inset = q.type == 6 ? 5.f : 0.f;
        stretches(i, inset, q.w - inset, [&](float from, float to) {
            masonry(a + from, b + 14, to - from, 366 - b, offset);
            // High walls darken only near the water.
            shade(a + from, high(b + 14, 150), to - from);
        });
        if (i && plats[i - 1].type != 5)
            box(a + inset - 1, b + 14, 2, 366 - b, navy);
        if (i + 1 < np && plats[i + 1].type != 5)
            box(a + q.w - inset - 1, b + 14, 2, 366 - b, navy);
        stretches(i, 0, q.w, [&](float from, float to) { coping(a + from, b, to - from); });
        // High walls have lit niches, cut from the art of the towers.
        for (float y = b + 128; y < 300 && q.w > 150; y += 124)
            for (float j = 58 + float(int(y - b) / 124 % 2 * 70); j < q.w - 30; j += 140)
                if (y > -40 - viewDrop() && y < 400 - viewDrop() && !fallen(i, q.x + j))
                {
                    const Tile niche{climbing::Wall.x + 42, climbing::Wall.y + climbing::stageStep + 20, 44, 62};
                    sprite(niche, a + j - 11, y - 18, 22, 31, 0, 0xffffff, 1, climbing::sheet);
                    sprite(Glow, a + j - 30, y - 30, 60, 60, 0, 0xff8a3a, .5f + .05f * sine(world * 5 + j));
                }
        if (q.type != 6)
            for (float j = 60; j < q.w - 40; j += 148)
                if (!fallen(i, q.x + j) && !fallen(i, q.x + j + 26))
                    sprite(temple::Leaves, a + j, b - 8, 26, 13, 0, 0xffffff, 1, templeSheet);
    }
}
constexpr int bossSheet = 5;
// Stars circling the head of someone who is stunned.
inline void Run::dizzy(float a, float b)
{
    for (int i = 0; i < 4; ++i)
    {
        const float t = world * 6 + i * pi / 2, size = 11 + 3 * sine(t);
        sprite(Star, a + cosine(t) * 22 - size / 2, b + sine(t) * 6 - size / 2, size, size, world * 8, amber);
    }
}
// Fire arrows loosed from behind the mountains on both sides, which climb past the eclipse before they fall.
inline void Run::army()
{
    const Enemy &v = enemies[0];
    if (!v.hp || v.vault > 0 || v.stun > 0 || roar > 0 || assault(v) != Storm)
        return;
    const bool fast = v.hp <= bossLife / 2;
    const float age = v.attack > 0 ? .6f + stormTime(fast) - v.attack : .6f - v.clock;
    sprite(Glow, 325 - 150, 101 - 150, 300, 300, 0, 0xff5a2a, bound(age, 0, .3f));
    for (int i = 0; i < 90; ++i)
    {
        const float flight = 1.15f, u = (age - i * .026f) / flight;
        if (u <= 0 || u >= 1)
            continue;
        const int side = i % 2 ? 1 : -1;
        const float from = 320 + side * (150 + i * 53 % 190), to = 320 - side * (i * 37 % 150 - 40);
        const float vy = -520 + i * 29 % 90, size = .2f + i * 7 % 10 * .012f;
        const float a = from + (to - from) * u, b = 262 + vy * u + 150 * u * u;
        const float w = ArrowArt.w * size, h = ArrowArt.h * size;
        sprite(ArrowArt, a - w / 2, b - h / 2, w, h, angle(vy + 300 * u, to - from), 0xb8707a, 1, stormSheet);
        if (i % 4 == 0)
            sprite(Glow, a - 9, b - 9, 18, 18, 0, 0xff7a2a, .5f);
    }
}
inline void Run::arrowRain()
{
    const float floor = plats[0].y;
    for (int i = 0; i < 240; ++i)
    {
        const auto &q = arrows[i];
        const float ux = sine(q.tilt), uy = cosine(q.tilt), w = ArrowArt.w * .5f, h = ArrowArt.h * .5f;
        if (q.ttl <= -emberTime || q.ttl * rainSpeed > 420)
            continue;
        Tile art = ArrowArt;
        if (q.ttl > 0)
        {
            art.x += (i + int(world * 18)) % 4 * arrowStep;
            const float d = q.ttl * rainSpeed + w / 2, a = q.x - ux * d, b = floor - uy * d;
            if (i % 2)
                sprite(Glow, a + ux * 20 - 20, b + uy * 20 - 20, 40, 40, 0, 0xff7a2a, .8f);
            sprite(White, a - ux * 66 - 35, b - uy * 66 - 1, 70, 2, pi / 2 - q.tilt, 0xff5a2a, .35f);
            sprite(art, a - w / 2, b - h / 2, w, h, pi / 2 - q.tilt, 0xffffff, 1, stormSheet);
            continue;
        }
        // It quivers where it struck, and burns down.
        const float age = -q.ttl, left = bound((emberTime - age) * 3, 0, 1);
        const float lean = pi / 2 - q.tilt + .16f * sine(age * 70) * high(0, 1 - age * 5) + (i * 7 % 5 - 2) * .05f;
        const float c = cosine(lean), s = sine(lean), d = 24;
        art.x += 4 * arrowStep;
        art.w -= 36;
        sprite(art, q.x - c * d - 25, floor + 1 - s * d - h / 2, 50, h, lean, age > .5f ? 0xb07a78 : 0xffffff, left, stormSheet);
        if (age < .16f)
        {
            const float size = .35f + age * 1.6f;
            show(Burst, 1 + int(age * 30), q.x, floor - 10 * size, 1, 0, size, 0xffffff, 1 - age * 4);
        }
        if (i % 2)
        {
            Tile fire = FlameArt;
            fire.x += (i + int(world * 13)) % 6 * flameStep;
            const float tall = (13.f + i * 5 % 9) * left;
            sprite(fire, q.x - 7, floor + 2 - tall, 14, tall, 0, 0xffffff, .95f, stormSheet);
            if (i % 4 == 1)
                sprite(Glow, q.x - 20, floor - 26, 40, 40, 0, 0xff7a2a, .55f * left);
        }
    }
    // The warnings lie over the fires of the wave before. They are gold, which nothing else in the red sky is.
    for (const auto &q : lanes)
    {
        if (q.ttl <= 0)
            continue;
        const float age = rainLead + rainSpread - q.ttl, grow = low(1, age * 8), fade = low(1, q.ttl * 6);
        const float ux = sine(q.tilt), uy = cosine(q.tilt), half = (rainHalf + 5) * grow;
        // It flashes faster, and white, just before the first arrow lands.
        const bool soon = age > rainLead - .3f;
        const float beat = .75f + .25f * sine(world * (soon ? 50 : 22));
        const int color = soon && beat > .75f ? ivory : amber;
        // The path the arrows take, strongest near the floor.
        for (int j = 0; j < 9; ++j)
        {
            const float len = 34, d = (j + .5f) * len;
            sprite(White, q.x - ux * d - len / 2, floor - uy * d - half, len, half * 2, pi / 2 - q.tilt, amber,
                   high(.07f, .42f - j * .09f) * beat * fade);
        }
        // Where it will strike, on the floor and on the ledges.
        for (int i = 0; i < np; ++i)
        {
            const float up = plats[i].y, d = (floor - up) / uy, middle = q.x - ux * d;
            const float from = high(plats[i].x, middle - half), to = low(plats[i].x + plats[i].w, middle + half);
            if (to - from < 4)
                continue;
            sprite(Glow, from - 16, up - 22, to - from + 32, 44, 0, amber, beat * fade);
            box(from - 1, up - 2, to - from + 2, 9, navy, fade);
            box(from, up - 1, to - from, 7, color, fade);
            box(from, up - 15 * grow, 3, 15 * grow, color, fade);
            box(to - 3, up - 15 * grow, 3, 15 * grow, color, fade);
            // Two chevrons point down at it.
            for (int j = 0; j < 2 && to - from > 30; ++j)
            {
                const float b = up - 24 - j * 11 + 5 * sine(world * 14), a = middle - ux * (up - b);
                for (int side = -1; side <= 1; side += 2)
                {
                    sprite(White, a + side * 5 - 9, b - 3.5f, 18, 7, -side * .7f, navy, fade);
                    sprite(White, a + side * 5 - 8, b - 2, 16, 4, -side * .7f, color, fade);
                }
            }
        }
    }
}
inline void Run::cutlineArt(const Enemy &v, float a, float b)
{
    if (v.attack <= 0)
    {
        const float t = 1 - bound(v.clock / cutLead, 0, 1);
        const bool set = v.clock <= cutLock;
        // Light runs into his sheathed blade.
        for (int j = 0; j < 30; ++j)
        {
            const float u = world * 1.7f + j * .381f, near = 1 - (u - int(u)), turn = j * 2.4f;
            const float reach = 8 + near * near * 130, len = 5 + near * 20;
            sprite(White, a + v.dir * 22 + cosine(turn) * reach - len / 2, b - 50 + sine(turn) * reach * .7f - 1, len,
                   j % 4 ? 1.f : 2.f, angle(sine(turn) * .7f, cosine(turn)), j % 3 ? scarlet : ivory, t * (1 - near * .8f));
        }
        sprite(Glow, a + v.dir * 22 - 30 - t * 20, b - 80 - t * 20, 60 + t * 40, 60 + t * 40, 0, scarlet);
        // The line of the cut. It settles and turns white just before it comes.
        const float beat = .6f + .4f * sine(world * (set ? 44 : 16));
        for (float j = -float(int(world * 60) % 22); j < 640; j += 22)
            box(j, cutY - .5f, set ? 22.f : 13.f, 1, set ? ivory : scarlet, t * beat);
        if (set)
        {
            box(0, cutY - 4, 640, 8, scarlet, .2f * beat);
            const float flash = sine((1 - v.clock / cutLock) * pi), size = 20 + 60 * flash;
            sprite(Glint, a + v.dir * 34 - size / 2, b - 52 - size / 2, size, size, world * 5, ivory, flash);
        }
    }
    if (cutAge > 1.1f)
        return;
    const float mid = cutX;
    // The front on each side, with echoes that lag behind it.
    for (int side = -1; side <= 1; side += 2)
        for (int j = 2; j >= 0; --j)
        {
            const float front = 24 + cutSpeed * cutAge - j * 34, length = low(front, 330), h = j ? 36.f - j * 6 : 32.f;
            if (front < 30 || front - length > 640)
                continue;
            Tile art = CutArt;
            art.y += (int(world * 24) + j) % 3 * cutStep;
            sprite(art, side > 0 ? mid + front - length : mid - front, cutY - h / 2 + (j == 1 ? -4 : j == 2 ? 4 : 0),
                   length * side, h, 0, j ? 0xff5070 : 0xffffff, j ? .34f : 1.f, stormSheet);
            if (!j)
            {
                sprite(Glow, mid + side * front - 55, cutY - 45, 110, 90, 0, scarlet);
                sprite(Glow, mid + side * (front - 120) - 80, cutY - 30, 160, 60, 0, scarlet, .8f);
            }
        }
    // The whirl of the blade around him.
    if (cutAge < .3f)
        for (int side = -1; side <= 1; side += 2)
        {
            const float w = 200 + cutAge * 500, h = 54 + cutAge * 60;
            sprite(Arc, side > 0 ? mid - w * .3f : mid - w * .7f, cutY - h / 2, w * side, h, 0, 0xff5a70,
                   1 - cutAge / .3f);
        }
    // What stays behind: a thin wound in the air, which closes from its ends.
    const float left = 1 - cutAge / 1.1f, half = low(cutSpeed * cutAge, 660 * low(1, left * 1.8f));
    box(mid - half, cutY - 1.5f * left, half * 2, 3 * left, cutAge < .4f ? ivory : scarlet, low(1, left * 1.5f));
}
inline void Run::oniKing(const Enemy &v, float a, float b, bool warn)
{
    const int type = assault(v);
    const bool fast = v.hp <= bossLife / 2, rage = enraged, striking = v.attack > 0;
    if (v.vault > 0)
    {
        sprite(Glow, v.target - 64, 264, 128, 49, 0, scarlet);
        box(v.target - 34, 286, 68, 3, scarlet);
    }
    if (type == Rush && (warn || striking))
        box(v.dir < 0 ? 0 : a, b - 36, v.dir < 0 ? a : 640 - a, 3, scarlet, .9f);
    sprite(Glow, a - 110, b - 158, 220, 220, 0, fast ? scarlet : 0xaa39ff);
    // His rage burns behind him for the rest of the fight.
    for (int j = 0; rage && j < 11; ++j)
    {
        Tile fire = FlameArt;
        fire.x += (int(world * 12) + j * 5) % 6 * flameStep;
        const float swell = roar > 0 ? 1.7f : 1, tall = (58 + j * 17 % 30 - mag(float(j - 5)) * 7) * swell;
        sprite(fire, a + (j - 5) * 11 - 17, b + 2 - tall, 34, tall, (j - 5) * .05f, 0xff6a5c, .45f, stormSheet);
    }
    if (roar > 0)
    {
        const float t = roarTime - roar;
        for (int j = 0; j < 3; ++j)
        {
            const float u = (t - j * .22f) / .55f, size = 60 + 560 * u;
            if (u > 0 && u < 1)
                sprite(RingArt, a - size / 2, b - 70 - size / 2, size, size, j * 2.f, 0xff8a90, 1 - u, stormSheet);
        }
        sprite(Glow, a - 120, b - 190, 240, 240, 0, scarlet, .9f);
        a += rounded(2 * sine(world * 90));
    }

    int pose = oni::Idle + int(world * 5) % 4;
    int facing = v.dir;
    if (roar > 0)
        pose = oni::Raise + int(world * 16) % 2;
    else if (v.stun > 0)
        pose = oni::Dazed + int(world * 3) % 2;
    else if (v.vault > 0)
        pose = oni::Jump + (v.vault < leapTime * .5f);
    else if (quake > quakeTime * .35f)
        pose = oni::Squat;
    else if (type == Cutline && (striking || v.clock < cutLead))
    {
        pose = striking ? oni::Charge + 1 : int(oni::Low);
        // He spins with the cut before he holds the end of it.
        if (striking && cutAge < .18f && int(cutAge / .045f) % 2)
            facing = -facing;
    }
    else if (striking)
        pose = type == Volley    ? oni::Throw + (v.attack < .15f || v.attack > volleyGap - .03f)
               : type == Upslash ? oni::Slash + int(bound((upslashTime - v.attack) * 15, 0, 2))
               : type == Rush    ? oni::Charge + int(world * 13) % 2
                                 : oni::Raise + int(world * 20) % 2;
    else if (warn)
        pose = type == Volley    ? int(oni::Throw)
               : type == Upslash ? int(oni::Low)
               : type == Rush    ? oni::Charge + 1
                                 : oni::Raise + int(world * 9) % 2;
    else if (v.clock > .6f && mag(x - v.x) > 96)
        pose = oni::Walk + int(world * 6) % 4;

    const int tint = rage ? 0xffa0a0 : 0xffffff;
    const auto draw = [&](int i, float shift, int color, float alpha) {
        const auto &f = oni::frames[i];
        const float w = f.art.w * .5f, h = f.art.h * .5f;
        sprite(f.art, facing < 0 ? a + shift + f.x * .5f : a + shift - f.x * .5f - w, b + f.y * .5f,
               facing < 0 ? w : -w, h, 0, color, alpha, bossSheet);
    };
    if (type == Rush && striking)
        for (int j = 3; j > 0; --j)
            draw(pose, -v.dir * j * 20.f, 0xff5566, .42f - .1f * j);
    draw(pose, 0, tint, 1);
    if (type == Upslash && striking)
        sprite(Arc, a + v.dir * 46 - 110, b - 178, 220, 220, v.dir > 0 ? -.45f : pi + .45f, 0xff8a94,
               low(1, v.attack * 8));
    // He calls the storm down with his blade, which catches fire.
    if (type == Storm && v.vault <= 0 && v.stun <= 0 && roar <= 0 && (warn || striking))
    {
        const float tipX = a + v.dir * 46, tipY = b - 184, size = 70 + 14 * sine(world * 21);
        sprite(Glow, tipX - size / 2, tipY - size / 2, size, size, 0, amber);
        for (int j = 0; j < 8; ++j)
        {
            Tile fire = FlameArt;
            fire.x += (int(world * 15) + j * 2) % 6 * flameStep;
            sprite(fire, a + v.dir * (53 - j % 3) - 9 + 2 * sine(world * 9 + j), tipY + j * 13 - 24, 18, 32, 0, 0xffffff, .8f,
                   stormSheet);
        }
        sprite(Glint, tipX - 17, tipY - 17, 34, 34, world * 4, ivory);
    }
    if (type == Cutline && v.vault <= 0 && roar <= 0 && (striking || v.clock < cutLead))
        cutlineArt(v, a, b);
    // The stars he is about to throw gather in his free hand.
    if (type == Volley && v.vault <= 0 && v.stun <= 0 && (warn || v.attack > .15f))
    {
        const float hx = a - v.dir * 22, hy = b - 90;
        sprite(Glow, hx - 24, hy - 24, 48, 48, 0, scarlet);
        for (int j = -1; j <= 1; ++j)
            show(Shuriken, 0, hx + j * 7, hy - 3 * (j == 0), 1, world * 9 + j, .78f);
    }
    if (v.stun > 0)
        dizzy(a + v.dir * 4, b - 116);
}
// Picks his frame, the side he faces and whether his sword arm is moved apart from his body.
inline Run::Look Run::pose() const
{
    // In the tornado he turns so fast that he is seen from one side and then the other.
    if (whirl > 0)
        return {hero::StrikeCut + 1 + int(world * 30) % 2, int(world * 30) / 2 % 2 ? 1 : -1, 0, true, false};
    const bool cutting = slash > 0, returning = !cutting && sheathed < 1, flipping = flip > 0;
    const bool moving = mag(vx) > 20;
    // For a moment after a kick he still stretches away from the wall.
    const bool onWall = grip && floorId < 0, kicking = leapt && !onWall && floorId < 0 && kickTime > -.05f;
    const bool stuck = onWall && !cutting;
    const int side = cutting ? slashDir : flipping ? flipDir : onWall ? wallSide : kicking ? kickDir : face;
    const float spent = slashTime - slash;

    // Pick the frame. Those without the sword arm come in the same order.
    int frame, bare;
    const auto use = [&](int full, int cut, int i) {
        frame = full + i;
        bare = cut + i;
    };
    float spin = 0;
    if (crouch)
    {
        if (moving)
            use(hero::Sneak, hero::SneakCut, int(world * 13) % 8);
        else
            use(hero::Crouch, hero::CrouchCut, int(world * 4) % 4);
    }
    else if (onWall && side != wallSide)
        use(hero::Kick, hero::KickCut, 0); // He cuts at what is behind him, with a foot on the wall.
    else if (onWall)
        use(hero::Slide, hero::SlideCut, vy > 20 ? int(wallTime * 9) % 4 : 0);
    else if (kicking && side == kickDir)
        use(hero::Kick, hero::KickCut, kickTime > kickLock * .5f ? 0 : 1);
    else if (floorId < 0)
        use(hero::Air, hero::AirCut, vy < -230 ? 0 : vy < -60 ? 1 : vy < 90 ? 2 : vy < 330 ? 3 : 4);
    else if (moving)
    {
        // He runs backwards when he aims behind him.
        const int i = int(world * 28) % 12;
        use(hero::Run, hero::RunCut, vx * side < 0 ? 11 - i : i);
    }
    else if (cutting || (returning && sheathed < .45f))
        use(hero::Strike, hero::StrikeCut, spent < cutStart ? 0 : spent < cutStart + .04f ? 1 : 2);
    else if (landed > 0)
        use(hero::Land, hero::LandCut, int(bound((1 - landed / landTime) * 3, 0, 2)));
    else
        use(hero::Idle, hero::IdleCut, int(world * 8) % 8);
    if (flipping)
    {
        // He unfolds at both ends of the flips and is curled up in between.
        const float total = flipTurns * 2 * pi, turned = total * (1 - flip / flipTime), left = total - turned;
        frame = turned < .5f ? hero::Unfold
                : left < .5f ? hero::Unfold + 2
                : left < .95f ? hero::Unfold + 1
                              : hero::Flip + int(turned / (2 * pi) * hero::spins + .5f) % hero::spins;
        spin = turned;
    }
    else if (dash > 0 && !cutting && !returning)
        frame = hero::Dash + int(world * 20) % 2;
    const bool armed = cutting || stuck || (returning && !flipping && dash <= 0);
    return {armed ? bare : frame, side, spin, armed, stuck};
}
// The ninja with his scarf, sword and scabbard. px and py are the point between his feet.
// Everything is placed as if he faced right, in art pixels from that point, and mirrored at the end.
inline void Run::ninja(float px, float py)
{
    const auto blend = [](float from, float to, float t) { return from + (to - from) * bound(t, 0, 1); };
    const auto [frame, side, spin, armed, stuck] = pose();
    const bool cutting = slash > 0, flipping = flip > 0;
    const float spent = slashTime - slash;
    const auto &at = hero::joints[frame];

    const auto body = [&](float shift, int i, int tint, float alpha) {
        const Tile cell{i % hero::columns * hero::cellW, i / hero::columns * hero::cellH, hero::cellW, hero::cellH};
        const float left = side > 0 ? hero::originX : hero::cellW - hero::originX;
        sprite(cell, px + shift - left * .5f, py - hero::originY * .5f, side * hero::cellW * .5f, hero::cellH * .5f, 0,
               tint, alpha, hero::sheet);
    };
    // Draws a tile turned by theta, with its point (jx, jy) at a, b. A tile is turned before it is mirrored
    // (see paint_one in stage_view.gd), so theta is the same on both sides.
    const auto part = [&](Tile q, float a, float b, float jx, float jy, float theta) {
        const float lx = q.w * .5f - jx, ly = q.h * .5f - jy, c = cosine(theta), s = sine(theta);
        sprite(q, px + side * (a + lx * c - ly * s) * .5f - q.w * .25f, py + (b + lx * s + ly * c) * .5f - q.h * .25f,
               side * q.w * .5f, q.h * .5f, theta, 0xffffff, 1, hero::sheet);
    };

    if (dash > 0)
        for (int j = 4; j > 0; --j)
            body(-j * dashDir * 13.f, frame, cyan, .52f - .09f * j);
    if (flipping && frame < hero::Unfold)
        for (int j = 2; j > 0; --j)
            body(0, hero::Flip + (frame - hero::Flip + hero::spins - j * 2) % hero::spins, cyan, .34f - .1f * j);
    // In the flips one tail passes in front of him, so the scarf winds round his body.
    drawTail(1, px, py);
    if (!flipping)
        drawTail(0, px, py);

    // The way the scabbard points, and where the hand holds the sword while it is inside.
    const float alongX = cosine(at.sling), alongY = sine(at.sling);
    constexpr float hold = 9, armLong = hero::upperArm + hero::foreArm - 2.f, degree = pi / 180;
    float handX = at.backX - alongX * hold, handY = at.backY - alongY * hold, theta = at.sling;
    bool inFront = false;
    Tile blade = hero::Katana;
    if (stuck)
    {
        // It trembles as it cuts through the wall, which hides the rest of it.
        theta = -.62f + .025f * sine(world * 95);
        handX = at.shoulderX + 5;
        handY = at.shoulderY - 20;
        blade.w = hero::grip + 4 + int((bodyHalf * 2 + 2 - handX) / cosine(theta) - hold);
        inFront = true;
    }
    else if (whirl > 0)
    {
        // Held straight out, a little higher and lower as he turns.
        theta = .2f * sine(world * 31);
        handX = at.shoulderX + armLong * cosine(theta);
        handY = at.shoulderY + armLong * sine(theta);
        inFront = true;
    }
    else if (armed)
    {
        // The pull goes up and back. Then the blade turns one way only: behind him, overhead and down
        // through the aim. The cut ends about parallel to the scabbard, so the return is one short move.
        const float aimed = angle(sine(swingAim), cosine(swingAim) * side);
        const auto reach = [&](float turned, float &a, float &b) {
            a = at.shoulderX + armLong * cosine(turned);
            b = at.shoulderY + armLong * sine(turned);
        };
        // On the ground the blade stops just above it.
        const auto clear = [&](float turned) {
            const float most = bound((-8 - at.shoulderY - armLong * sine(turned)) / (hero::bladeLong + hold), 0, 1);
            return floorId >= 0 && cosine(turned) > 0 && sine(turned) > most ? angle(most, root(1 - most * most)) : turned;
        };
        const float outX = handX - alongX * 20, outY = handY - alongY * 20;
        if (spent < pullTime)
        {
            const float t = blend(.3f, 1, spent / pullTime);
            handX -= alongX * 20 * t;
            handY -= alongY * 20 * t;
        }
        else if (spent < cutStart)
        {
            const float t = (spent - pullTime) / (cutStart - pullTime), to = aimed + hero::heads[0] * degree;
            float a, b;
            reach(to, a, b);
            handX = blend(outX, a, t);
            handY = blend(outY, b, t);
            theta = blend(at.sling, to + 2 * pi, t);
            inFront = theta > 1.4f * pi;
        }
        else if (cutting)
        {
            const float t = bound((spent - cutStart) * 60, 0, 4.99f);
            theta = aimed + blend(hero::heads[int(t)], hero::heads[int(t) + 1], t - int(t)) * degree;
            reach(theta, handX, handY);
            theta = clear(theta);
            inFront = true;
        }
        else
        {
            // Hold the end of the cut, then the sword goes behind him and into the scabbard.
            const float t = (sheathed - .2f) / .5f, in = (sheathed - .7f) / .3f;
            const float from = aimed + hero::heads[5] * degree;
            float a, b;
            reach(from, a, b);
            handX = blend(a, blend(outX, handX, in), t);
            handY = blend(b, blend(outY, handY, in), t);
            theta = blend(clear(from), at.sling, t);
            inFront = t < .15f;
        }
    }
    const auto sword = [&] {
        part(blade, handX + cosine(theta) * hold, handY + sine(theta) * hold, hero::grip + 4, 12, theta);
    };
    if (armed && !inFront)
        sword();
    part(hero::Scabbard, at.backX, at.backY, 4, 12, at.sling);
    if (!armed)
        part(hero::Hilt, at.backX, at.backY, hero::grip + 4, 12, at.sling);
    body(0, frame, 0xffffff, 1);
    if (flipping)
        drawTail(0, px, py);
    if (!armed)
        return;
    if (inFront)
        sword();
    // Bend the arm so that the fist meets the handle.
    const float dx = handX - at.shoulderX, dy = handY - at.shoulderY;
    const float far = bound(root(dx * dx + dy * dy), 6, hero::upperArm + hero::foreArm - .2f);
    const float bend = angle(root(high(0, hero::upperArm * hero::upperArm - far * far * .25f)), far * .5f);
    const float upper = angle(dy, dx) + bend, elbowX = at.shoulderX + hero::upperArm * cosine(upper),
                elbowY = at.shoulderY + hero::upperArm * sine(upper);
    part(hero::Forearm, elbowX, elbowY, 10, 12, angle(handY - elbowY, handX - elbowX));
    part(hero::UpperArm, at.shoulderX, at.shoulderY, 10, 12, upper);
    if (cutting && spent >= cutStart)
    {
        const int i = int((spent - cutStart) * 60);
        if (i < 6)
            sprite(frameOf(hero::Trail, i, hero::Trail.w), px - 75, py - (crouch ? 11 : 22) - 75, side * 150.f, 150,
                   angle(sine(swingAim), cosine(swingAim) * side), 0xffffff, i < 4 ? 1.f : 1.4f - .2f * i, hero::sheet);
    }
}
// The row with the windows in the wall art. stage_view.gd lights it.
constexpr int windowRow = 46;
inline void Run::scene()
{
    float offset = rounded(cam + shake * sine(world * 196));
    if (stage == MoonGate)
        templeBack();
    else
    {
        const int panel = stage > MoonGate ? stage - 1 : stage;
        const bool arena = stage == EclipseShrine;
        Tile bg{(panel % 2) * 836 + 3, (panel / 2) * 471 + 3, 830, 464};
        sprite(bg, -(arena ? 0 : 60 * cam / (end - 640)), 0, arena ? 640 : 700, 360, 0, 0xffffff, 1, 2);
    }
    if (!layered)
        box(0, 0, 640, 360, 0x0b0830, .13f + .45f * gloom);
    for (int i = 0; i < (layered ? 0 : 42); ++i)
    {
        int a = int(i * 371 + 36000 - world * (i % 3 + 1) * 11 - cam * .4f) % 680 - 18;
        int b = int(i * 91 + world * (i % 4 + 1) * 7) % 380 - 12;
        if (stage == JadeFalls || i % (stage == MoonGate ? 2 : 4))
            box(float(a), float(b), 2, 2, stage == JadeFalls ? cyan : amber, .5f + .45f * sine(i + time * 3));
        else
            sprite(Leaf, float(a), float(b), 8, 7, time + i, stage == EclipseShrine ? 0xea80ff : 0xffffff);
    }
    if (!layered && haunt > 0)
        sprite(DeadSkyArt, 0, 0, 640, 360, 0, 0xffffff, haunt, rebornSheet);
    worldQuad = count;
    skyBack(offset);
    if (entrance > 0)
        eclipseFlare();
    if (stage == EclipseShrine)
    {
        army();
        graveyard(offset);
    }
    if (stage == MoonGate)
        templeDecor(offset);
    for (int i = 0; i < np; ++i)
    {
        auto q = plats[i];
        float a = q.x - offset, b = q.y;
        if (a + q.w < -20 || a > 660)
            continue;
        if (i + 1 < np && stage != EclipseShrine && plats[i + 1].x - q.x - q.w >= 270)
        {
            box(a + q.w + 14, b - 20, 91, 16, navy, .88f);
            label("AIR DASH  >>", a + q.w + 60, b - 16, 1, cyan);
        }
        if (q.type == 2 || (!i && stage != EclipseShrine))
        {
            if (stage == MoonGate)
                sprite(temple::Stone, a + 9, b - 77, 50, 79, 0, 0xffffff, 1, templeSheet);
            else
                sprite(Lamp, a + 11, b - 85);
            int light = q.type == 2 ? cyan : 0xff7733;
            sprite(Glow, a - 20, b - 107, 112, 112, 0, light, .8f);
            if (q.type == 2)
            {
                box(a + 28, b - 62, 15, 20, light, .9f);
                sprite(Star, a + 30, b - 57, 11, 11);
            }
        }
        if (i == np - 1 && stage != EclipseShrine)
        {
            float g = a + q.w - 126;
            if (stage == MoonGate)
                g -= 17; // centred on the hall's doorway
            else
                sprite(Gate, g, b - 113);
            if (!enemies[ne - 1].hp)
            {
                sprite(Glow, g - 4, b - 104, 128, 128, 0, cyan);
                label("EXIT", g + 60, b - 64, 1, cyan);
            }
            else
            {
                box(g + 24, b - 59, 72, 16, navy, .88f);
                label("KILL GUARD", g + 60, b - 54, 1, amber);
            }
        }
        if (stage == EclipseShrine && !i)
        {
            sprite(Lamp, 10, b - 85);
            sprite(Lamp, 590, b - 85);
        }
        Tile tile = stage == Roofs ? Roof : stage == JadeFalls ? Moss : stage == EmberKeep ? Fort : Shrine;
        if (q.type == 3)
            tile.h = 35;
        if (stage == MoonGate)
            templeGround(q, i, offset);
        // The arena floor continues past the screen, so shaking never shows its ends.
        const int spare = stage == EclipseShrine && !i ? 96 : 0;
        stretches(i, float(-spare), q.w + spare, [&](float from, float to) {
            for (float j = float(-spare); stage != MoonGate && j < to; j += 96)
            {
                // Only the part of this piece of wall that still stands.
                const float left = high(j, from), right = low(j + 96, to);
                if (left >= right)
                    continue;
                Tile part = tile;
                part.x += int(left - j);
                part.w = int(right - left);
                sprite(part, a + left, b);
                if (q.type != 3 && b + part.h < 360)
                {
                    // Rows of bare wall, and now and then one with lit windows. Only those on the screen are drawn.
                    part.h = 46;
                    int row = 0;
                    for (float yy = b + 160; yy < 368 - viewDrop(); yy += 46, ++row)
                    {
                        const bool lit = row % 2 && (row / 2 * 5 + int(j) / 96 * 3 + i) % 4 < 2 && from <= j && to >= j + 96;
                        part.y = tile.y + (lit ? windowRow : 114);
                        if (yy > -54 - viewDrop())
                            sprite(part, a + left, yy);
                    }
                }
            }
        });
        if (q.type == 3 && stage == JadeFalls)
        {
            for (int j = 0; j < 3; ++j)
                sprite(Glow, a + q.w * (.2f + .3f * j) - 20, b + 16, 40, 40, 0, cyan);
        }
        if (q.type == 3 && stage == EmberKeep)
        {
            box(a, b + 2, q.w, 3, scarlet);
            for (int j = 0; j < 4; ++j)
                sprite(White, a + q.w * (.15f + .22f * j), b + 4, 2, 13, .4f, scarlet);
            if (q.timer > 0)
                box(a, b, q.w, 32, scarlet, .55f + .4f * sine(world * 41));
        }
        if (q.type == 4 || q.type == 1)
            sprite(Spikes, a + 16, b - 20);
    }
    towerArt(offset);
    crumbleBack(offset);
    lanternsBack(offset);
    actorQuad = count;
    for (int i = 0; i < ng; ++i)
    {
        auto j = gems[i];
        float a = j.x - offset, b = j.y + 3 * sine(world * 4 + i);
        if (!j.taken && a > -12 && a < 652)
        {
            sprite(Glow, a - 16, b - 16, 32, 32, 0, amber);
            sprite(Gem, a - 6, b - 6);
        }
    }
    if (stage == EclipseShrine)
        arrowRain();
    // The frame of a move that plays once, t of the way through.
    const auto once = [](const Reel &q, float t) { return int(bound(t, 0, .999f) * q.frames); };
    for (int i = 0; i < ne; ++i)
    {
        auto &v = enemies[i];
        float a = rounded(v.x - offset), b = rounded(v.y);
        // The art has two pixels to a unit, so fighters move in half units.
        const float fx = rounded((v.x - offset) * 2) * .5f, fy = rounded(v.y * 2) * .5f;
        // How far he has walked on his ledge, the way he faces.
        const float walked = (v.x - plats[v.platform].x) * v.dir;
        const bool k0 = v.kind == Demon;
        // The Oni King's blade comes in long before he does.
        if (k0 && (rebirth > 0 || passing > 0))
        {
            fallenKing(v, a, b);
            continue;
        }
        if (!v.hp || a < -80 || a > (v.kind == Demon ? 800 : 720))
            continue;
        int k = v.kind;
        bool warn = v.clock <= .4f && v.attack <= 0 && (k != Patrol || mag(x - v.x) < 85);
        if (entrance > 0)
        {
            kingWalks(v, a, b);
            warn = false;
        }
        else if (k == Demon && undead)
        {
            deadKingArt(v, a, b);
            warn = v.stun > 0 && v.stun < .5f;
        }
        else if (k == Demon)
        {
            warn = v.clock <= .6f && v.attack <= 0 && v.vault <= 0 && v.stun <= 0 && roar <= 0;
            oniKing(v, a, b, warn);
            // Also warn just before he recovers from his charge.
            warn = warn || (v.stun > 0 && v.stun < .5f);
        }
        else if (k == Flyer)
        {
            show(WispFly, int(world * 14.5f) + i * 3, fx, fy - 15, sign(x - v.x));
            warn = false;
        }
        else if (k == Brute)
        {
            warn = v.clock <= .5f && v.attack <= 0;
            if (v.attack > 0)
                show(BruteFire, once(BruteFire, 1 - v.attack / .32f), fx, fy, v.dir);
            else if (warn)
                show(BruteAim, once(BruteAim, 1 - v.clock / .5f), fx, fy, v.dir);
            else if (v.launch > 0)
                show(BruteWalk, int(walked * BruteWalk.frames / 40), fx, fy, v.dir); // 40 units to a stride.
            else
                show(BruteIdle, int(world * 7), fx, fy, v.dir);
            if (v.attack > .18f)
                sprite(Glow, a + v.dir * 32 - 30, b - 86, 60, 60, 0, amber);
        }
        else if (k == Drone)
        {
            bool charging = v.clock <= charge || v.attack > 0;
            warn = false;
            if (charging)
            {
                float reach = beam(v), c = cosine(v.target), s = sine(v.target), eyeX = v.x - offset, eyeY = v.y - 22;
                if (v.attack > 0)
                {
                    float mid = reach / 2, thick = v.attack > .24f || v.attack < .06f ? 5.f : 9.f;
                    sprite(White, eyeX + c * mid - mid, eyeY + s * mid - thick, reach, thick * 2, v.target, 0xb012ff,
                           .32f);
                    sprite(White, eyeX + c * mid - mid, eyeY + s * mid - thick / 2, reach, thick, v.target, 0xff18c8);
                    sprite(White, eyeX + c * mid - mid, eyeY + s * mid - 1.5f, reach, 3, v.target, ivory);
                    float tipX = eyeX + c * reach, tipY = eyeY + s * reach;
                    sprite(Glow, tipX - 32, tipY - 32, 64, 64, 0, 0xff18c8);
                    show(Impact, int(world * 20), tipX, tipY, 1, v.target);
                }
                else
                    for (float d = 26; d < reach; d += 14)
                        sprite(White, eyeX + c * d - 4, eyeY + s * d - 1, 8, 2, v.target,
                               v.clock <= .42f ? 0xff4fd8 : 0xa066ff, v.clock <= .42f ? 1.f : .7f);
                sprite(Glow, eyeX - 34, eyeY - 34, 68, 68, 0, 0xff3fd0);
            }
            if (v.attack > 0)
                show(DroneFire, int(world * 20), fx, fy - 22);
            else
                show(charging ? DroneCharge : DroneHover, int(world * (charging ? 15 : 9)) + i, fx, fy - 22);
        }
        else if (k == Runner)
        {
            warn = v.clock <= .35f && v.vault <= 0;
            const float rise = (1 - v.vault / glide) / .22f;
            if (v.vault > 0 && rise < 1)
                show(RunnerSpring, once(RunnerSpring, rise), fx, fy, v.dir);
            else if (v.vault > 0)
                show(RunnerGlide, int(world * 10), fx, fy, v.dir);
            else if (v.wait > 0)
                show(RunnerLand, once(RunnerLand, 1 - v.wait / touchdown), fx, fy, v.dir);
            else if (warn)
                show(RunnerCrouch, once(RunnerCrouch, 1 - v.clock / .35f), fx, fy, v.dir);
            else
                show(RunnerIdle, int(world * 10) + i, fx, fy, v.dir);
        }
        else if (k == Patrol)
        {
            if (v.attack > 0)
            {
                const float t = 1 - v.attack / .18f;
                show(GuardStrike, once(GuardStrike, t), fx, fy, v.dir);
                show(GuardTrail, once(GuardTrail, t), fx, fy - 20, v.dir);
            }
            else if (warn)
                show(GuardReady, once(GuardReady, 1 - v.clock / .4f), fx, fy, v.dir);
            else if (plats[v.platform].timer > .68f)
                show(GuardIdle, int(world * 7), fx, fy, v.dir);
            else
                show(GuardWalk, int(walked / 2.9f), fx, fy, v.dir);
        }
        else
        {
            if (v.wait > 0)
                show(CasterThrow, once(CasterThrow, 1 - v.wait / throwTime), fx, fy, v.dir);
            else if (warn)
                show(CasterReady, once(CasterReady, 1 - v.clock / .4f), fx, fy, v.dir);
            else
                show(CasterIdle, int(world * 11) + i * 3, fx, fy, v.dir);
        }
        if (warn)
        {
            float yy = b - (k == Demon ? 142 : k == Brute ? 90 : k == Runner ? 84 : 69);
            box(a - 7, yy - 3, 15, 20, navy);
            label("!", a, yy, 2, amber);
        }
        if (v.flash > 0)
            sprite(Glint, a - 26, b - 46, 52, 52, world * 9);
        if (k > Demon && v.hp < toughness(k))
            for (int j = 0, n = toughness(k); j < n; ++j)
                {
                const float c = a - n * 4 + j * 8, d = b + (hovers(k) ? 4 : 3);
                box(c, d, 7, 2, navy);
                box(c, d, 7 * bound(v.hp - j, 0, 1), 2, scarlet);
            }
    }
    for (auto &c : crows)
        if (c.live && c.wait <= 0)
        {
            const float a = rounded(c.x - offset), b = rounded(c.y);
            sprite(Glow, a + c.dir * 16 - 15, b - 21, 30, 30, 0, scarlet, .8f);
            show(CrowFly, int(c.x * c.dir * .09f + 4096), a, b, c.dir, c.dir * bound(c.vy * .0016f, -.35f, .35f));
        }
    for (auto q : shots)
        if (q.ttl > 0 && q.rocket)
        {
            float a = q.x - offset, b = q.y, flight = 4 - q.ttl;
            for (int j = 3; j > 0; --j)
            {
                float behind = flight - j * .09f - .12f, size = 7.f + j * 2;
                if (behind > 0)
                    show(Puff, j, a - q.vx * (flight - behind), b - q.vy * (flight - behind) + 2 * sine(behind * 23 + j), 1,
                         0, size / 13, 0xffffff, .85f - j * .18f);
            }
            sprite(Glow, a - 30, b - 30, 60, 60, 0, 0xff7a2a);
            show(Rocket, int(world * 16), a, b, sign(q.vx), angle(q.vy, mag(q.vx)));
        }
        else if (q.ttl > 0)
        {
            float a = q.x - offset, b = q.y;
            sprite(Glow, a - 21, b - 21, 42, 42, 0, scarlet);
            show(Shuriken, 0, a, b, 1, world * 11);
        }
    for (auto &q : blasts)
        if (q.ttl > 0)
        {
            const bool wide = q.radius > impactBlast;
            const float grow = q.ttl > .34f ? .6f : 1, glow = wide ? q.radius * 1.35f : 55;
            const int frame = once(Burst, 1 - q.ttl / .4f);
            sprite(Glow, q.x - offset - glow, q.y - glow, glow * 2, glow * 2, 0, 0xff9a2e, low(1, q.ttl * 5));
            // Smaller bursts fill the area that a cut rocket reaches.
            for (int j = 0; wide && j < 9; ++j)
            {
                const float t = j * pi * 2 / 9, reach = q.radius * grow * (j % 2 ? .76f : .6f);
                show(Burst, frame, rounded(q.x - offset + cosine(t) * reach), rounded(q.y + sine(t) * reach), 1, 0,
                     j % 2 ? .62f : .85f);
            }
            show(Burst, frame, rounded(q.x - offset), rounded(q.y), 1, 0, wide ? 1.5f : 1);
        }
    // Dust rolls outwards from his feet.
    if (quake > 0)
    {
        const float t = 1 - quake / quakeTime, ground = plats[0].y;
        // His footsteps in the entrance raise less of it than his landings.
        for (int j = 0; j < (entrance > 0 ? 8 : 20); ++j)
        {
            const int side = j % 2 ? 1 : -1, k = j / 2;
            const float size = (15 + j * 7 % 11) * (.7f + t), rise = (10 + j * 13 % 34) * sine(low(1, t * 1.3f) * pi * .6f);
            show(Puff, j, rounded(quakeX - offset + side * (22 + k * 5 + t * (30 + k * 15))), rounded(ground - rise - size * .1f), 1,
                 0, size / 13, j % 3 ? 0xd9d2f2 : 0xffffff, low(.95f, (1 - t) * 2.2f));
        }
    }
    crumbleFront(offset);
    lanternsFront(offset);
    skyFront(offset);
    float px = rounded(x - offset), py = rounded(y);
    if (mode != Dead && (iframe <= 0 || int(iframe * 21) % 2 == 0 || dash > 0 || whirl > 0))
    {
        tornado(px, py, false);
        ninja(px, py);
        tornado(px, py, true);
    }
    whirlBolts(offset);
    hauntFront(offset);
    if (daze > 0 && mode == Running)
    {
        dizzy(px, py - 46);
        label("STUNNED", px, py - 68, 1, amber);
    }
    else if (stage == EclipseShrine && enemies[0].vault > 0 && enemies[0].vault < .42f && mode == Running)
        label("JUMP!", px, py - 74, 2, amber);
    else if (stage == EclipseShrine && !undead && rebirth <= 0 && assault(enemies[0]) == Cutline && enemies[0].vault <= 0 && roar <= 0 &&
             enemies[0].attack <= 0 && enemies[0].clock < .85f && mode == Running)
        label("JUMP OR CROUCH!", bound(px, 95, 545), py - 74, 2, amber);
    else if (furyGlow > 0 && mode == Running)
        label("ULTIMATE READY", bound(px, 50, 590), py - 66, 1, int(time * 8) % 2 ? ivory : cyan);
    for (auto &q : sparks)
        if (q.ttl > 0)
            box(rounded(q.x - offset), rounded(q.y), q.ttl > .18f ? 4 : 2, 2, q.color);
    jolt = quake > 0 ? float(rounded(5 * quake / quakeTime * sine(world * 75))) : 0.f;
    for (int i = worldQuad; i < count; ++i)
        list[i].y += viewDrop() + jolt;
    hudQuad = count;
    // The high scores cover the stage and have no room for its panels.
    if (mode == Scores)
        return;
    if (entrance > 0)
    {
        title();
        return;
    }
    if (rebirth >= darkenAt)
    {
        deadTitle();
        return;
    }
    // A flashing sign at the edge of the screen shows where a crow is about to come in.
    for (auto &c : crows)
        if (c.live && c.wait > 0)
        {
            const float a = c.dir > 0 ? 6 : 612, b = rounded(bound(c.y + viewDrop(), 56, 330)) - 12;
            const bool lit = int(c.wait * 9) % 2 == 0;
            box(a, b, 22, 24, lit ? scarlet : amber);
            box(a + 2, b + 2, 18, 20, navy);
            label("!", a + 11, b + 5, 2, lit ? amber : ivory);
            for (int j = 0; j < 5; ++j)
                box(c.dir > 0 ? a + 24 + j : a - 3 - j, b + 7 + j, 1, 10.f - j * 2, lit ? scarlet : amber);
        }
    box(12, 11, 128, fury >= furyFull ? 64 : 52, navy, .92f);
    label("FALLS", 19, 18, 1, ivory, false);
    number(deaths, 3, 54, 18, scarlet);
    sprite(Gem, 108, 15);
    number(stash, 1, 125, 18, amber);
    label("DASH", 19, 35, 1, ivory, false);
    box(50, 36, 81, 5, 0x243363);
    box(50, 36, 81 * (1 - high(cool, 0) / .68f), 5, cyan);
    furyBar();
    box(248, 11, 144, 31, navy, .9f);
    label(undead ? dire ? "UNDEAD KING / WRATH" : "THE UNDEAD KING" : stage == EclipseShrine && enraged ? "ONI KING / RAGE" : names[stage], 320, 17, 1,
          undead ? 0x9dffb0 : ivory);
    if (undead)
    {
        // It fills up as he rises.
        const float left = rebirth > 0 ? bound((rebirth - risesAt) / .8f, 0, 1) : enemies[0].hp / float(undeadLife);
        box(255, 30, 130, 6, 0x0c3a2a);
        box(255, 30, 130 * left, 6, 0x3ff07a);
        box(255, 30, 130 * left, 2, 0xd8ffd0, .7f);
        box(255 + 130 * direLife / float(undeadLife), 30, 1, 6, ivory, .8f);
    }
    else if (stage == EclipseShrine)
    {
        box(255, 30, 130, 6, 0x451835);
        box(255, 30, 130 * enemies[0].hp / float(bossLife), 6, scarlet);
        // Where he starts to rage.
        box(255 + 130 * rageLife / float(bossLife), 30, 1, 6, ivory, .8f);
    }
    else
    {
        box(255, 31, 130, 3, 0x263164);
        box(255, 31, 130 * x / end, 3, scarlet);
        sprite(Star, 250 + 130 * x / end, 27, 10, 10, world);
    }
    box(469, 11, 86, 24, navy, .9f);
    label("PTS", 477, 19, 1, amber, false);
    number(score, 7, 504, 19);
    if (banner > 0)
    {
        if (!save && stage > Roofs && stage < EclipseShrine)
        {
            box(212, 92, 216, 16, navy, .91f);
            label(stage == MoonGate    ? "CROSS THE TEMPLE POND"
                  : stage == JadeFalls ? "RIDE THE MOVING LEDGES"
                                       : "RED LEDGES COLLAPSE", 320, 95, 1, amber);
        }
        box(212, 63, 216, 29, navy, .91f);
        label(save         ? "CHECKPOINT"
              : undead                 ? "THE UNDEAD KING"
              : stage == EclipseShrine ? "THE ONI KING"
              : stage == Roofs         ? "STAGE 01"
              : stage == MoonGate      ? "STAGE 02"
              : stage == JadeFalls     ? "STAGE 03"
                                       : "STAGE 04",
              320, 70, 2, save ? cyan : ivory);
    }
    // Every stage fades in from the navy of the screen before it.
    if (world < .4f)
        box(0, 0, 640, 360, navy, 1 - world / .4f);
    if (mode == Running)
    {
        // A controller has no pointer, so the crosshair stays near the ninja, where he aims.
        const float mx = pad ? rounded(px + cosine(aim) * 62) : this->mx;
        const float my = pad ? rounded(chest() + viewDrop() + sine(aim) * 62) : this->my;
        for (int s = -1; s <= 1; s += 2)
        {
            box(mx + s * 8 - 3, my - 1, 7, 3, navy);
            box(mx - 1, my + s * 8 - 3, 3, 7, navy);
            box(mx + s * 8 - 2, my, 5, 1, ivory);
            box(mx, my + s * 8 - 2, 1, 5, ivory);
        }
        box(mx - 1, my - 1, 3, 3, scarlet);
    }
}
inline void Run::overlay()
{
    // title_view.gd draws the title screen and the controls.
    if (mode == Paused)
    {
        box(0, 0, 640, 360, navy, .78f);
        label("PAUSED", 320, 94, 4, ivory);
        button(230, 151, "RESUME", pauseRow == 0);
        button(230, 187, "CONTROLS", pauseRow == 1);
        button(230, 223, "QUIT RUN", pauseRow == 2);
    }
    else if ((mode == Dead && delay <= 0) || mode == Won || mode == Cleared)
    {
        box(0, 0, 640, 360, navy, .79f);
        label(mode == Dead  ? "FALLEN"
              : mode == Won ? "VICTORY!"
                            : "STAGE CLEAR",
              320, 106, 4, mode == Dead ? scarlet : amber);
        label("KILLS", 211, 164, 1, cyan, false);
        number(kills, 3, 250, 164);
        label("SCORE", 291, 164, 1, cyan, false);
        number(score, 7, 330, 164);
        label("FALLS", 392, 164, 1, cyan, false);
        number(deaths, 3, 431, 164);
        label(mode == Dead  ? (save || risen ? "RETURN TO CHECKPOINT" : "RETRY THIS STAGE")
              : mode == Won ? "THE CURSE IS BROKEN"
                            : names[stage + 1],
              320, 186, 1, ivory);
        button(230, 213, mode == Dead ? "RETRY" : "CONTINUE");
    }
}
inline void Run::devPanel()
{
    box(0, 0, 640, 360, navy, .6f);
    box(210, 40, 220, 286, navy, .98f);
    box(210, 40, 220, 2, scarlet);
    label("DEV MENU", 320, 54, 2, ivory);
    label("GO TO LEVEL", 320, 155, 1, amber);
    const char *switches[] = {"GOD MODE", "FLY", "MUSIC"};
    const bool on[] = {god, fly, !quiet};
    for (int i = 0; i < devRows; ++i)
    {
        const float b = devRowY(i);
        box(devX, b, devW, devH, i == devRow ? 0x35518c : 0x141c40);
        if (i == devRow)
            box(devX, b, 2, devH, cyan);
        if (i < LevelRow)
        {
            label(switches[i], devX + 12, b + 7, 1, ivory, false);
            label(on[i] ? "ON" : "OFF", devX + devW - 24, b + 7, 1, on[i] ? cyan : scarlet);
        }
        else
        {
            number(i - LevelRow + 1, 1, devX + 12, b + 7, cyan);
            label(i < LevelRow + levels ? names[i - LevelRow] : "UNDEAD KING", devX + 28, b + 7, 1, ivory, false);
        }
    }
    label(pad ? "JUMP PICKS. DASH CLOSES." : "ENTER OR CLICK. ESC CLOSES.", 320, 310, 1, cyan);
}
inline void Run::render()
{
    count = worldQuad = actorQuad = hudQuad = 0;
    if (!onTitle())
        scene();
    overlay();
    for (int i = mode == Title || mode == Instructions || mode == Scores || ((entrance > 0 || rebirth >= darkenAt) && mode == Running) ? 2 : 0; i < 2; ++i)
    {
        float a = 564.f + i * 35;
        box(a, 10, 29, 25, inside(a, 10, 29, 25) ? 0x35518c : navy, .94f);
        box(a, 34, 29, 1, 0x4672a8);
        sprite(i ? Expand : Audio, a + 7, 16);
        if (!i && muted)
            sprite(White, a + 5, 21, 19, 2, -.75f, scarlet);
    }
    if (devOpen)
        devPanel();
}
} // namespace blast
