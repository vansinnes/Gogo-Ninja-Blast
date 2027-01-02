#pragma once
#include "Paint.h"
#include "WhirlArt.h"
namespace blast
{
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
        burst(x, y - 40, 22, 0x8beeff, 200);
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
        sprite(Glow, px - 105, py - 160, 210, 180, 0, 0x4fc8ff, .55f * left);
        sprite(Glow, px - 70, py - 40, 140, 60, 0, 0x75faff, .5f * left);
    }
    Tile art = FunnelArt;
    const int i = int(world * 30) % funnelFrames;
    art.x += i % funnelColumns * FunnelArt.w;
    art.y += (i / funnelColumns + (front ? funnelFrames / funnelColumns : 0)) * FunnelArt.h;
    sprite(art, px - w / 2, py + 5 - h, w, h, 0, 0xffffff, left, whirlSheet);
    // Slashes fly out of it at every angle, a new one from each of these every sixth of a second.
    for (int k = front ? 0 : 1; k < 8; k += 2)
    {
        const float at = age * 6 + k * .125f;
        const int n = int(at), dice = (n * 167 + k * 211 + n * k * 37) % 360, side = (n + k) % 2 ? 1 : -1;
        // It starts at the side of the funnel, somewhere up its height, and flies outwards.
        const float up = (dice * 13 % 100) * .01f, theta = (dice * 7 % 130 - 75) * pi / 180, u = at - n;
        const float size = 105 + dice * 7 % 55, a = px + side * (4 + 46 * up + 26 * u), b = py - (22 + 104 * up) * grow;
        sprite(frameOf(hero::Trail, int(u * 6), hero::Trail.w), a - size / 2, b - size / 2, side * size, size, theta,
               0xffffff, left, hero::sheet);
    }
    if (!front)
        return;
    for (int j = 0; j < 8; ++j)
    {
        // Dust rolls round his feet.
        const float turn = world * 13 + j * pi / 4, size = 15 + j * 5 % 9;
        show(Puff, j, px + cosine(turn) * 34 * grow, py - 4 + sine(turn) * 4, 1, 0, size / 13, 0xd9ecff, .8f * left);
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
