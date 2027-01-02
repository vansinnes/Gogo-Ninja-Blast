#pragma once
#include "Entrance.h"
#include "Paint.h"
#include "Whirl.h"
namespace blast
{
// The Oni King's entrance at Eclipse Shrine: he walks in under the dark sun, his eyes light up, and his name fills
// the screen. It plays once, when the stage starts, and not when the ninja tries again. Times are in seconds.
constexpr float kingFrom = 760, strideAt = .8f, strideTime = .5f;
constexpr int strides = 5;
constexpr float darkAt = 3.55f, eyesAt = 3.75f, igniteAt = 4.25f, cardAt = 4.95f, entranceEnd = 7.05f;
// When each part of his name lands: the two characters, then the words.
constexpr float slamAt[] = {cardAt + .1f, cardAt + .32f, cardAt + .6f};
constexpr float entrancePause = .35f; // Keys that were pressed just before it do not skip it.
constexpr float ninjaRun = .46f;

inline void Run::beginEntrance()
{
    entrance = dt;
    banner = 0;
    iframe = 0;
    enemies[0].x = kingFrom;
    x -= ninjaRun * 214;
    hangScarf();
    sound(Omen);
}
inline void Run::endEntrance(bool skipped)
{
    Enemy &b = enemies[0];
    entrance = quake = 0;
    b.x = plats[0].w * kingPlace;
    b.clock = 1.2f;
    x = 76;
    vx = 0;
    iframe = skipped ? 1.5f : 0.f;
    // Otherwise the fight opens with his roar, which cannot hurt and keeps him from harm.
    if (!skipped)
    {
        roar = roarTime;
        sound(Roar);
    }
}
inline void Run::playEntrance(int taps)
{
    Enemy &b = enemies[0];
    const float before = entrance;
    entrance += dt;
    const auto reached = [&](float t) { return before < t && entrance >= t; };
    if (entrance >= entranceEnd || ((taps & (Confirm | Jump)) && entrance > entrancePause))
    {
        endEntrance(entrance < entranceEnd);
        return;
    }
    // The ninja runs in and stops to watch.
    face = 1;
    aim = 0;
    vx = entrance < ninjaRun ? 214.f : 0.f;
    x = low(76, x + vx * dt);
    quake = high(0, quake - dt);
    // The King moves only while his foot is off the ground, and the ground shakes when it comes down.
    const float walked = bound((entrance - strideAt) / strideTime, 0, float(strides)), part = walked - int(walked);
    const float swing = bound(part / .8f, 0, 1);
    b.x = kingFrom + (plats[0].w * kingPlace - kingFrom) * (int(walked) + swing * swing * (3 - 2 * swing)) / strides;
    for (int i = 0; i < strides; ++i)
        if (reached(strideAt + (i + .8f) * strideTime))
        {
            quake = quakeTime * .8f;
            quakeX = b.x + (i % 2 ? 48 : -48);
            shake = high(shake, 4.f + i);
            mark(quakeX, plats[0].y, 70, 1);
            burst(quakeX, b.y, 8, 0xd1e4fe, 120);
            sound(Stomp);
        }
    if (reached(igniteAt - .3f)) // The sound swells for this long before it strikes.
        sound(Eyes);
    if (reached(slamAt[0]))
        sound(NameSlam);
}
// The dark sun flares up behind the scenery, and a wave of light leaves it. Its middle stays dark.
inline void Run::eclipseFlare()
{
    const float t = entrance - .25f, rise = bound(t / .7f, 0, 1), fall = high(0, 1 - high(0, t - .5f) / 1.2f);
    const float size = 330 + 60 * rise + 6 * sine(world * 9);
    sprite(Glow, 325 - size / 2, 101 - size / 2, size, size, 0, 0xff3f9a, rise * (.16f + .22f * fall));
    for (int i = 0; i < 2; ++i)
    {
        const float u = (t - .1f - i * .22f) / .9f, wide = 130 + 620 * u;
        if (u > 0 && u < 1)
            sprite(RingArt, 325 - wide / 2, 101 - wide / 2, wide, wide, i * 2.f, 0xff9ad0, .7f * (1 - u) * (1 - u), stormSheet);
    }
}
// He is a shadow with burning eyes until he comes into the light.
inline void Run::kingWalks(const Enemy &v, float a, float b)
{
    const float walked = bound((entrance - strideAt) / strideTime, 0, float(strides)), part = walked - int(walked);
    const bool moving = walked > 0 && walked < strides && part < .8f;
    const int pose = moving ? oni::Walk + int(walked) % 2 * 2 : oni::Idle;
    const auto &f = oni::frames[pose];
    const float lit = bound((walked - 1.5f) / 3, 0, 1);
    const auto mix = [&](int from, int to) { return int(from + (to - from) * lit); };
    b -= moving ? rounded(3 * sine(part / .8f * pi)) : 0;
    sprite(Glow, a - 110, b - 158, 220, 220, 0, 0xaa39ff, .4f + .6f * lit);
    sprite(f.art, a + f.x * .5f, b + f.y * .5f, f.art.w * .5f, f.art.h * .5f, 0,
           mix(0x38, 0xff) << 16 | mix(0x24, 0xff) << 8 | mix(0x50, 0xff), 1, bossSheet);
    for (float eye : {-32.f, -18.f})
    {
        box(a + eye - 1, b - 82, 3, 2, 0xff4050);
        sprite(Glow, a + eye - 9, b - 91, 18, 18, 0, scarlet, .9f);
    }
}
inline void Run::title()
{
    const float t = entrance;
    const auto ease = [](float u) { u = bound(u, 0, 1); return u * u * (3 - 2 * u); };
    if (t < eyesAt)
    {
        const float bar = 38 * ease(t / .5f);
        box(0, 0, 640, bar, 0x02020a);
        box(0, 360 - bar, 640, bar, 0x02020a);
        box(0, 0, 640, 360, 0x02020a, ease((t - darkAt) / (eyesAt - darkAt)));
    }
    else if (t < cardAt)
    {
        // His face, close up in the dark. It comes slowly nearer.
        const float u = t - eyesAt, grow = 1 + u * .05f, w = 640 * grow, h = 180 * grow;
        const float left = 320 - w / 2, top = 180 - h / 2, lit = t - igniteAt;
        box(0, 0, 640, 360, 0x02020a);
        sprite(EyesArt, left, top, w, h, 0, 0xffffff, low(1, u * 8), entranceSheet);
        if (lit > 0)
        {
            const float spark = high(0, 1 - lit / .3f), glow = low(1, lit * 12);
            box(0, top, 640, h, 0xff1830, .5f * spark * spark);
            // Lines of speed run in towards him.
            for (int i = 0; i < 34; ++i)
            {
                const float turn = i * 2.4f + int(lit * 15) * .7f, reach = 250 + i * 37 % 90, len = 50 + i * 29 % 70;
                const float cx = 320 + cosine(turn) * reach, cy = 180 + sine(turn) * reach * .5f;
                if (mag(cy - 180) < h / 2 - 12)
                    sprite(White, cx - len / 2, cy - .5f, len, 1, angle(sine(turn) * .5f, cosine(turn)), 0xff3048, .5f);
            }
            const float px[] = {eyeLeftX, eyeRightX}, py[] = {eyeLeftY, eyeRightY};
            for (int i = 0; i < 2; ++i)
            {
                const Tile art = i ? EyeRightArt : EyeLeftArt;
                const float cx = left + px[i] * w, cy = top + py[i] * h, size = grow * (1 + .25f * spark);
                sprite(art, cx - art.w * size / 4, cy - art.h * size / 4, art.w * size / 2, art.h * size / 2, 0, 0xffffff,
                       glow, entranceSheet);
                const float fw = FlareArt.w * .5f * (1 + spark), fh = FlareArt.h * .5f * (.4f + .8f * spark);
                sprite(FlareArt, cx - fw / 2, cy - fh / 2, fw, fh, 0, 0xffffff, spark, entranceSheet);
            }
        }
        // The flare stays inside the strip.
        box(0, 0, 640, top, 0x02020a);
        box(0, top + h, 640, 360 - top - h, 0x02020a);
    }
    else
    {
        const float u = t - cardAt, in = high(0, 1 - u / .35f), drift = u * 3;
        // Every part of the name shakes the picture as it lands.
        float jar = 0;
        for (float at : slamAt)
            if (t > at)
                jar += 7 * high(0, 1 - (t - at) / .22f);
        const float sx = rounded(jar * sine(u * 97)), sy = rounded(jar * .7f * sine(u * 131 + 1));
        sprite(SkyArt, -18 + drift + sx * .5f, -10 + sy * .5f, 676, 380, 0, 0xffffff, 1, entranceSheet);
        for (int i = 0; i < 26; ++i)
        {
            const float a = float(i * 197 % 640), b = 372 - float(int(i * 83 + u * (22 + i % 5 * 11)) % 384);
            box(a + sine(u * 2 + i) * 5, b, i % 3 ? 1.f : 2.f, i % 3 ? 1.f : 2.f, i % 2 ? ivory : 0xffa0d8, .8f);
        }
        const float kx = 11 - drift + 60 * in * in * in + sx, ky = 7.5f + sy;
        sprite(KingArt, kx, ky, KingArt.w * .5f, KingArt.h * .5f, 0, 0xffffff, 1, entranceSheet);
        for (int i = 0; i < 2; ++i)
        {
            const float size = 22 + 5 * sine(u * 11);
            sprite(Glow, kx + (i ? 393 : 377.5f) - size / 2, ky + (i ? 77.5f : 82) - size / 2, size, size, 0, scarlet);
        }
        struct Part
        {
            Tile art;
            float x, y;
        };
        constexpr Part parts[] = {{KanjiOniArt, 22.5f, 21.5f}, {KanjiKingArt, 20, 143.5f}, {NameArt, 44, 298}};
        for (int i = 0; i < 3; ++i)
        {
            const float age = t - slamAt[i] + .09f; // It lands exactly on the beat.
            if (age <= 0)
                continue;
            const float fly = high(0, 1 - age / .09f), size = .5f * (1 + 1.6f * fly * fly);
            const Tile art = parts[i].art;
            sprite(art, parts[i].x + art.w * (.25f - size / 2) + sx, parts[i].y + art.h * (.25f - size / 2) + sy,
                   art.w * size, art.h * size, 0, 0xffffff, 1 - .5f * fly, entranceSheet);
        }
        const float flash = high(high(0, .9f - u * 5), t > slamAt[2] ? .35f - (t - slamAt[2]) * 2.5f : 0);
        box(0, 0, 640, 360, 0xffe8f4, flash);
        box(0, 0, 640, 360, 0xffe8f4, ease((t - entranceEnd + .1f) / .1f));
    }
    if (t < .4f)
        box(0, 0, 640, 360, navy, 1 - t / .4f);
    if (t > entrancePause && t < cardAt && mode == Running)
    {
        const char *hint[] = {"SPACE: SKIP", "A: SKIP", "CROSS: SKIP", "B: SKIP"};
        label(hint[pad], 590, 345, 1, 0x8088a8);
    }
}
} // namespace blast
