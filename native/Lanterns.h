#pragma once
#include "Run.h"
#include "Foes.h"
#include "Storm.h"
namespace blast
{
// Lanterns that can be cut down. One that falls on an enemy hurts it, and then burns on the roof for a while.
// Neither ever hurts the ninja.
struct LanternPost
{
    int stage, strip;
    float offset; // of the foot of the post, from the left edge of the strip
    int facing;   // which way the arm points: 1 right, -1 left
    float rope;
};
// The lantern hangs lanternArm to the side of the foot. Two posts back to back make a pair.
inline constexpr LanternPost lanternPosts[] = {
    {Roofs, 0, 207, 1, 10},      {Roofs, 5, 133, 1, 10},     {Roofs, 6, 77, 1, 6},
    {Roofs, 10, 167, 1, 10},     {Roofs, 12, 115, -1, 10},   {Roofs, 12, 115, 1, 10},
    {Roofs, 19, 67, 1, 6},      {Roofs, 25, 87, 1, 10},
    // The terraces are full of buildings and trees, so here they stand between those.
    {MoonGate, 4, 15, 1, 10},    {MoonGate, 5, 307, 1, 6},  {MoonGate, 10, 250, 1, 16},
    {MoonGate, 14, 36, -1, 8},   {MoonGate, 14, 36, 1, 8},   {MoonGate, 19, 18, 1, 10},
    {MoonGate, 22, 14, -1, 16},
    {JadeFalls, 0, 115, 1, 10},  {JadeFalls, 2, 167, -1, 10}, {JadeFalls, 5, 31, 1, 6},
    {JadeFalls, 10, 38, 1, 10},  {JadeFalls, 12, 143, -1, 10}, {JadeFalls, 15, 35, 1, 10},
    {JadeFalls, 16, 171, -1, 6}, {JadeFalls, 17, 59, 1, 10},
    {EmberKeep, 0, 97, 1, 10},   {EmberKeep, 1, 26, 1, 10},  {EmberKeep, 4, 173, -1, 6},
    {EmberKeep, 9, 25, 1, 10},   {EmberKeep, 14, 170, -1, 10}, {EmberKeep, 18, 29, 1, 10},
    {EmberKeep, 19, 167, -1, 10}, {EmberKeep, 21, 59, 1, 6}};
// Where the foot and the hook are in the post's art, at the game's size, and the lantern's middle below the rope's end.
constexpr float postW = PostArt.w * .5f, postH = PostArt.h * .5f, postFoot = 13, hookX = 50, hookY = 9;
constexpr float lanternArm = hookX - postFoot, lanternDrop = 18;
constexpr float lanternPull = 950, lanternReach = 88, lanternTop = 1.05f;
constexpr int lanternHarm = 3, lanternScore = 30;
// The fire reaches fireHalf to both sides for fireTime, and hurts again after every fireBeat. Its wreck stays for wreckTime.
constexpr float fireHalf = 30, fireTime = 2.2f, fireBeat = .5f, wreckTime = 9;
constexpr float noFloor = 999;
// Height of the roof at px, or noFloor over a gap.
inline float lanternFloor(const Run &r, float px)
{
    float top = noFloor;
    for (int i = 0; i < r.np; ++i)
    {
        const auto &q = r.plats[i];
        if (px >= q.x && px <= q.x + q.w && q.timer <= .68f)
            top = low(top, q.top(px));
    }
    return top;
}
inline float halfWidth(const Enemy &b)
{
    return b.kind == Brute ? 16.f : 10.f;
}
inline void Run::setLanterns()
{
    nl = 0;
    for (const auto &p : lanternPosts)
    {
        if (p.stage != stage || nl >= maxLanterns)
            continue;
        const auto &q = plats[p.strip];
        Lantern v{};
        v.x = q.x + p.offset + p.facing * lanternArm;
        v.y = q.y + 2 - postH + hookY;
        v.rope = p.rope;
        v.facing = p.facing;
        v.pays = p.strip >= save;
        lanterns[nl++] = v;
    }
}
inline void Run::swingLanterns()
{
    for (int i = 0; i < ne; ++i)
        enemies[i].scorch -= dt;
    for (int i = 0; i < nl; ++i)
    {
        auto &q = lanterns[i];
        // What is far away waits, as the enemies do.
        if (mag(q.x - x) > 700)
            continue;
        const bool hung = q.state == Hung;
        const float length = hung ? q.rope + lanternDrop : q.rope + 5;
        const float ux = sine(q.turn), uy = cosine(q.turn), a = q.x + ux * length, b = q.y + uy * length;
        // A light breeze, the ground shaking, and the ninja rushing past.
        float push = 26 * sine(world * .9f + q.x * .01f) + 20 * sine(world * 2.3f + q.x * .03f) +
                     shake * 40 * sine(world * 6 + q.x);
        const float near = high(0, 1 - mag(a - x) / 44) * high(0, 1 - mag(b - chest()) / 75);
        push += near * 3.4f * (dash > 0 ? dashDir * 625.f : vx);
        q.spin += (push * uy - lanternPull * ux) / length * dt;
        q.spin -= q.spin * (hung ? .8f : 2.f) * dt;
        bool blown = false;
        for (const auto &e : blasts)
        {
            // A blast is new for one step only. foes() runs first, so none is missed.
            if (e.ttl < .4f - dt * .5f)
                continue;
            const float dx = a - e.x, dy = b - e.y, far = root(dx * dx + dy * dy);
            q.spin += sign(dx) * 3 * high(0, 1 - far / (e.radius * 2.5f));
            // Measured generously, so that a rocket that hits the roof below it is enough.
            blown = blown || far < e.radius + 32;
        }
        q.turn += q.spin * dt;
        if (mag(q.turn) > lanternTop)
        {
            q.turn = lanternTop * sign(q.turn);
            q.spin *= -.3f;
        }
        if (hung)
        {
            const bool cut = cone(a - x, b - chest(), lanternReach) ||
                             cone(q.x + ux * q.rope * .5f - x, q.y + uy * q.rope * .5f - chest(), lanternReach);
            if (!cut && !blown)
                continue;
            q.state = Falling;
            q.px = a;
            q.py = b;
            q.vx = q.spin * length * uy;
            q.vy = -q.spin * length * ux;
            q.roll = -q.turn;
            q.whirl = -q.spin * .5f + (random() - .5f) * 2.4f;
            q.age = 0;
            q.rope = high(5, q.rope * .5f);
            q.spin += (random() - .5f) * 14;
            burst(q.x + ux * q.rope, q.y + uy * q.rope, 7, 0xffe2b0, 90);
            sound(Snip);
            // Only the sword earns anything.
            if (cut && q.pays)
            {
                score += lanternScore;
                q.gem = random() < 1 / 3.f;
            }
        }
        else if (q.state == Falling)
        {
            const float foot = q.py + lanternDrop;
            q.age += dt;
            q.vy += lanternPull * dt;
            q.px += q.vx * dt;
            q.py += q.vy * dt;
            q.roll += q.whirl * dt;
            if (random() < .3f)
                burst(q.px, q.py + 8, 1, stage == JadeFalls ? 0xa8ffb0 : 0xffb04a, 34);
            const float floor = lanternFloor(*this, q.px);
            bool lands = false;
            for (int j = 0; j < ne && !lands; ++j)
            {
                auto &v = enemies[j];
                const float tall = v.kind == Brute ? 66 : v.kind == Runner ? 58 : hovers(v.kind) ? 36 : 42;
                // It always falls a little way first, so that the cut can be seen.
                if (v.hp && q.age > .07f && mag(v.x - q.px) < 12 + halfWidth(v) &&
                    q.py + lanternDrop > v.y - tall + 6 && q.py < v.y)
                {
                    lands = true;
                    fell(v, lanternHarm);
                    v.scorch = fireBeat;
                }
            }
            if (floor < noFloor && !lands && q.py + lanternDrop >= floor)
            {
                // Beside a roof, rather than on it, it only bumps into the wall.
                if (foot <= floor + 8)
                    lands = true;
                else
                {
                    q.px -= q.vx * dt;
                    q.vx *= -.4f;
                }
            }
            if (q.py > 420)
                q.state = Lost;
            if (!lands)
                continue;
            shake = high(shake, 4);
            sound(Ignite);
            burst(q.px, q.py + 8, 26, 0xffa52e, 190);
            burst(q.px, q.py + 8, 8, 0xfff0d0, 130);
            q.age = 0;
            // Over a gap it goes out. Anywhere else the burning oil runs down to the roof.
            q.state = floor < noFloor ? Burning : Lost;
            if (q.state == Lost)
                continue;
            // The wreck does not hang over an edge.
            for (int j = 0; j < 9; ++j)
                q.px += 2 * (int(lanternFloor(*this, q.px - 18) > floor + 20) - int(lanternFloor(*this, q.px + 18) > floor + 20));
            q.py = lanternFloor(*this, q.px);
            mark(q.px, q.py + 6, 44, 0);
            if (q.gem && ng < int(sizeof gems / sizeof *gems))
            {
                gems[ng++] = {q.px, q.py - 36, false};
                burst(q.px, q.py - 36, 8, 0xffd24b, 70);
            }
        }
        else if (q.state == Burning)
        {
            const float floor = lanternFloor(*this, q.px);
            q.age += dt;
            // The roof under it can move, or give way.
            if (floor > q.py + 12 || q.age > wreckTime)
                q.state = Lost;
            q.py = floor;
            if (q.state == Lost || q.age > fireTime)
                continue;
            if (random() < .1f)
                burst(q.px + (random() * 2 - 1) * 24, q.py - 8, 1, 0xffa52e, 40);
            for (int j = 0; j < ne; ++j)
            {
                auto &v = enemies[j];
                const bool grounded = !hovers(v.kind) && (v.kind != Runner || v.vault <= 0);
                if (v.hp && grounded && v.scorch <= 0 && mag(v.x - q.px) < fireHalf + halfWidth(v) && mag(v.y - q.py) < 16)
                {
                    v.scorch = fireBeat;
                    fell(v, 1);
                }
            }
        }
    }
}
// The posts, what hangs from them and what is left of the fallen.
inline void Run::lanternsBack(float offset)
{
    const bool jade = stage == JadeFalls;
    for (int i = 0; i < nl; ++i)
    {
        const auto &q = lanterns[i];
        const float a = q.x - offset, b = q.y;
        if (q.state == Burning && q.px - offset > -40 && q.px - offset < 680)
        {
            Tile art = WreckArt;
            art.x += (q.age < 1.2f ? 0 : q.age < fireTime ? 1 : 2) * wreckStep;
            sprite(art, rounded(q.px - offset) - 24, rounded(q.py) + 2 - 24, 48, 24, 0, 0xffffff,
                   low(1, (wreckTime - q.age) * 1.5f), livingSheet);
        }
        if (a < -90 || a > 730)
            continue;
        sprite(PostArt, a - (q.facing > 0 ? hookX : postW - hookX), b - hookY, postW * q.facing, postH, 0, 0xffffff, 1,
               livingSheet);
        const float ux = sine(q.turn), uy = cosine(q.turn);
        sprite(White, a + ux * q.rope / 2 - q.rope / 2 - 1, b + uy * q.rope / 2 - 1, q.rope + 2, 2, pi / 2 - q.turn, 0xc79a62);
        if (q.state != Hung)
            continue;
        Tile art = jade ? JadeLanternArt : LanternArt;
        art.x += (int(world * 7) + i) % 4 * lanternStep;
        const float mx = a + ux * (q.rope + lanternDrop), my = b + uy * (q.rope + lanternDrop);
        sprite(Glow, mx - 42, my - 42, 84, 84, 0, jade ? 0x6affa0 : 0xff7a34,
               .62f + .05f * sine(world * 7 + i * 2) + .03f * sine(world * 17 + i));
        sprite(art, mx - 14, my - 19, 28, 38, -q.turn, 0xffffff, 1, livingSheet);
    }
}
// Falling lanterns and fire.
inline void Run::lanternsFront(float offset)
{
    const bool jade = stage == JadeFalls;
    for (int i = 0; i < nl; ++i)
    {
        const auto &q = lanterns[i];
        const float a = q.px - offset, b = q.py;
        if (q.state == Hung || q.state == Lost || a < -80 || a > 720)
            continue;
        if (q.state == Falling)
        {
            Tile art = jade ? JadeLanternArt : LanternArt;
            art.x += int(world * 14) % 4 * lanternStep;
            sprite(Glow, a - 46, b - 46, 92, 92, 0, jade ? 0x6affa0 : 0xff7a34, .8f);
            sprite(art, a - 14, b - 19, 28, 38, q.roll, 0xffffff, 1, livingSheet);
            continue;
        }
        if (q.age < .14f)
        {
            const float w = BurstArt.w * (.7f + q.age * 3), h = BurstArt.h * (.7f + q.age * 3);
            sprite(BurstArt, a - w / 2, b - h * .8f, w, h, 0, 0xffffff, 1, foeSheet);
        }
        // The flames start tall, settle low, and shrink as they burn out.
        const float left = bound((fireTime - q.age) * 2.5f, 0, 1) * low(1, .3f + q.age * 8);
        if (left <= 0)
            continue;
        sprite(Glow, a - 62, b - 66, 124, 100, 0, 0xff7a2a, .75f * left + .06f * sine(world * 19 + i));
        for (int j = 0; j < 7; ++j)
        {
            const float at = (j - 3) * 8.5f, ground = lanternFloor(*this, q.px + at);
            if (mag(ground - b) > 12)
                continue;
            Tile fire = FlameArt;
            fire.x += (int(world * 13) + j * 5 + i) % 6 * flameStep;
            const float tall = (24 - mag(at) * .36f + j * 5 % 4 + 2 * sine(world * 11 + j * 2)) * left *
                               (1 + high(0, .25f - q.age) * 2);
            const float wide = 13 + j * 3 % 4;
            sprite(fire, a + at - wide / 2, ground + 2 - tall, wide, tall, 0, 0xffffff, 1, stormSheet);
        }
    }
}
} // namespace blast
