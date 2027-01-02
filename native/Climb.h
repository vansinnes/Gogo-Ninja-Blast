#pragma once
#include "Run.h"
#include "ClimbArt.h"
namespace blast
{
// A tower is a wall that stands on a strip and makes a shaft with the side of the next strip, which has to be a
// higher one that joins it with gap 0. Its foot is this far above the ground, so that he can walk in under it.
struct Tower
{
    int stage, strip;
    float offset, width, top, foot; // from the left edge of the strip, and its top as a height in the world
};
inline constexpr Tower towers[] = {
    // Moonlit Roofs
    {Roofs, 10, 182, 48, -34, 64}, {Roofs, 25, 184, 48, -18, 64}, {Roofs, 26, 196, 46, -240, 64},
    // Moon Gate Temple
    {MoonGate, 13, 164, 48, -44, 64}, {MoonGate, 22, 168, 50, -186, 64},
    // Jade Falls
    {JadeFalls, 10, 140, 46, -70, 64}, {JadeFalls, 19, 142, 46, -25, 64}, {JadeFalls, 20, 138, 46, -264, 64},
    // Ember Keep
    {EmberKeep, 10, 150, 46, -104, 64}, {EmberKeep, 23, 158, 46, -220, 64},
    {-1}};
// Thorns on a wall of the shaft on that strip: -1 is its left wall, 1 its right. From and to are heights in the world.
struct Thorn
{
    int stage, strip, side;
    float from, to;
};
inline constexpr Thorn thorns[] = {
    // Moonlit Roofs

    // Moon Gate Temple

    // Jade Falls
    {JadeFalls, 19, 1, 76, 104}, {JadeFalls, 20, 1, -180, -152},
    // Ember Keep
    {EmberKeep, 10, 1, 62, 92}, {EmberKeep, 10, -1, -4, 20}, {EmberKeep, 23, 1, 84, 110},
    {EmberKeep, 23, -1, 8, 42}, {EmberKeep, 23, 1, -140, -108},
    {-1}};
constexpr float thornDepth = 9;
// Gems and enemies on the way up: distance from the left edge of the strip, and height in the world.
struct Treasure
{
    int stage, strip;
    float offset, y;
};
inline constexpr Treasure treasures[] = {
    // Moonlit Roofs
    {Roofs, 10, 324, 150}, {Roofs, 10, 324, 98}, {Roofs, 10, 286, 38}, {Roofs, 10, 246, -2},
    {Roofs, 25, 324, 158}, {Roofs, 25, 324, 106}, {Roofs, 25, 286, 46}, {Roofs, 25, 248, 8},
    {Roofs, 26, 334, -66}, {Roofs, 26, 334, -118}, {Roofs, 26, 298, -176}, {Roofs, 26, 258, -212},
    // Moon Gate Temple
    {MoonGate, 13, 304, 146}, {MoonGate, 13, 304, 94}, {MoonGate, 13, 266, 36}, {MoonGate, 13, 228, -2},
    {MoonGate, 22, 314, 150}, {MoonGate, 22, 314, 98}, {MoonGate, 22, 274, 38}, {MoonGate, 22, 234, 0},
    {MoonGate, 22, 234, -52}, {MoonGate, 22, 276, -112}, {MoonGate, 22, 314, -150},
    // Jade Falls
    {JadeFalls, 10, 264, 188}, {JadeFalls, 10, 272, 138}, {JadeFalls, 10, 238, 70}, {JadeFalls, 10, 206, 14},
    {JadeFalls, 10, 232, -42},
    {JadeFalls, 19, 262, 194}, {JadeFalls, 19, 276, 126}, {JadeFalls, 19, 240, 62}, {JadeFalls, 19, 212, 22},
    {JadeFalls, 20, 262, -34}, {JadeFalls, 20, 270, -72}, {JadeFalls, 20, 232, -118}, {JadeFalls, 20, 204, -152},
    {JadeFalls, 20, 228, -204},
    // Ember Keep
    {EmberKeep, 10, 276, 190}, {EmberKeep, 10, 278, 140}, {EmberKeep, 10, 242, 76}, {EmberKeep, 10, 212, 46},
    {EmberKeep, 10, 246, 2}, {EmberKeep, 10, 276, -50},
    {EmberKeep, 23, 286, 204}, {EmberKeep, 23, 290, 154}, {EmberKeep, 23, 252, 88}, {EmberKeep, 23, 222, 60},
    {EmberKeep, 23, 250, 0}, {EmberKeep, 23, 290, -50}, {EmberKeep, 23, 248, -116}, {EmberKeep, 23, 220, -154},
    {EmberKeep, 23, 258, -200},
    {-1}};
struct Guest
{
    int stage, strip, kind; // only kinds that hover
    float offset, y;
};
inline constexpr Guest guests[] = {
    // Moonlit Roofs
    {Roofs, 10, Flyer, 285, 10}, {Roofs, 25, Flyer, 286, 14}, {Roofs, 26, Flyer, 296, -200},
    // Moon Gate Temple
    {MoonGate, 13, Flyer, 266, 0}, {MoonGate, 22, Flyer, 274, 10}, {MoonGate, 22, Drone, 274, -190},
    // Jade Falls
    {JadeFalls, 10, Flyer, 240, -30}, {JadeFalls, 20, Flyer, 236, -190},
    // Ember Keep
    {EmberKeep, 10, Flyer, 250, -20}, {EmberKeep, 23, Flyer, 262, 20}, {EmberKeep, 23, Flyer, 262, -170},
    {-1}};
inline void Run::setTowers()
{
    nt = 0;
    for (const auto &t : towers)
    {
        if (t.stage != stage || np + nt >= maxPlats)
            continue;
        const auto &q = plats[t.strip];
        Platform v{q.x + t.offset, t.top, t.width, 7, t.top};
        v.bottom = q.y - t.foot;
        v.timer = 0;
        v.base = t.strip;
        plats[np + nt++] = v;
    }
}
// Adds what lives in the shaft of strip i. The guard of the exit has to stay the last enemy.
inline void Run::stockShaft(int i)
{
    for (const auto &t : treasures)
        if (t.stage == stage && t.strip == i && ng < maxGems)
            gems[ng++] = {plats[i].x + t.offset, t.y, false};
    for (const auto &g : guests)
        if (g.stage == stage && g.strip == i && ne < maxEnemies - 1)
            enemies[ne++] = {g.kind, float(toughness(g.kind)), i, plats[i].x + g.offset, g.y, g.y, g.kind > Demon ? 1.4f : .8f};
}
// Keeps what hovers in a shaft between its walls.
inline void Run::leash(Enemy &b) const
{
    for (int i = np; i < np + nt; ++i)
        if (plats[i].base == b.platform)
            b.x = bound(b.x, plats[i].x + plats[i].w + 16, plats[b.platform].x + plats[b.platform].w - 16);
}
// The tower whose shaft the ninja is in, or -1. Below its foot he counts as in it only between the walls.
inline int Run::shaft() const
{
    for (int i = np; i < np + nt; ++i)
    {
        const auto &q = plats[i];
        const auto &ground = plats[q.base];
        if (x > q.x + q.w - 4 && x < ground.x + ground.w + 4 && y > q.y - 90 && y <= ground.y + 1)
            return i;
    }
    return -1;
}
// Calls face(side, x, top, bottom) for every wall: side is 1 for one that stops a ninja who moves right.
template <class Face> void Run::walls(Face face) const
{
    for (int i = 0; i < np + nt; ++i)
    {
        const auto &q = plats[i];
        if (q.type == 3 || q.type == 5 || q.timer > 0 || q.x > x + 80 || q.x + q.w < x - 80)
            continue;
        // Stairs lead onto it without a step.
        const bool openLeft = i > 0 && i < np && plats[i - 1].type == 5 && mag(plats[i - 1].x + plats[i - 1].w - q.x) < 1;
        const bool openRight = i + 1 < np && plats[i + 1].type == 5 && mag(plats[i + 1].x - q.x - q.w) < 1;
        stretches(i, 0, q.w, [&](float from, float to) {
            if (from > 0 || !openLeft)
                face(1, q.x + from, q.y, q.bottom);
            if (to < q.w || !openRight)
                face(-1, q.x + to, q.y, q.bottom);
        });
    }
}
// Stops him at walls and under towers, and finds the wall that he touches.
inline void Run::meetWalls(float lastX, float lastY, int direction)
{
    wallSide = 0;
    if (fly || stage == EclipseShrine)
        return;
    const float tall = crouch ? 22.f : bodyTall;
    for (int i = np; i < np + nt; ++i)
    {
        const auto &q = plats[i];
        if (vy < 0 && x > q.x - bodyHalf + 2 && x < q.x + q.w + bodyHalf - 2 && lastY - tall >= q.bottom - 1 &&
            y - tall < q.bottom)
        {
            y = q.bottom + tall;
            vy = 0;
        }
    }
    int key = 0;
    walls([&](int side, float face, float top, float bottom) {
        if (y <= top || y - tall >= bottom - 1)
            return;
        const float stand = face - side * bodyHalf, before = (lastX - stand) * side, now = (x - stand) * side;
        // Feet that only just miss the top land on it.
        if (y - top < 2 && now > 0 && now <= bodyHalf + 6 && (direction == side || dash > 0))
        {
            y = top;
            if (now < 4.1f)
                x = stand + side * 4.1f; // where the floor begins to hold him
            return;
        }
        if (now > 0 && (before <= .1f || now <= bodyHalf))
        {
            // Crossing it stops him at once. One who falls past a corner is eased out instead.
            x = stand + side * (before <= .1f ? 0 : high(0, low(now, before) - 240 * dt));
            dash = low(dash, 0);
            if (vx * side > 0)
                vx = 0;
            // Hands on the edge: he swings himself up.
            if (direction == side && y - top < vaultReach && vy > -200 && floorId < 0 && whirl <= 0)
                vy = -root(2100 * (y - top + 8));
        }
        if (mag((x - stand) * side) < 1.5f && y - 22 < bottom)
        {
            wallSide = side;
            key = rounded(face) * 2 + (side > 0);
        }
    });
    // He steps onto the top without flying far over it, since some roofs are narrow.
    if (hold > 0 && direction == holdSide && !wallSide && vy < -130)
        vy = -130;
    if (!wallSide || floorId >= 0)
        return;
    // A new wall gives back his grip, his double jump and his air dash.
    if (direction != -wallSide && key != wallKey && vy > -brushSpeed)
    {
        wallKey = key;
        hang = hangTime;
        kicks = 0;
        air = 1;
        airDash = true;
    }
    // On the way up he can already kick off it.
    if (direction == wallSide && vy > -brushSpeed && kickTime <= 0 && daze <= 0 && whirl <= 0)
    {
        hold = wallGrace;
        holdSide = wallSide;
    }
}
// Whether he holds on to the wall he touches. Once he does, or after a kick, only steering away lets go.
inline bool Run::clings(int direction) const
{
    return wallSide && floorId < 0 && dash <= 0 && daze <= 0 && whirl <= 0 && !fly && kickTime <= 0 && vy >= -gripSpeed &&
           (direction == wallSide || (!direction && (grip || kicks || leapt)));
}
inline void Run::holdWall(int keys)
{
    grip = true;
    hold = wallGrace;
    holdSide = wallSide;
    flip = 0;
    wallTime += dt;
    if (keys & Down)
    {
        hang = 0;
        vy = low(slipSpeed, vy + 1200 * dt);
    }
    else if (vy > slideSpeed + 1)
        vy = high(slideSpeed, vy - 4200 * dt);
    else if (hang > 0)
    {
        hang -= dt;
        vy = 0;
    }
    else
        vy = low(slideSpeed, vy + 900 * dt);
    const float hand = x + wallSide * bodyHalf;
    if (wallTime <= dt * 1.5f)
        burst(hand, y - bladeHeight, 5, 0xffec94, 80); // The blade bites.
    if (vy > 20)
    {
        // The blade scrapes along the wall.
        if (random() < .5f)
            sparks[sparkId++ % 180] = {hand - wallSide * 2.f, y - bladeHeight, -wallSide * (20 + random() * 110), -30 - random() * 120,
                                       .12f + random() * .22f, random() < .5f ? 0xffec94 : 0xffa52e};
        scrape -= dt;
        if (scrape <= 0)
        {
            sound(Scrape);
            scrape = .24f;
        }
    }
}
inline void Run::kickOff()
{
    vx = -holdSide * kickSpeed;
    vy = -high(100, kickLift - kickLoss * kicks);
    kicks++;
    leapt = true;
    grip = false;
    hang = 0;
    kickTime = kickLock;
    kickDir = -holdSide;
    hold = buffer = coy = flip = 0;
    wallSide = 0;
    burst(x + holdSide * bodyHalf, y - 6, 9, 0xd1e4fe, 110);
    sound(Kick);
}
// Where the walls of the shaft on a strip stand: -1 is the left one, the side of its tower.
inline float Run::shaftFace(int strip, int side) const
{
    for (int i = np; side < 0 && i < np + nt; ++i)
        if (plats[i].base == strip)
            return plats[i].x + plats[i].w;
    return plats[strip].x + plats[strip].w;
}
inline void Run::prick()
{
    for (const auto &t : thorns)
    {
        if (t.stage != stage)
            continue;
        const float away = (shaftFace(t.strip, t.side) - x) * t.side;
        if (away < bodyHalf + thornDepth - 3 && away > 0 && y > t.from + 3 && y - 36 < t.to)
            hurt();
    }
}
// Moves the camera. In a shaft it stays still between the walls, and it rises with the ground or wall he is on, so
// that on high roofs he is no closer to the edge of the screen than on low ones.
inline void Run::look(bool jump)
{
    if (floorId >= 0 || grip)
        perchGoal = y;
    if (jump)
        perch = perchGoal = y;
    follow(perch, perchSpeed, perchGoal, 7);
    const float high2 = low(bound((110 - perch) * 1.43f, 0, high(0, 205 - perch)), 290 - y);
    const float base = high(high(0, 86 - y) * .84f, high2);
    const int in = shaft();
    steady = bound(steady + (in >= 0 && y < plats[plats[in].base].y - 20 ? 2.5f : -2.5f) * dt, 0, 1);
    if (in >= 0)
        shaftX = (plats[in].x + plats[in].w + plats[plats[in].base].x + plats[plats[in].base].w) / 2;
    const float ease = steady * steady * (3 - 2 * steady);
    // In a shaft he stays in the middle of the screen, so that he sees what waits above him.
    const float rise = base + (high(0, 200 - y) - base) * ease;
    const float goal = bound(x - 202 + (shaftX - 290 - x + 202) * ease, 0, end - 640);
    if (jump)
    {
        lift = rise;
        liftSpeed = perchSpeed = 0;
        return;
    }
    follow(lift, liftSpeed, rise, 28);
    if (stage == EclipseShrine)
        return;
    follow(cam, camSpeed, goal, 18);
    cam = bound(cam, 0, end - 640);
}
inline void Run::towerArt(float offset)
{
    if (!nt)
        return;
    // The part of the world that is on the screen.
    const float from = -viewDrop() - 12, to = 372 - viewDrop();
    const auto piece = [&](Tile q, float a, float b, bool mirrored = false) {
        q.y += stage * climbing::stageStep;
        const float w = q.w * .5f, h = q.h * .5f;
        if (q.w > 0 && q.h > 0 && b + h > from && b < to)
            sprite(q, a, b, mirrored ? -w : w, h, 0, 0xffffff, 1, climbing::sheet);
    };
    // Cut in two halves that keep their outer ends, w wide together. skip leaves out rows at the top.
    const auto halves = [&](Tile q, float a, float b, float w, float skip = 0) {
        const int half = int(w);
        const Tile left{q.x, q.y + int(skip * 2), half, q.h - int(skip * 2)};
        piece(left, a, b);
        piece({q.x + q.w - half, left.y, half, left.h}, a + half * .5f, b);
    };
    // Repeats a piece from one height down to another.
    const auto fill = [&](Tile q, float a, float b, float bottom, bool mirrored = false) {
        for (const float h = q.h * .5f; b < bottom; b += h)
        {
            q.h = int(low(h, bottom - b) * 2);
            piece(q, a, b, mirrored);
        }
    };
    const int light = stage == JadeFalls ? 0x5affa0 : 0xff8a3a;
    for (int i = np; i < np + nt; ++i)
    {
        const auto &q = plats[i], &ground = plats[q.base];
        const float a = q.x - offset, edge = ground.x + ground.w - offset;
        if (edge < -30 || a > 660)
            continue;
        halves(climbing::Gate, a, q.bottom, q.w, climbing::Gate.h * .5f - (ground.y - q.bottom));
        // The wall is filled from its foot, and a window that would not fit below the roof is left out.
        const Tile wall{climbing::Wall.x + climbing::Wall.w / 2 - int(q.w), climbing::Wall.y, int(q.w) * 2, climbing::Wall.h};
        const float tall = wall.h * .5f, roof = q.y + 16;
        for (float b = q.bottom; b > roof;)
        {
            const float rest = b - roof, h = low(rest, rest < tall - 8 ? tall / 2 : tall);
            Tile part = wall;
            part.h = int(h * 2);
            part.y += wall.h - part.h;
            b -= h;
            piece(part, a, b);
            const float middle = b + h - tall + climbing::windowY;
            if (h > tall / 2 && middle > from - 30 && middle < to + 30)
                sprite(Glow, a + q.w / 2 - 34, middle - 34, 68, 68, 0, light, .5f + .05f * sine(world * 5 + b));
        }
        const float grip = climbing::Edge.w * .5f;
        fill(climbing::Edge, a + q.w - grip, roof, q.bottom);
        // The wall across from it, from under its eaves.
        const auto &next = plats[q.base + 1 < np ? q.base + 1 : q.base];
        fill(climbing::Edge, edge, next.y + (stage == MoonGate ? 14 : 24), ground.y, true);
        halves(climbing::Foot, a - climbing::footOver, q.bottom - 7, q.w + climbing::footOver * 2);
        halves(climbing::Cap, a - climbing::capOver, q.y, q.w + climbing::capOver * 2);
    }
    for (const auto &t : thorns)
    {
        if (t.stage != stage)
            continue;
        const float face = shaftFace(t.strip, t.side) - offset;
        if (face < -30 || face > 670)
            continue;
        // A red gleam tells them from the harmless ironwork. It would be lost in the red sky of Ember Keep.
        for (float b = t.from + 12; b < t.to && stage != EmberKeep; b += 30)
            if (b > from - 30 && b < to + 30)
                sprite(Glow, face - t.side * 6 - 20, b - 20, 40, 40, 0, 0xff354b, .5f + .12f * sine(world * 4));
        fill(climbing::Thorns, t.side > 0 ? face - climbing::Thorns.w * .5f + 2 : face - 2, t.from, t.to, t.side > 0);
    }
}
} // namespace blast
