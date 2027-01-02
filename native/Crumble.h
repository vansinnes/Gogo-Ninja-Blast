#pragma once
#include "Run.h"
#include "Foes.h"
#include "Temple.h"
namespace blast
{
// Roofs that collapse. The weak part of a roof shows cracks and loose tiles. Once the ninja has set foot on it, it
// falls in crumbleTime later. He needs half a second at most to run across, so only running on is safe.
constexpr float crumbleTime = .75f;
// Stage, strip, distance from the strip's left edge, and width. Leave room for a ninja on both sides, and keep
// them off the first ledge, the last, checkpoints, stairs and floating ledges. Jade Falls and Ember Keep
// have no roof wide enough for a large one.
struct Flaw
{
    int stage, strip, offset, width;
};
inline constexpr Flaw flaws[] = {
    {Roofs, 12, 74, 84},     {Roofs, 14, 66, 84},     {Roofs, 19, 62, 80},      {Roofs, 23, 64, 92},
    // The roots of the old maples have split the stone.
    {MoonGate, 2, 110, 96},  {MoonGate, 10, 70, 90},  {MoonGate, 15, 150, 92},
    {JadeFalls, 5, 34, 64},  {JadeFalls, 13, 28, 60},
    {EmberKeep, 4, 110, 54}, {EmberKeep, 14, 110, 54}, {EmberKeep, 19, 108, 54}};
// How far past the edge of a hole a foot still finds hold, the same as at the end of a ledge.
constexpr float holeGrip = 6;
// The same number between 0 and 1 for the same i, so that pieces keep their shape from frame to frame.
inline float chance(int i)
{
    return float((i * 7919 + i * i * 131 + 37) % 997) / 997;
}
inline void Run::setCrumble()
{
    nw = 0;
    for (const auto &q : flaws)
        if (q.stage == stage && nw < maxWeak)
            weak[nw++] = {plats[q.strip].x + q.offset, float(q.width), q.strip, 0};
}
inline bool Run::fallen(int plat, float px) const
{
    for (int i = 0; i < nw; ++i)
    {
        const auto &q = weak[i];
        if (q.plat == plat && q.age >= crumbleTime && px > q.x + holeGrip && px < q.x + q.w - holeGrip)
            return true;
    }
    return false;
}
inline float Run::floorAt(float px) const
{
    float top = 1000;
    for (int i = 0; i < np; ++i)
    {
        const auto &q = plats[i];
        if (px >= q.x && px <= q.x + q.w && q.timer <= .68f && !fallen(i, px))
            top = low(top, q.top(px));
    }
    return top;
}
inline float Run::footing(int plat, float px) const
{
    const float clear = 16;
    for (int i = 0; i < nw; ++i)
    {
        const auto &q = weak[i];
        if (q.plat == plat && q.age > 0 && px > q.x - clear && px < q.x + q.w + clear)
            return px < q.x + q.w / 2 ? q.x - clear : q.x + q.w + clear;
    }
    return px;
}
// One who already stands closer to the edge than he would walk stays there until he turns.
inline void Run::footholds(const Enemy &b, float &a, float &z) const
{
    const float clear = 16;
    for (int i = 0; i < nw; ++i)
    {
        const auto &q = weak[i];
        if (q.plat != b.platform || q.age < crumbleTime)
            continue;
        if (b.x < q.x + q.w / 2)
        {
            z = low(z, high(q.x - clear, b.x));
            a = low(a, z);
        }
        else
        {
            a = high(a, low(q.x + q.w + clear, b.x));
            z = high(z, a);
        }
    }
}
// Calls draw(from, to) for each stretch of a ledge that still stands, measured from its left edge.
template <class Draw> void Run::stretches(int plat, float from, float to, Draw draw) const
{
    for (int i = 0; i < nw; ++i)
    {
        const auto &q = weak[i];
        if (q.plat != plat || q.age < crumbleTime)
            continue;
        draw(from, q.x - plats[plat].x);
        from = q.x - plats[plat].x + q.w;
    }
    draw(from, to);
}
inline void Run::crumble()
{
    for (int i = 0; i < nw; ++i)
    {
        auto &q = weak[i];
        const float top = plats[q.plat].y;
        if (q.age <= 0)
        {
            if (floorId != q.plat || x <= q.x || x >= q.x + q.w)
                continue;
            sound(Creak);
            burst(x, top + 2, 7, 0xd9d2f2, 70);
        }
        const float before = q.age;
        q.age += dt;
        if (before >= crumbleTime || q.age < crumbleTime)
            continue;
        sound(Collapse);
        shake = high(shake, 6);
        burst(q.x + q.w * .25f, top, 12, 0xd9d2f2, 190);
        burst(q.x + q.w * .75f, top, 12, 0xd9d2f2, 190);
        for (int j = 0; j < ne; ++j)
        {
            auto &b = enemies[j];
            if (!b.hp || b.drop > 0 || b.platform != q.plat || hovers(b.kind) || b.vault > 0 || !fallen(q.plat, b.x))
                continue;
            // Whoever is led onto it counts like one felled by the sword.
            b.drop = dt;
            b.attack = b.flash = 0;
            b.clock = 1;
            kills++;
            score += 150;
            burst(b.x, top - 24, 14, 0xff4162, 170);
        }
    }
    for (int j = 0; j < ne; ++j)
    {
        auto &b = enemies[j];
        if (!b.hp || b.drop <= 0)
            continue;
        b.drop += dt;
        b.y += 1050 * b.drop * dt;
        if (b.y > 440)
            b.hp = 0;
    }
}
// What stands on the weak part, such as an old tree, trembles with it and goes down behind the wall.
inline void Run::uproot(int plat, float middle, float &a, float &b, float &lean) const
{
    for (int i = 0; i < nw; ++i)
    {
        const auto &q = weak[i];
        const float at = plats[plat].x + middle;
        if (q.plat != plat || q.age <= 0 || at < q.x || at > q.x + q.w)
            continue;
        const float t = high(0, q.age - crumbleTime), go = low(1, q.age / crumbleTime);
        a += go * (1 - low(1, t * 9)) * 1.2f * sine(world * 80);
        b += go * 3 + 430 * t * t;
        lean = go * .03f + t * t * 1.1f;
    }
}
inline void Run::crumbleBack(float offset)
{
    constexpr int dark = 0x060921;
    constexpr int inner[] = {0x0d1330, 0x15163a, 0x0a2226, 0x200c18};
    constexpr int timber[] = {0x3a3f6e, 0x6a68a8, 0x2c5a50, 0x7a3436};
    constexpr int grain[] = {0x7f8fd0, 0x8f92d8, 0x5fb890, 0xe0804a};
    constexpr int lath[] = {0xc08a58, 0, 0xb09058, 0xf0b060};
    const bool stone = stage == MoonGate;
    const Tile art = stage == Roofs ? Roof : stage == JadeFalls ? Moss : Fort;
    for (int i = 0; i < nw; ++i)
    {
        const auto &q = weak[i];
        const float a = q.x - offset, b = plats[q.plat].y, t = q.age - crumbleTime;
        if (a + q.w < -60 || a > 700)
            continue;
        const int n = q.w < 70 ? 4 : q.w < 90 ? 5 : 6, from = int(q.x - plats[q.plat].x);
        // One piece of the building, cut out of its own art: u across and v down from the corner of the roof.
        const auto piece = [&](int u, int v, int w, int h, float px, float py, float lean) {
            Tile part;
            if (stone)
                part = v ? Tile{temple::Wall.x + int(low((u + int(plats[q.plat].x)) % 192, 192 - w)) * 2,
                                temple::Wall.y + int(low((v + int(b)) % 120, 120 - h)) * 2, w * 2, h * 2}
                         : Tile{temple::Cap.x + int(low(u % 192, 192 - w)) * 2, temple::Cap.y, w * 2, h * 2};
            else
                part = {art.x + int(low(u % 96, 96 - w)), art.y + (v < 160 ? v : 114), w, h};
            sprite(part, px, py, float(w), float(h), lean, 0xffffff, 1, stone ? templeSheet : 0);
        };
        const int lid = stone ? 15 : 24;
        if (t < 0)
        {
            // It sags, and its tiles lie loose. Once it gives way it trembles and sags further.
            const float go = q.age / crumbleTime, sag = 3.5f + go * 4.5f;
            box(a, b, q.w, sag + 3, dark);
            for (int j = 0; j < n; ++j)
            {
                const int l = int(q.w * j / n), w = int(q.w * (j + 1) / n) - l;
                const float u = (j + .5f) / n * 2 - 1, r = chance(i * 9 + j) - .5f;
                float py = b + sag * (1 - u * u) + r * 1.5f, px = a + l;
                if (q.age > 0)
                {
                    px += .8f * sine(world * 90 + j * 2.1f);
                    py += (.6f + go) * sine(world * 77 + j * 1.7f);
                }
                piece(from + l, 0, w, lid, px, high(b, py), u * (.03f + .05f * go) + r * (.07f + .1f * go));
                if (j)
                    box(a + l - 1, b, go > .4f ? 2.f : 1.f, lid - 2.f, dark, .85f);
            }
            // Some tiles are gone and show the laths beneath them, and others have slid out of their rows.
            for (int j = 0; j < (q.w < 70 ? 2 : 3); ++j)
            {
                const float gap = stone ? 9.f : 11.f, px = rounded(a + q.w * (.2f + j * .3f) + chance(i * 5 + j) * 8 - 6);
                const float py = b + (stone ? 3 : 4) + sag * .7f + j % 2 * 2;
                box(px, py, gap, stone ? 8.f : 13.f, dark);
                for (int k = 0; !stone && k < 2; ++k)
                    box(px + 1, py + 3 + k * 5, gap - 2, 2, lath[stage]);
                Tile bit = RubbleArt;
                bit.x += (i * 3 + j) % 8 * rubbleStep;
                bit.y += stage * rubbleStep;
                const float size = 12 + chance(i + j * 4) * 4, wobble = q.age > 0 ? 1.5f * sine(world * 70 + j * 2) : 0.f;
                sprite(bit, px + 9 - size / 2, b - size * .45f - 1 + wobble, size, size, chance(j + i * 2) * 2 - 1, 0xffffff, 1,
                       livingSheet);
            }
            Tile crack = CrackArt;
            crack.x += (q.age <= 0 ? 0 : go < .45f ? 1 : 2) * crackStep;
            sprite(crack, a, b + 1, q.w, 32, 0, 0xffffff, 1, livingSheet);
            // Dust trickles out from under it, now and then at first and then in streams.
            for (int j = 0; j < (q.age > 0 ? 22 : 3); ++j)
            {
                const float u = world * (q.age > 0 ? 1.9f : .7f) + chance(j + 40) * 5, f = u - int(u);
                const float size = q.age > 0 ? 2.f + j % 2 : 2.f;
                box(rounded(a + 4 + chance(j * 3 + i + int(u) * 7) * (q.w - 8)), rounded(b + lid + 2 + f * f * 95), size, size + 1,
                    0xb9b2d2, (1 - f) * .8f);
            }
            continue;
        }
        // The inside of the building, on both sides of the hole.
        for (int side = 0; side < 2; ++side)
        {
            const float edge = side ? a + q.w : a;
            const int way = side ? -1 : 1;
            const auto wall = [&](float y, float w, float h, int color, float alpha) {
                box(side ? edge - w : edge, y, w, h, color, alpha);
            };
            for (int j = 0; j < 14; ++j)
                wall(b + 4, 30.f - j * 2, 360 - b, dark, .07f);
            int k = i * 40 + side * 20;
            for (float y = b + 3; y < 364; y += 13, ++k)
            {
                const float w = 4 + rounded(chance(k) * 6);
                wall(y, w, 13, inner[stage], 1);
                box(side ? edge - w : edge + w - 1, y, 1, 13, timber[stage], .75f);
                wall(y + 12, w, 1, dark, .8f);
            }
            // Broken joists at each floor, and the rafters under the roof.
            for (int j = 0; j < 4; ++j)
            {
                const float y = b + 13 + j * 37 + side * 5, lean = j ? .08f + chance(k + j) * .3f : .5f;
                const float l = (j ? 13 + chance(k + j * 5) * q.w * .14f : 15.f), c = cosine(lean), s = sine(lean), h = j ? 5 : 4;
                const auto plank = [&](float start, float len, float up, float thick, int color) {
                    const float mid = start + len / 2;
                    sprite(White, edge + way * (mid * c + up * s) - len / 2, y + mid * s - up * c - thick / 2, len, thick, way * lean,
                           color);
                };
                plank(0, l + 1, 0, h + 2, dark);
                plank(0, l, 0, h, timber[stage]);
                plank(0, l, h / 2 - .5f, 1, grain[stage]);
                plank(l - 1, 5, j % 2 ? 1.f : -1.f, 2, timber[stage]);
            }
            // The last tile hangs over the edge, and swings until it comes to rest.
            const float hang = .55f + .5f * sine(t * 13) * high(0, 1 - t * 1.2f), w = 11;
            piece(from + (side ? int(q.w) - 11 : 0), 0, int(w), lid, edge + way * 4 - w / 2, b + 2, way * hang);
        }
        // The section breaks up, from the ground to the roof.
        const int rows = 1 + int((364 - b - lid) / 40 + .99f);
        for (int k = rows - 1; k >= 0 && t < 1; --k)
            for (int j = 0; j < n; ++j)
            {
                const int l = int(q.w * j / n), w = int(q.w * (j + 1) / n) - l, v = k ? lid + (k - 1) * 40 : 0;
                const float r = chance(i * 31 + k * 7 + j) - .5f, s = chance(i * 17 + k * 5 + j * 3);
                const float u = high(0, t - (k ? (rows - k) * .025f : 0.f) - s * .07f);
                const float py = b + v + 560 * u * u + 40 * u;
                if (py < 364)
                    piece(from + l, v, w, k ? (stone ? 40 : int(low(40, v < 160 ? 160 - v : 46))) : lid, a + l + r * 34 * u, py, r * 5.5f * u);
            }
    }
}
inline void Run::crumbleFront(float offset)
{
    constexpr int dust[] = {0xc4c8ec, 0xcfd0f0, 0xc6e8cc, 0xffc8a0}, pale[] = {0xffffff, 0xffffff, 0xf0ffe8, 0xffe8c8};
    for (int i = 0; i < nw; ++i)
    {
        const auto &q = weak[i];
        const float a = q.x - offset, b = plats[q.plat].y, t = q.age - crumbleTime;
        if (t < 0 || t > 1.8f || a + q.w < -60 || a > 700)
            continue;
        // Tiles and splinters fly up and tumble down.
        for (int j = 0; j < 18; ++j)
        {
            const float r = chance(j * 3 + i), s = chance(j * 7 + i + 5), size = 9 + chance(j + 11) * 11;
            const float px = a + r * q.w + (s - .5f) * 90 * t, py = b + 6 - (40 + s * 190) * t + 480 * t * t;
            Tile bit = RubbleArt;
            bit.x += j % 8 * rubbleStep;
            bit.y += stage * rubbleStep;
            if (py < 364)
                sprite(bit, px - size / 2, py - size / 2, size, size, r * 6 + (s - .5f) * 22 * t, 0xffffff, 1, livingSheet);
        }
        // Dust rolls out over the roof, and boils up from below.
        for (int j = 0; j < 48; ++j)
        {
            // Each puff has its own start, so that they make a cloud and not a row.
            const float r = chance(j * 5 + 2 + i), s = chance(j * 11 + 7), born = chance(j * 13 + 3) * .22f;
            const float u = (t - born) / (.6f + s * .95f);
            if (u <= 0 || u >= 1)
                continue;
            const float spread = 1 - (1 - u) * (1 - u), out = (r - .5f) * (q.w + 120 * spread);
            const float size = (6 + s * 5 + 8 * spread) * (1 - u * u * .75f);
            const float py = j % 2 ? b + 4 - r * 9 - spread * (4 + chance(j * 17) * 40) : b + 26 + s * 90 - u * 60;
            sprite(PuffArt, rounded(a + q.w / 2 + (j % 2 ? out : out * .55f) - size / 2), rounded(py - size / 2), size, size, 0,
                   j % 3 ? dust[stage] : pale[stage], low(.8f, 3 - 3 * u), foeSheet);
        }
    }
}
} // namespace blast
