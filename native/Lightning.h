#pragma once
#include "Run.h"
namespace blast
{
// Lightning. Far away it only lights the sky. Over the roofs of the stages in strikesIn() it also strikes:
// a column and a mark on the roof show where for strikeLead, and then the bolt kills whoever is still there.
constexpr float strikeLead = 1.1f, strikeWhite = .25f, strikeHalf = 22, boltTime = .32f, strikeGlow = .6f;
// Solid roof left on both sides of a strike, so there is always room to step out, and the narrowest roof it chooses.
constexpr float strikeRoom = 46, strikeWidth = 110, strikeMargin = 70;
// How long crows are kept away while a strike that is due looks for a place. After that it gives up for a while.
constexpr float strikePatience = 5;
// Flickers of distant lightning. At least skyRest lies between it and a strike, so there are never more than three
// flashes in a second.
constexpr float flickerGap = .14f, skyRest = 1.2f;
// Where on the screen it may be: clear of the trees on the left, and of the moon, the cliffs and the castle on the right.
constexpr float farLeft = 130, farWide = 280;
constexpr int frost = 0xbfeaff, ice = 0x6fd8ff, snow = 0xf4fcff, dusk = 0x060921;
// Defined in Paint.h.
inline Tile frameOf(Tile q, int i, int w);
inline bool strikesIn(int stage)
{
    return stage == Roofs || stage == JadeFalls;
}
inline void Run::setSky()
{
    sky = {};
    sky.next = 3.5f + random() * 5;
    sky.far = 2 + random() * 6;
}
// Hurts an enemy by something other than the sword, with the sword's score and kills.
inline void Run::slay(Enemy &b, float damage)
{
    if (!b.hp || b.kind == Demon)
        return;
    const float middle = b.y - (b.kind == Brute ? 32 : 21);
    b.hp = b.hp > damage ? b.hp - damage : 0;
    b.flash = .115f;
    score += 40;
    if (b.hp)
        return;
    burst(b.x, middle, 28, 0xff4162, 211);
    burst(b.x, middle, 12, snow, 240);
    slain();
    score += 150;
}
// Picks a place near where the ninja is heading. There is none when no roof close by is safe to strike.
inline bool Run::aimBolt()
{
    const float goal = x + vx * strikeLead * (.3f + .7f * random()) + (random() * 2 - 1) * 30;
    float best = 110;
    bool found = false;
    // The first ledge is where the stage starts, and the last one belongs to the guard who holds the exit.
    for (int i = 1; i < np - 1; ++i)
    {
        const auto &q = plats[i];
        const bool spiked = q.type == 1 || q.type == 4;
        if (q.type && !spiked)
            continue;
        bool covered = false;
        for (int j = np; j < np + nt; ++j)
            covered = covered || plats[j].base == i;
        if (covered)
            continue;
        const float from = q.x + (spiked ? 84 : 0), to = q.x + q.w;
        if (to - from < strikeWidth)
            continue;
        const float at = bound(goal, from + strikeRoom, to - strikeRoom), miss = mag(at - goal);
        // The roof may have fallen in.
        if (miss >= best || at < cam + strikeMargin || at > cam + 640 - strikeMargin || !solid(at, q.y + 4) ||
            !solid(at - strikeRoom + 2, q.y + 4) || !solid(at + strikeRoom - 2, q.y + 4))
            continue;
        // Nor does stepping out lead onto a roof that is about to.
        bool firm = true;
        for (int j = 0; j < nw; ++j)
            firm = firm && (at + strikeRoom < weak[j].x || at - strikeRoom > weak[j].x + weak[j].w);
        if (!firm)
            continue;
        best = miss;
        sky.x = at;
        sky.roof = q.y;
        sky.plat = i;
        found = true;
    }
    return found;
}
inline void Run::strike()
{
    sky.age = 0;
    sky.art = int(random() * 4);
    sky.far = high(sky.far, skyRest);
    shake = high(shake, 6);
    mark(sky.x, sky.roof + 8, 56, 0);
    burst(sky.x, sky.roof - 4, 26, snow, 260);
    burst(sky.x, sky.roof - 4, 18, ice, 200);
    sound(Thunder);
    // The marked column is for the ninja's middle. Enemies also burn when only their side is in it.
    for (int i = 0; i < ne; ++i)
    {
        auto &b = enemies[i];
        if (mag(b.x - sky.x) < strikeHalf + 10 && b.y < sky.roof + 8)
            slay(b, b.hp);
    }
    if (mag(x - sky.x) < strikeHalf && y < sky.roof + 8)
        hurt();
}
inline void Run::lightning()
{
    if (stage == MoonGate || stage == EclipseShrine)
        return;
    if (sky.ttl > 0)
    {
        sky.ttl -= dt;
        // A crow would make the way out a guess.
        flock = high(flock, .5f);
        if (sky.ttl <= 0)
            strike();
        return;
    }
    sky.far -= dt;
    if (sky.far <= 0)
    {
        sky.farAge = 0;
        sky.farX = farLeft + random() * farWide;
        sky.flickers = 2 + int(random() * 2);
        sky.art = int(random() * 4);
        sky.far = 6 + random() * 8;
    }
    if (!strikesIn(stage))
        return;
    sky.next -= dt;
    if (sky.next > 0)
        return;
    if (sky.next < -strikePatience)
    {
        sky.next = 2 + random() * 3;
        return;
    }
    // No new crows come while it waits for those in the air to leave.
    flock = high(flock, .5f);
    for (const auto &c : crows)
        if (c.live)
            return;
    if (daze > 0 || !aimBolt())
        return;
    sky.ttl = strikeLead;
    sky.next = 7 + random() * 6 - strikeLead;
    sound(Warning);
}
// How bright the sky is, from 0 to 1. A strike is a single flash that fades.
inline float Run::skyLight() const
{
    float light = 0;
    for (int i = 0; i < sky.flickers; ++i)
    {
        const float t = sky.farAge - i * flickerGap, fade = i + 1 < sky.flickers ? .22f : .34f;
        if (t >= 0)
            light = high(light, (i == 1 ? .8f : .55f) * (1 - t / fade));
    }
    const float left = high(0, 1 - sky.age / strikeGlow);
    return high(high(light, left * left), whirlLight());
}
inline void Run::skyBack(float offset)
{
    const float light = skyLight();
    if (light <= 0)
        return;
    // Without the painted backdrop's own shader a pale veil lights the sky, behind everything that stands in it.
    if (!layered)
    {
        box(0, -200, 640, 760, 0x9cc4f2, .2f * light);
        const float a = whirlLight() > 0 ? x - offset : sky.age < sky.farAge ? sky.x - offset : sky.farX;
        sprite(Glow, a - 260, -190, 520, 400, 0, 0x9cc4f2, .5f * light);
    }
    if (sky.farAge > .5f)
        return;
    // The bolt stands far away, so it is small and pale, and never looks like a strike.
    const float h = stage == JadeFalls ? 125.f : 158.f, w = h * BoltArt.w / BoltArt.h;
    sprite(Glow, sky.farX - 75, h - 90, 150, 110, 0, ice, .55f * light);
    sprite(Glow, sky.farX - 60, -40, 120, 160, 0, ice, .4f * light);
    sprite(frameOf(BoltArt, sky.art, boltStep), sky.farX - w / 2, -12 - viewDrop(), w, h, 0, 0x9fc6ff, .75f * light, livingSheet);
}
inline void Run::skyFront(float offset)
{
    const float a = rounded(sky.x - offset), b = sky.roof, top = -8 - viewDrop();
    if (sky.ttl > 0 && a > -80 && a < 720)
    {
        const float age = strikeLead - sky.ttl, grow = low(1, age * 7), charge = age / strikeLead;
        const float half = strikeHalf * grow;
        const bool soon = sky.ttl <= strikeWhite;
        const int color = soon ? snow : ice;
        // The air where it will come down, strongest near the roof.
        for (int i = 0; i < 6; ++i)
        {
            const float step = (b - top) / 6;
            box(a - half, b - (i + 1) * step, half * 2, step, color, (.14f + .2f * charge + (soon ? .1f : 0)) * (1 - i * .12f));
        }
        // Dark lines outside the bright ones keep its edges clear before the pale mist of Jade Falls.
        for (int side = -1; side <= 1; side += 2)
        {
            box(a + side * half - (side > 0 ? 0 : 2), top, 2, b - top, dusk, .35f + .3f * charge);
            box(a + side * half - (side > 0 ? 1 : 0), top, 1, b - top, color, .6f + .4f * charge);
        }
        // Specks of light climb in it, faster and faster.
        for (int i = 0; i < 16; ++i)
        {
            const float u = charge * charge * 2.2f + charge + i * .381f, rise = (u - int(u)) * 150;
            box(a + (i * 29 % 41 - 20) * grow, b - 6 - rise, i % 3 ? 1 : 2, 5 + 9 * charge, i % 2 ? snow : ice,
                (1 - rise / 150) * (.45f + .5f * charge));
        }
        sprite(Glow, a - 46, b - 40, 92, 70, 0, color, .35f + .6f * charge);
        box(a - half - 1, b - 2, half * 2 + 2, 9, dusk);
        box(a - half, b - 1, half * 2, 7, color);
        for (int side = -1; side <= 1; side += 2)
        {
            box(a + side * half - (side > 0 ? 4 : 1), b - 16 * grow - 1, 5, 16 * grow, dusk);
            box(a + side * half - (side > 0 ? 3 : 0), b - 16 * grow, 3, 16 * grow, color);
        }
        // Charge crackles along the mark, more of it as the bolt comes near.
        for (int i = 0; i < 3; ++i)
        {
            const float size = (22 + i % 2 * 8) * (.7f + .6f * charge);
            const int beat = int(world * 16) + i * 2;
            sprite(frameOf(SparkArt, beat % 6, sparkStep), a + (i - 1) * 14 - size / 2, b - size * .8f, size, size, 0,
                   soon ? snow : frost, .55f + .45f * charge, livingSheet);
        }
    }
    if (sky.age > .9f || a < -200 || a > 840)
        return;
    const float age = sky.age;
    if (age < boltTime)
    {
        const float left = 1 - age / boltTime, h = b - top, w = h * BoltArt.w / BoltArt.h;
        // It changes its path a few times while it fades, but never goes dark in between.
        const int path = sky.art + int(age / .075f);
        sprite(frameOf(BoltArt, (path + 1) % 4, boltStep), a - w * .75f, top, w * 1.5f, h, 0, ice, .4f * left, livingSheet);
        sprite(frameOf(BoltArt, path % 4, boltStep), a - w / 2, top, w, h, 0, 0xffffff, low(1, left * 2.5f), livingSheet);
        for (int i = 0; i < 4; ++i)
            sprite(Glow, a - 60, b - 90 - i * 78, 120, 120, 0, 0x8fd4ff, left * .8f);
    }
    if (age < strikeGlow)
    {
        const float left = 1 - age / strikeGlow;
        sprite(Glow, a - 150, b - 160, 300, 250, 0, frost, left);
        sprite(Glow, a - 48, b - 52, 96, 90, 0, snow, left);
        const int frame = int(age / .09f);
        if (frame < 3)
        {
            const float size = .62f + age * .8f;
            sprite(frameOf(StrikeArt, frame, strikeStep), a - StrikeArt.w * size / 2, b + 3 - StrikeArt.h * size,
                   StrikeArt.w * size, StrikeArt.h * size, 0, 0xffffff, 1, livingSheet);
        }
    }
    // What is left of the charge runs away along the roof.
    for (int side = -1; side <= 1; side += 2)
        for (int i = 0; i < 2; ++i)
        {
            const float reach = bound(sky.x + side * (12 + age * (60 + i * 55)), plats[sky.plat].x + 8,
                                      plats[sky.plat].x + plats[sky.plat].w - 8) - offset;
            sprite(frameOf(SparkArt, (int(age * 18) + i * 3 + side + 1) % 6, sparkStep), reach - 10, b - 17, 20, 20, 0,
                   frost, low(1, (.9f - age) * 1.8f), livingSheet);
        }
}
} // namespace blast
