#pragma once
#include "Paint.h"
#include "WhirlArt.h"
namespace blast
{
// How long the lightning to a foe lasts.
constexpr float zapTime = .24f;
// The ultimate: kills fill the gauge, and right click spends all of it on a tornado of slashes. Its rules are at the top of Run.h.
inline void Run::beginWhirl()
{
    fury = 0;
    furyGlow = furyBuffer = 0;
    whirl = whirlTime;
    whirlBeat = whirlGap;
    swings++;
    // Whatever he was doing ends here. He drops out of a jump, and lets go of a wall.
    slash = flip = kickTime = hold = buffer = 0;
    vy = high(vy, 0);
    grip = leapt = crouch = false;
    stop = .05f;
    shake = high(shake, 7);
    burst(x, y - 30, 34, 0x8beeff, 260);
    burst(x, y - 4, 14, 0xd1e4fe, 190);
    sound(Tornado);
    sound(Thunder);
    flashSky();
    sound(Swipe);
}
inline void Run::spin()
{
    if (whirl <= 0)
        return;
    whirl -= dt;
    sheathed = 0;
    if (whirl <= 0)
    {
        // A moment to get clear of whatever is still standing next to him.
        iframe = high(iframe, whirlGrace);
        discharge = 0;
        flashSky();
        dischargeX = x;
        dischargeY = y;
        burst(x, y - 40, 30, snow, 260);
        return;
    }
    shake = high(shake, 2);
    whirlBeat -= dt;
    if (whirlBeat <= 0 && whirl > whirlGap * .5f)
    {
        whirlBeat += whirlGap;
        swings++;
        sound(Swipe);
    }
    // Dust and sparks are drawn in at his feet and thrown out above.
    if (random() < .35f)
        burst(x + (random() * 2 - 1) * 26, y - 3, 1, 0xd1e4fe, 130);
    if (random() < .25f)
        burst(x + (random() * 2 - 1) * 80, y - 60 - random() * 80, 1, random() < .5f ? 0x75faff : 0xfff0d0, 170);
}
// His foes feel it from his feet to above his head. dy is measured from his chest, as for a slash.
inline bool Run::swept(float dx, float dy, float extra) const
{
    return mag(dx) < whirlReach + extra && dy > 22 - whirlTall - extra && dy < 22 + whirlDeep + extra;
}
// Called for everything he kills, whichever way.
inline void Run::slain()
{
    kills++;
    if (fury >= furyFull)
        return;
    if (++fury == furyFull)
    {
        furyGlow = 1.8f;
        burst(x, y - 24, 26, 0x75faff, 170);
        sound(Ready);
    }
}
// The tornado, one half behind the ninja and one in front of him.
inline void Run::tornado(float px, float py, bool front)
{
    if (whirl <= 0)
        return;
    const float age = whirlTime - whirl, grow = low(1, .35f + age * 5), left = low(1, whirl * 5);
    // It shoots up, and at the end it thins out and unwinds.
    const float w = FunnelArt.w * .5f * grow * (.55f + .45f * left), h = FunnelArt.h * .5f * grow * (.8f + .2f * left);
    if (!front)
    {
        sprite(Glow, px - 105, py - 160, 210, 180, 0, 0x4f9cff, .6f * left);
        sprite(Glow, px - 70, py - 40, 140, 60, 0, 0x75faff, .5f * left);
    }
    Tile art = FunnelArt;
    const int i = int(world * 20) % funnelFrames;
    art.x += i % funnelColumns * FunnelArt.w;
    art.y += (i / funnelColumns + (front ? funnelFrames / funnelColumns : 0)) * FunnelArt.h;
    sprite(art, px - w / 2, py + 5 - h, w, h, 0, 0xffffff, left, whirlSheet);
    // Lightning leaps out of its sides in arcs, as wide as slashes. Each strikes, thins out and breaks up, and then the next one
    // comes from somewhere else. Half of them pass behind him.
    for (int k = front ? 0 : 1; k < 8; k += 2)
    {
        const float at = age * 5 + k * .125f, u = at - int(at);
        const int n = int(at), dice = (n * 167 + k * 211 + n * k * 37) % 360, side = (n + k / 2) % 2 ? 1 : -1;
        const float up = (dice * 13 % 100) * .01f, lean = (dice * 7 % 60 - 34) * pi / 180, size = (.84f + dice % 7 * .07f) * grow;
        const float aw = ArcArt.w * .5f * size, ah = ArcArt.h * .5f * size;
        // The edge that the arc leaves from stays in the side of the funnel, whichever way it leans.
        const float fromX = px + side * (2 + 46 * up) * grow, fromY = py - (30 + 88 * up) * grow;
        const float a = fromX + side * cosine(lean) * aw / 2, b = fromY + sine(lean) * aw / 2;
        Tile q = ArcArt;
        q.x += (dice + n) % arcs * ArcArt.w;
        q.y += int(u * arcStages) * ArcArt.h;
        sprite(Glow, a + side * aw * .2f - 50, b - 60, 100, 120, 0, ice, (1 - u) * .7f * left);
        sprite(q, a - aw / 2, b - ah / 2, side * aw, ah, lean, 0xffffff, left * (u < .7f ? 1 : (1 - u) / .3f), whirlSheet);
    }
    if (!front)
        return;
    for (int j = 0; j < 8; ++j)
    {
        // Dust rolls round his feet.
        const float turn = world * 13 + j * pi / 4, size = 15 + j * 5 % 9;
        show(Puff, j, px + cosine(turn) * 34 * grow, py - 4 + sine(turn) * 4, 1, 0, size / 13, 0xd9ecff, .8f * left);
    }
    // Coils of it run up the funnel, which is wider further up.
    for (int j = 0; j < 3; ++j)
    {
        const float at = world * 2.4f + j / 3.f, up = at - int(at);
        const int path = int(world * 8) + j * 2;
        const float wide = (15 + 148 * up * root(up)) * grow * (.55f + .45f * left), tall = 12 + 30 * up;
        sprite(frameOf(CoilArt, path % coils, CoilArt.w), px - wide / 2, py + 5 - (11 + 137 * up) * h * 2 / FunnelArt.h - tall * .3f, wide, tall,
               0, 0xffffff, left * low(1, (1 - up) * 4), whirlSheet);
    }
    // Charge crackles along the ground on both sides of him.
    for (int side = -1; side <= 1; side += 2)
        for (int j = 0; j < 2; ++j)
        {
            const int beat = int(world * 18) + j * 3 + side;
            const float size = 26 + j * 8, reach = (30 + j * 30 + beat * 7 % 18) * grow;
            if (floorAt(x + side * reach) < y + 8 && floorId >= 0)
                sprite(frameOf(SparkArt, (beat + 1) % 6, sparkStep), px + side * reach - size / 2, py - size * .72f, size, size, 0, frost,
                       .95f * left, livingSheet);
        }
}
// Lightning goes to everything it hits, and crackles on it for a moment.
inline void Run::zap(float a, float b)
{
    // Every other beat is weaker, so that a foe who survives does not flicker fast.
    const bool strong = int((whirlTime - whirl) / whirlGap + .5f) % 2 == 0;
    zaps[zapId % 10] = {a, b, zapTime, zapId, strong ? 1.f : .4f};
    zapId++;
    burst(a, b, 6, snow, 220);
}
// It lights the sky, unless the storm has just done so, and keeps distant lightning away for a while. So there are never
// more than three flashes in a second.
inline void Run::flashSky()
{
    whirlFlash = sky.farAge > 1 && sky.age > 1;
    sky.far = high(sky.far, skyRest);
}
// How much the sky lights up. Only when it starts and when it ends, so that nothing ever flickers fast.
inline float Run::whirlLight() const
{
    if (!whirlFlash)
        return 0;
    const float age = whirl > 0 ? whirlTime - whirl : discharge, left = high(0, 1 - age / .5f);
    return (whirl > 0 ? .85f : .55f) * left * left;
}
// The lightning that reaches beyond the tornado: the bolt that starts it, those to its foes, and what runs out at the end.
inline void Run::whirlBolts(float offset)
{
    const float age = whirlTime - whirl, px = rounded(x - offset), py = rounded(y);
    // Draws the last part of a painted bolt, so that it ends at a, b.
    const auto bolt = [&](float fromX, float fromY, float a, float b, int art, float thick, int tint, float alpha) {
        const float dx = a - fromX, dy = b - fromY, far = low(root(dx * dx + dy * dy), 240), w = BoltArt.w * .5f * thick;
        Tile q = frameOf(BoltArt, art % 4, boltStep);
        q.y += q.h - int(far * 2);
        q.h = int(far * 2);
        sprite(q, a - dx / 2 - w / 2, b - dy / 2 - far / 2, w, far, angle(-dx, dy), tint, alpha, livingSheet);
    };
    for (const auto &q : zaps)
    {
        if (q.ttl <= 0)
            continue;
        const float u = 1 - q.ttl / zapTime, a = q.x - offset, size = 46 + 16 * u;
        const int path = q.art + int(u * 4);
        if (whirl > 0 && u < .75f && mag(a - px) > 26)
        {
            const float fromX = px + sign(a - px) * 20, fromY = py - 88;
            bolt(fromX, fromY, a, q.y, path + 1, 1.5f, ice, .45f * (1 - u) * q.power);
            bolt(fromX, fromY, a, q.y, path, 1, 0xffffff, low(1, (1 - u) * 2) * q.power);
            sprite(Glow, (fromX + a) / 2 - 45, (fromY + q.y) / 2 - 45, 90, 90, 0, ice, .8f * (1 - u) * q.power);
        }
        sprite(Glow, a - 45, q.y - 45, 90, 90, 0, frost, (1 - u) * q.power);
        sprite(frameOf(SparkArt, (path + int(world * 20)) % 6, sparkStep), a - size / 2, q.y - size / 2, size, size, 0, 0xffffff,
               low(1, (1 - u) * 2) * (.4f + .5f * q.power), livingSheet);
    }
    // It starts with a bolt out of the sky, into his blade.
    if (whirl > 0 && age < boltTime)
    {
        const float left = 1 - age / boltTime, top = -8 - viewDrop(), h = py - 30 - top, w = h * BoltArt.w / BoltArt.h;
        const int path = swings + int(age / .075f);
        sprite(frameOf(BoltArt, (path + 1) % 4, boltStep), px - w * .75f, top, w * 1.5f, h, 0, ice, .4f * left, livingSheet);
        sprite(frameOf(BoltArt, path % 4, boltStep), px - w / 2, top, w, h, 0, 0xffffff, low(1, left * 2.5f), livingSheet);
        for (int i = 0; i < 3; ++i)
            sprite(Glow, px - 60, py - 130 - i * 78, 120, 120, 0, 0x8fd4ff, left * .8f);
    }
    // A ring of it bursts outwards at both ends, with a splash on the ground.
    const bool starts = whirl > 0;
    const float t = (starts ? age : discharge) / .36f;
    if (t >= 1)
        return;
    const float a = starts ? px : rounded(dischargeX - offset), b = starts ? py : rounded(dischargeY);
    const float size = 70 + 250 * root(t), splash = .75f + .35f * t;
    sprite(Glow, a - 110, b - 150, 219, 200, 0, frost, 1 - t);
    sprite(frameOf(ShockArt, int(t * shocks), ShockArt.w), a - size / 2, b - 50 - size * .36f, size, size * .72f, 0, 0xffffff,
           low(1, (1 - t) * 1.6f), whirlSheet);
    sprite(frameOf(StrikeArt, int(t * 3), strikeStep), a - StrikeArt.w * splash / 2, b + 3 - StrikeArt.h * splash, StrikeArt.w * splash,
           StrikeArt.h * splash, 0, 0xffffff, 1, livingSheet);
    for (int j = 0; j < 8; ++j)
    {
        const float turn = j * pi / 4 + .3f, reach = 30 + 100 * t, s = 34 - 14 * t;
        sprite(frameOf(SparkArt, (j + int(t * 9)) % 6, sparkStep), a + cosine(turn) * reach - s / 2, b - 50 + sine(turn) * reach * .7f - s / 2,
               s, s, 0, frost, 1 - t, livingSheet);
    }
}
// The gauge, below the dash in the corner.
inline void Run::furyBar()
{
    const bool full = fury >= furyFull;
    const bool lit = full && int(time * 6) % 2;
    label("ULT", 19, 49, 1, full ? amber : ivory, false);
    for (int i = 0; i < furyFull; ++i)
    {
        const float a = 50 + i * 81.f / furyFull, w = 81.f / furyFull - 1;
        box(a, 50, w, 5, 0x243363);
        if (whirl > 0)
            box(a, 50, w * bound(whirl / whirlTime * furyFull - i, 0, 1), 5, cyan);
        else if (i < fury)
            box(a, 50, w, 5, lit ? ivory : full ? amber : scarlet);
    }
    if (!full)
        return;
    label(pad == NoPad            ? "RIGHT CLICK"
          : pad == PlayStationPad ? "TRIANGLE"
          : pad == NintendoPad    ? "X BUTTON"
                                  : "Y BUTTON",
          76, 62, 1, lit ? ivory : amber);
}
} // namespace blast
