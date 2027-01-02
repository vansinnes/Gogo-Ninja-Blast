#pragma once
#include "Opening.h"
namespace blast
{
// The Oni King's second life. When his health runs out for the first time he falls, and the dead raise him. He comes back as
// a skeleton with a new bar of health, four spells, and a fifth from direLife down. Only when that bar is empty is the game
// won, in victory(). A ninja who falls after that starts again at the second life. Times are in seconds.

// The scene between the two lives: he falls, ghosts rise from wispsAt on, and at risesAt they raise him. His eyes light up
// in the dark, and then comes his name.
constexpr float skullAt = 4.3f, burnAt = 4.75f, deadCardAt = 5.5f, rebirthEnd = 7.8f, passingEnd = 2.7f;
constexpr float deadSlamAt[] = {deadCardAt + .1f, deadCardAt + .27f, deadCardAt + .44f, deadCardAt + .72f};

// Grave hands: each marks the ground under the ninja for graveLead, then reaches graveTall up for graveHold.
constexpr float graveLead = .75f, graveHold = .32f, graveSink = .3f, graveTall = 74, graveHalf = 17;
// Ghost steps: he fades, comes back beside the ninja, and cuts. Only the blade hurts then, not he himself. The last one
// leaves him stunned.
constexpr float fadeTime = .22f, goneTime = .42f, hewTime = .16f, stepReach = 80;
inline float hewAt(bool dire) { return dire ? .78f : .87f; }
inline float stepTime(bool dire) { return dire ? 1.02f : 1.16f; }
// Reaping: waves that run out to both sides. Those on the ground are lowTop high. Tall ones begin where a crouching
// ninja ends, and reach the ledges.
constexpr float reapLead = .62f, reapSpeed = 400, lowTop = 30, tallFrom = 27, tallTop = 152;
inline float reapGap(bool dire) { return dire ? .82f : .98f; }
// Souls circle him while they gather, and then hunt the ninja one after the other. A slash ends them.
constexpr float soulLead = .95f, soulGap = .42f, soulLife = 5.2f;
// The giant: it rises, its hand comes down three times, and then its breath burns the whole floor. Only the ledges are safe.
constexpr float giantRise = 1.5f, slamGap = 1.05f, slamLead = .85f, slamHalf = 54, breathAt = 4.75f, floodAt = 6.25f, floodTime = 1.35f,
                giantEnd = 8.3f, floodTop = 46;
constexpr int slams = 3;
constexpr float wearyTime = 2.6f;

constexpr int ghost = 0x4dff7a, paleGhost = 0xd8ffd0, deepGhost = 0x1f9c56;
// Where his eyes are in each frame of his art, from the point between his feet when he faces left, in sheet pixels.
struct Gaze { int x, y; };
inline constexpr Gaze gazes[] = {{0, 0}, {0, 1}, {0, 2}, {0, 1}, {-6, 1}, {-8, 2}, {-6, 1}, {-8, 2}, {-4, 10}, {-22, 6}, {-19, 2}, {-8, 0},
                                 {6, 2}, {6, 0}, {-38, 4}, {-37, 7}, {11, 3}, {-17, 3}, {-7, 18}, {-13, 3}, {-6, -2}, {1, 21}, {-5, 22}};

inline void Run::clearGhosts()
{
    for (auto &q : graves)
        q.ttl = -9;
    for (auto &q : souls)
        q.ttl = 0;
    for (auto &q : scythes)
        q.live = false;
}
// Sets the arena up, for his first life or for a retry of the second.
inline void Run::raiseDead()
{
    Enemy &b = enemies[0];
    undead = risen;
    dire = tall = false;
    rebirth = passing = spellAge = kingGlide = 0;
    haunt = risen ? 1.f : 0.f;
    parts = 0;
    clearGhosts();
    if (!risen)
        return;
    b.hp = undeadLife;
    b.clock = 1.1f;
}
// He is out of reach while he is a ghost, and while he is part of the giant.
inline bool Run::phased() const { return presence() < .6f; }
// How much of him is there, from 0 to 1.
inline float Run::presence() const
{
    if (!undead || enemies[0].attack <= 0 || roar > 0)
        return 1;
    if (spell == GiantDead)
        return 1 - bound(spellAge / .35f, 0, 1);
    if (spell != GhostStep)
        return 1;
    const float t = spellAge - parts * stepTime(dire);
    return t < goneTime ? 1 - bound(t / fadeTime, 0, 1) : bound((t - goneTime) / (hewAt(dire) - goneTime - .08f), 0, 1);
}
// The ninja falls to the ground if he has to, steps back and watches.
inline void Run::standBy()
{
    const Enemy &b = enemies[0];
    dash = slash = flip = whirl = daze = kickTime = hold = 0;
    grip = leapt = crouch = false;
    face = sign(b.x - x);
    aim = face > 0 ? 0.f : pi;
    vy += 1050 * dt;
    const float last = y;
    y += vy * dt;
    floorId = -1;
    for (int i = 0; i < np; ++i)
        if (x > plats[i].x - 6 && x < plats[i].x + plats[i].w + 6 && last <= plats[i].y && y >= plats[i].y)
        {
            floorId = i;
            level = y = plats[i].y;
            vy = 0;
            break;
        }
    const bool back = floorId == 0 && mag(x - b.x) < 125;
    vx = back ? -face * 130.f : 0.f;
    x = bound(x + vx * dt, 14, end - 14);
}
inline void Run::beginRebirth(Enemy &b)
{
    rebirth = dt;
    score += 1000;
    clearGhosts();
    for (auto &q : shots)
        q.ttl = 0;
    for (auto &q : arrows)
        q.ttl = -emberTime;
    for (auto &q : lanes)
        q.ttl = 0;
    b.attack = b.stun = b.wait = b.vault = quake = roar = 0;
    enraged = false;
    cutAge = 9;
    stop = .22f;
    shake = 14;
    burst(b.x, b.y - 50, 60, 0xff354b, 330);
    burst(b.x, b.y - 50, 30, 0xfff0d0, 250);
    sound(KingFalls);
}
inline void Run::endRebirth()
{
    Enemy &b = enemies[0];
    rebirth = 0;
    undead = risen = true;
    haunt = 1;
    b.hp = undeadLife;
    b.y = b.base;
    b.pattern = b.lastHit = 0;
    b.lastHit = swings;
    b.clock = 1.1f;
    b.attack = b.stun = b.wait = 0;
    banner = 0;
    iframe = 1;
    // From here on a fall leads back to this moment.
    saveScore = score;
    saveKills = kills;
    saveStash = stash;
    saveFury = fury;
    roar = roarTime;
    shake = 14;
    sound(DeadRoar);
}
inline void Run::playRebirth(int taps)
{
    Enemy &b = enemies[0];
    const float before = rebirth;
    rebirth += dt;
    const auto reached = [&](float t) { return before < t && rebirth >= t; };
    if (rebirth >= rebirthEnd || ((taps & (Confirm | Jump)) && rebirth > .8f))
    {
        endRebirth();
        return;
    }
    standBy();
    b.y = low(b.base, b.y + 420 * dt);
    b.flash = 0;
    if (reached(.75f)) // He goes down on his knees.
    {
        quake = quakeTime;
        quakeX = b.x;
        shake = high(shake, 9);
        mark(b.x, plats[0].y, 70, 1);
        burst(b.x, b.y, 20, 0x8f86b5, 170);
        sound(Stomp);
    }
    quake = high(0, quake - dt);
    if (rebirth > wispsAt && rebirth < risesAt)
    {
        shake = high(shake, 1 + 3 * (rebirth - wispsAt) / (risesAt - wispsAt));
        if (random() < .3f)
            burst(random() * 640, plats[0].y - 2, 1, random() < .5f ? ghost : deepGhost, 120);
    }
    if (reached(wispsAt))
        sound(KingRises);
    if (reached(risesAt))
    {
        undead = true;
        shake = 16;
        stop = .1f;
        flashSky();
        mark(b.x, plats[0].y, 70, 1);
        burst(b.x, b.y - 50, 70, ghost, 380);
        burst(b.x, b.y - 50, 40, paleGhost, 280);
        sound(Thunder);
    }
    if (reached(burnAt - .3f))
        sound(Eyes);
    if (reached(deadSlamAt[0]))
        sound(NameSlam);
}
inline void Run::beginPassing(Enemy &b)
{
    passing = dt;
    clearGhosts();
    b.attack = b.stun = quake = roar = 0;
    stop = .25f;
    shake = 16;
    burst(b.x, b.y - 50, 70, ghost, 360);
    burst(b.x, b.y - 50, 40, paleGhost, 260);
    sound(KingPasses);
}
// What is left of him goes up in souls, and the night turns back.
inline void Run::playPassing()
{
    Enemy &b = enemies[0];
    passing += dt;
    standBy();
    if (passing < 1.8f)
    {
        shake = high(shake, 3);
        if (random() < .5f)
            burst(b.x + (random() * 2 - 1) * 50, b.y - random() * 100, 1, random() < .5f ? ghost : paleGhost, 200);
    }
    if (passing >= passingEnd)
        victory();
}
// The one place where the last boss is beaten for good.
inline void Run::victory()
{
    passing = 0;
    slain();
    mode = Won;
    delay = .6f;
    score += 2650;
    sound(Clear);
}
inline void Run::deadKing(Enemy &b)
{
    const float ground = plats[0].y;
    quake = high(0, quake - dt);
    kingGlide *= .96f;
    if (roar > 0)
    {
        roar -= dt;
        shake = high(shake, 5);
        if (mag(x - b.x) < 150)
            x = bound(x + sign(x - b.x) * 190 * dt, 12, end - 12);
        return;
    }
    if (!dire && b.hp <= direLife && !phased())
    {
        // His wrath: a second roar, and then the giant wakes.
        dire = true;
        roar = roarTime;
        clearGhosts();
        b.pattern = 0;
        b.attack = b.stun = 0;
        b.clock = .35f;
        stop = .09f;
        shake = 14;
        mark(b.x, b.y, 70, 1);
        burst(b.x, b.y - 60, 60, ghost, 340);
        burst(b.x, b.y - 60, 30, paleGhost, 260);
        sound(DeadRoar);
        return;
    }
    if (b.stun > 0)
    {
        b.stun -= dt;
        b.clock = dire ? .55f : .7f;
        return;
    }
    if (b.attack <= 0)
    {
        // He glides after the ninja, without a step.
        b.dir = sign(x - b.x);
        if (mag(x - b.x) > 105)
        {
            kingGlide += (b.dir * (dire ? 125.f : 100.f) - kingGlide) * .06f;
            b.x = bound(b.x + kingGlide * dt, 50, 590);
        }
        b.clock -= dt;
        if (b.clock > 0)
            return;
        spell = dire ? direOrder[b.pattern % int(sizeof direOrder / sizeof *direOrder)]
                     : hauntOrder[b.pattern % int(sizeof hauntOrder / sizeof *hauntOrder)];
        b.pattern++;
        b.attack = 1;
        spellAge = 0;
        parts = 0;
        tall = random() < .5f;
        sound(spell == GhostStep ? Vanish : spell == GiantDead ? GiantWakes : spell == SoulFlock ? SoulCry : Warning);
        if (spell == SoulFlock)
            for (int i = 0; i < (dire ? 7 : 5); ++i)
                souls[i] = {b.x, b.y - 70, 0, 0, soulLife, soulLead + i * soulGap};
        return;
    }
    const float before = spellAge;
    spellAge += dt;
    const auto reached = [&](float t) { return before < t && spellAge >= t; };
    const auto finish = [&](float rest, float stun) {
        b.attack = 0;
        b.clock = rest;
        b.stun = stun;
    };
    if (spell == GraveHands)
    {
        const int n = dire ? 10 : 7;
        const float gap = dire ? .36f : .43f;
        b.dir = sign(x - b.x);
        if (parts < n && spellAge >= .45f + parts * gap)
        {
            const auto open = [&](float a, float h) { graves[graveId++ % 24] = {a, h, graveLead}; };
            // It leads a running ninja a little, so he cannot just keep going one way.
            const float a = bound(x + vx * (parts % 3 == 2 ? .55f : .12f), 14, end - 14);
            const bool up = y <= 200 && level < 200 && floorAt(a) > 0 && ((a > plats[1].x && a < plats[1].x + plats[1].w) || (a > plats[2].x && a < plats[2].x + plats[2].w));
            open(a, up ? plats[1].y : ground);
            if (dire && parts % 3 == 1)
            {
                open(a - 92, ground);
                open(a + 92, ground);
            }
            parts++;
        }
        if (spellAge > .45f + n * gap + .5f)
            finish(dire ? .7f : .95f, 0);
    }
    else if (spell == GhostStep)
    {
        const int n = dire ? 4 : 3;
        const float start = parts * stepTime(dire), hew = start + hewAt(dire);
        if (reached(start + goneTime))
        {
            // Behind the ninja first, then in his way, and so on.
            const int side = mag(vx) > 30 ? sign(vx) : face;
            float to = x + (parts % 2 ? side : -side) * stepReach;
            if (to < 55 || to > 585)
                to = 2 * x - to;
            b.x = bound(to, 55, 585);
            b.dir = sign(x - b.x);
            burst(b.x, b.y - 50, 18, ghost, 170);
            sound(Warning);
        }
        if (reached(hew))
        {
            shake = high(shake, 5);
            sound(Reap);
        }
        if (spellAge >= hew && spellAge < hew + hewTime)
        {
            b.x = bound(b.x + b.dir * 290 * dt, 50, 590);
            const float ahead = (x - b.x) * b.dir;
            // A dash through him gets away from the blade, also with a wall behind the ninja.
            if (ahead > 4 && ahead < 132 && y > b.y - 140)
                hurt();
        }
        if (spellAge >= start + stepTime(dire))
        {
            parts++;
            if (parts < n)
            {
                burst(b.x, b.y - 50, 14, deepGhost, 150);
                sound(Vanish);
            }
            else
            {
                // His blade sticks in the ground.
                shake = high(shake, 9);
                burst(b.x + b.dir * 60, ground, 26, paleGhost, 190);
                sound(Clash);
                finish(.7f, stunTime);
            }
        }
    }
    else if (spell == Reaping)
    {
        const int n = dire ? 5 : 3;
        const float at = reapLead + parts * reapGap(dire);
        if (spellAge < at - .2f)
            b.dir = sign(x - b.x);
        if (parts < n && spellAge >= at)
        {
            for (int side = -1; side <= 1; side += 2)
                scythes[scytheId++ % 12] = {b.x + side * 26, side, tall, true};
            shake = high(shake, 6);
            burst(b.x + b.dir * 40, tall ? ground - 90 : ground - 8, 22, ghost, 240);
            sound(Reap);
            parts++;
            // Mostly the other kind next, so the ninja has to look.
            tall = random() < .68f ? !tall : tall;
        }
        if (parts >= n && spellAge > at - reapGap(dire) + .6f)
            finish(dire ? .8f : 1.1f, 0);
    }
    else if (spell == SoulFlock)
    {
        b.dir = sign(x - b.x);
        if (spellAge > soulLead + (dire ? 7 : 5) * soulGap + .2f)
            finish(dire ? .9f : 1.3f, 0);
    }
    else
    {
        if (reached(.4f))
            b.x = 320;
        if (spellAge < giantRise)
            shake = high(shake, 4);
        for (int i = 0; i < slams; ++i)
        {
            const float at = giantRise + i * slamGap;
            if (reached(at))
            {
                slamX = bound(x + vx * .2f, slamHalf, end - slamHalf);
                parts = i;
                sound(Warning);
            }
            if (reached(at + slamLead))
            {
                shake = 14;
                quake = quakeTime;
                quakeX = slamX;
                mark(slamX, ground, 70, 1);
                burst(slamX, ground - 4, 40, ghost, 260);
                sound(GiantSlams);
            }
            if (spellAge >= at + slamLead && spellAge < at + slamLead + .14f && mag(x - slamX) < slamHalf + 6)
                hurt();
        }
        if (reached(breathAt))
            sound(SoulCry);
        if (reached(floodAt))
        {
            shake = 12;
            sound(GhostFlood);
        }
        if (spellAge > floodAt && spellAge < floodAt + floodTime)
        {
            shake = high(shake, 5);
            if (y > ground - floodTop)
                hurt();
            burst(random() * 640, ground - 10, 1, random() < .5f ? ghost : paleGhost, 210);
        }
        if (spellAge >= giantEnd - .5f && b.attack > 0)
        {
            // He falls out of it, spent.
            burst(b.x, b.y - 50, 40, ghost, 240);
            shake = high(shake, 7);
            sound(Stomp);
            finish(.6f, wearyTime);
        }
    }
}
// Everything that his spells have set loose. It goes on when he has moved to the next one.
inline void Run::ghosts()
{
    if (!undead)
        return;
    const Enemy &b = enemies[0];
    const float ground = plats[0].y, top = y - (crouch ? 22 : 42);
    bool grabbed = false;
    for (auto &q : graves)
    {
        if (q.ttl <= -graveHold - graveSink)
            continue;
        const float before = q.ttl;
        q.ttl -= dt;
        if (before > 0 && q.ttl <= 0)
        {
            grabbed = true;
            burst(q.x, q.y - 4, 12, ghost, 210);
            burst(q.x, q.y - 4, 8, 0x8f86b5, 150);
            shake = high(shake, 4);
            mark(q.x, q.y, 40, 1);
        }
        if (q.ttl <= 0 && q.ttl > -graveHold && mag(x - q.x) < graveHalf + 5 && y > q.y - graveTall && top < q.y)
            hurt();
    }
    if (grabbed)
        sound(Claws);
    for (auto &q : scythes)
    {
        if (!q.live)
            continue;
        q.x += q.dir * reapSpeed * dt;
        if (q.x < -60 || q.x > end + 60)
            q.live = false;
        else if (mag(x - q.x) < 15 && (q.tall ? top < ground - tallFrom && y > ground - tallTop : y > ground - lowTop))
            hurt();
        if (!q.tall && random() < .25f)
            burst(q.x, ground - 4, 1, ghost, 120);
    }
    for (int i = 0; i < 10; ++i)
    {
        auto &q = souls[i];
        if (q.ttl <= 0)
            continue;
        if (q.wait > 0)
        {
            q.wait -= dt;
            const float turn = world * 3.4f + i * 2 * pi / (dire ? 7 : 5), wide = low(1, (soulLead + i * soulGap - q.wait) * 2.2f);
            q.x = b.x + cosine(turn) * 62 * wide;
            q.y = b.y - 74 + sine(turn) * 34 * wide;
            if (q.wait <= 0)
            {
                const float t = angle(chest() - q.y, x - q.x);
                q.vx = cosine(t) * 90;
                q.vy = sine(t) * 90;
                sound(EnemyShot);
            }
            continue;
        }
        q.ttl -= dt;
        // It turns towards him slowly, so a dash or a quick step leaves it behind.
        const float speed = (dire ? 185.f : 160.f) * low(1, .5f + (soulLife - q.ttl) * 1.2f);
        float t = angle(q.vy, q.vx), off = angle(chest() - q.y, x - q.x) - t;
        off -= off > pi ? 2 * pi : off < -pi ? -2 * pi : 0;
        t += bound(off, -2.3f * dt, 2.3f * dt);
        q.vx = cosine(t) * speed;
        q.vy = sine(t) * speed;
        q.x += q.vx * dt;
        q.y = low(q.y + q.vy * dt, ground - 9);
        if (q.ttl <= 0)
            burst(q.x, q.y, 10, deepGhost, 110);
        else if (cone(q.x - x, q.y - chest(), 86))
        {
            q.ttl = 0;
            slain();
            clash(q.x, q.y);
            burst(q.x, q.y, 20, ghost, 200);
        }
        else if (daze <= 0 && mag(q.x - x) < 14 && mag(q.y - chest()) < (crouch ? 13 : 21))
            hurt();
    }
}

// ---- pictures
inline void Run::ghostFire(float a, float b, float w, float h, int i, float alpha, float lean)
{
    sprite(frameOf(GhostFire, (int(world * 13) + i * 5) % 6, fireStep), a - w / 2, b - h, i % 2 ? w : -w, h, lean, 0xffffff, alpha, hauntSheet);
}
// Graves come up behind the arena, and sometimes something far larger.
inline void Run::graveyard(float offset)
{
    if (haunt <= 0)
        return;
    const float ground = plats[0].y;
    if (undead && enemies[0].attack > 0 && spell == GiantDead)
    {
        const float t = spellAge, up = bound(t / giantRise, 0, 1), down = bound((t - giantEnd + 1.1f) / .6f, 0, 1);
        const float rise = up * up * (3 - 2 * up) * (1 - down * down), sink = (1 - rise) * 285, sway = 3 * sine(world * 1.7f);
        const float middle = 320 - offset + sway, skullY = 142 + sink + 2 * sine(world * 2.3f);
        // The jaw hangs lower the longer it draws breath.
        const float gape = t > floodAt ? 1 - .8f * bound((t - floodAt - floodTime) * 3, 0, 1) : bound((t - breathAt) / 1.2f, 0, 1);
        const float shiver = t > breathAt && t < floodAt + floodTime ? rounded(1.5f * sine(world * 70)) : 0.f;
        sprite(Glow, middle - 240, 30 + sink, 480, 320, 0, 0x2fd06a, .35f);
        sprite(GiantChest, middle - 240, ground - 130 + sink, 480, 180, 0, 0x56786c, 1, hauntSheet);
        const float k = .36f, w = GiantSkull.w * k, h = GiantSkull.h * k, jawW = GiantJaw.w * k;
        sprite(GiantJaw, middle - jawW / 2 + shiver, skullY + .22f * 195 * k + 6 + 30 * gape, jawW, GiantJaw.h * k, 0, 0x7c9c8a, 1, hauntSheet);
        if (gape > 0)
            sprite(Glow, middle - 50 - 30 * gape, skullY + 78 - 30 * gape, 100 + 60 * gape, 60 + 60 * gape, 0, paleGhost, gape);
        sprite(GiantSkull, middle - w / 2 + shiver, skullY - 1.85f * 195 * k, w, h, 0, 0x94b4a0, 1, hauntSheet);
        for (int side = -1; side <= 1; side += 2)
        {
            const float ex = middle + side * 28 + shiver, ey = skullY + 23, size = 12 + 2 * sine(world * 9 + side) + 6 * gape;
            sprite(Glow, ex - size, ey - size, size * 2, size * 2, 0, ghost);
            ghostFire(ex + 1, ey + 9, 20 + 8 * gape, 30 + 16 * gape, side + 2);
            sprite(Glint, ex - 8, ey - 8, 16, 16, world * 2, paleGhost);
        }
        if (t > floodAt && t < floodAt + floodTime + .1f)
        {
            // Its breath pours down and spreads over the floor.
            Tile q = frameOf(PillarArt, int(world * 18) % 4, pillarStep);
            sprite(q, middle - 62, skullY + 76, 124, ground - skullY - 60, 0, 0xffffff, .95f, hauntSheet);
        }
    }
    struct Stone { Tile art; float x, size; };
    constexpr Stone stones[] = {{Grave3, 36, 1.f},   {Grave0, 92, .95f}, {Grave1, 160, 1.05f}, {Grave2, 222, 1.f},  {Grave3, 268, .85f}, {Grave1, 372, .9f},
                                {Grave0, 424, 1.1f}, {Grave2, 486, .9f}, {Grave3, 530, 1.05f}, {Grave0, 566, .85f}, {Grave1, 612, 1.f}};
    for (int i = 0; i < 11; ++i)
    {
        const auto &q = stones[i];
        const float up = bound(haunt * 1.9f - i * 5 % 11 * .08f, 0, 1), w = q.art.w * .5f * q.size, h = q.art.h * .5f * q.size;
        const float a = q.x - offset, b = ground + 3 - h * up + (up < 1 ? rounded(sine(world * 60 + i)) : 0.f);
        sprite(q.art, a - w / 2, b, w, h, 0, 0xa8b8c0, 1, hauntSheet);
        if (i % 3 == 0)
            ghostFire(a + 14, ground + 2, 12, 22 * up, i, .8f);
        if (i % 3 == 0 || q.art.x == Grave2.x)
            sprite(Glow, a - 24, ground - 50 * up, 48, 48, 0, deepGhost, .7f * up);
    }
}
inline void Run::deadKingArt(const Enemy &v, float a, float b)
{
    const float here = presence();
    const bool casting = v.attack > 0 && roar <= 0;
    const float t = spellAge - (spell == GhostStep ? parts * stepTime(dire) : spell == Reaping ? parts * reapGap(dire) : 0.f);
    const bool hewing = casting && spell == GhostStep && t >= hewAt(dire) && t < hewAt(dire) + hewTime + .14f;
    // How far he is into the swing that sends out a wave. parts has already counted it.
    const float swung = casting && spell == Reaping && parts ? spellAge - reapLead - (parts - 1) * reapGap(dire) : 9.f;
    int pose = oni::Idle + int(world * 5) % 4;
    if (roar > 0)
        pose = oni::Raise + int(world * 16) % 2;
    else if (v.stun > 0)
        pose = oni::Dazed + int(world * 3) % 2;
    else if (casting && spell == GhostStep)
        pose = hewing ? oni::Slash + int(bound((t - hewAt(dire)) * 15, 0, 2)) : int(oni::Low);
    else if (casting && spell == Reaping)
        pose = swung < .1f ? int(oni::Slash) : swung < .24f ? oni::Charge + 1 : tall ? oni::Raise + int(world * 9) % 2 : int(oni::Low);
    else if (casting && spell == GraveHands)
        pose = spellAge < .45f ? oni::Raise + int(world * 14) % 2 : oni::Throw + int(world * 4) % 2;
    else if (casting)
        pose = oni::Throw + int(world * 5) % 2;
    const auto &f = oni::frames[pose];
    // He hangs a little above the ground, except when he is spent.
    const float hover = v.stun > 0 || roar > 0 ? 0 : 3 + rounded(2 * sine(world * 3.1f));
    b -= hover;
    const auto draw = [&](float shift, int color, float alpha, float grow = 0) {
        const float w = f.art.w * .5f, h = f.art.h * .5f + grow;
        sprite(f.art, v.dir < 0 ? a + shift + f.x * .5f : a + shift - f.x * .5f - w, b + f.y * .5f - grow, v.dir < 0 ? w : -w, h, 0, color, alpha,
               undeadSheet);
    };
    if (here > .02f)
    {
        sprite(Glow, a - 110, b - 158, 220, 220, 0, ghost, .6f * here);
        const float swell = roar > 0 ? 1.8f : dire ? 1.3f : 1;
        for (int j = 0; j < 11; ++j)
            ghostFire(a + (j - 5) * 11, b + 4 + hover, 34, (52 + j * 17 % 30 - mag(float(j - 5)) * 7) * swell, j, (dire ? .7f : .5f) * here, (j - 5) * .05f);
    }
    if (roar > 0)
    {
        const float since = roarTime - roar;
        for (int j = 0; j < 3; ++j)
        {
            const float u = (since - j * .22f) / .55f, size = 60 + 560 * u;
            if (u > 0 && u < 1)
                sprite(GhostRing, a - size / 2, b - 70 - size / 2, size, size, j * 2.f, 0xffffff, 1 - u, hauntSheet);
        }
        sprite(Glow, a - 120, b - 190, 240, 240, 0, ghost, .9f);
        a += rounded(2 * sine(world * 90));
    }
    // What lags behind him as he glides, and as he cuts.
    const float trail = hewing ? v.dir * 20.f : kingGlide * .14f;
    if (mag(trail) > 4)
        for (int j = 3; j > 0; --j)
            draw(-trail * j, ghost, (.4f - .1f * j) * here);
    if (here < 1)
    {
        // He comes apart into mist, and forms out of it.
        for (int j = 0; j < 9 && here > .02f; ++j)
            ghostFire(a + (j - 4) * 15 + 5 * sine(world * 8 + j), b + 2 - j * 29 % 60, 40, 74 * (1.2f - here), j, .75f * (1 - mag(here * 2 - 1)));
        draw(0, ghost, here * here * .8f, 16 * (1 - here));
    }
    if (here >= .6f)
        draw(0, v.flash > 0 ? 0xd8ffd0 : 0xffffff, bound((here - .6f) / .35f, 0, 1));
    // His eyes show where he will be before the rest of him does.
    const bool gone = spell == GiantDead || t < goneTime;
    const float stare = here >= .99f ? 1.f : gone ? here : 1.f;
    for (int i = 0; i < 2 && stare > .05f; ++i)
    {
        const float ex = a - v.dir * (((i ? -9 : -30.5f) + gazes[pose].x) * .5f), ey = b + ((i ? -181 : -178) + gazes[pose].y) * .5f;
        const float size = (here < .99f || roar > 0 ? 26.f : 11.f) + 2 * sine(world * 11 + i);
        sprite(Glow, ex - size / 2, ey - size / 2, size, size, 0, ghost, stare);
        if (v.stun <= 0)
            ghostFire(ex - v.dir * 2, ey + 2, 7, 14, i + 3, .8f * stare, -v.dir * .5f);
        if (casting && spell == GhostStep && !gone && !hewing && t < hewAt(dire))
            sprite(Glint, ex - 11, ey - 11, 22, 22, world * 5, paleGhost);
    }
    if (hewing)
    {
        const float left = 1 - bound((t - hewAt(dire)) / (hewTime + .14f), 0, 1);
        sprite(Arc, a + v.dir * 46 - 120, b - 190, 240, 240, v.dir > 0 ? -.45f : pi + .45f, 0x6dff90, low(1, left * 1.6f));
    }
    // He holds the next wave in his blade.
    if (casting && spell == Reaping && swung > .24f && parts < (dire ? 5 : 3))
    {
        const float u = bound(1 - (reapLead + parts * reapGap(dire) - spellAge) / .5f, 0, 1);
        const float tipX = a + v.dir * (tall ? 46 : 130), tipY = tall ? b - 184 : b - 12, size = 40 + 60 * u;
        sprite(Glow, tipX - size / 2, tipY - size / 2, size, size, 0, ghost, u);
        for (int j = 0; j < 7; ++j)
            ghostFire(tall ? a + v.dir * 52.f : a + v.dir * (55 + j * 12), tall ? tipY + 24 + j * 14 : tipY + 6, 18, 34 * u, j);
        sprite(Glint, tipX - 17, tipY - 17, 34, 34, world * 4, paleGhost, u);
    }
    if (casting && spell == GraveHands)
    {
        const float hx = a - v.dir * 22, hy = b - 92;
        sprite(Glow, hx - 34, hy - 34, 68, 68, 0, ghost);
        ghostFire(hx, hy + 12, 22, 40, 1);
    }
    if (v.stun > 0)
        dizzy(a + v.dir * 4, b - 116);
}
// The scenes at the end of both of his lives.
inline void Run::fallenKing(const Enemy &v, float a, float b)
{
    const bool bones = undead;
    const float t = passing > 0 ? passing : rebirth;
    int pose = oni::Dazed + int(world * 4) % 2;
    if (!bones && t > .75f)
        pose = oni::Squat;
    if (rebirth > risesAt)
        pose = t < risesAt + .25f ? int(oni::Squat) : oni::Raise + int(world * 14) % 2;
    const auto &f = oni::frames[pose];
    const auto draw = [&](float dx, float dy, int color, float alpha, int sheet, float grow = 0) {
        const float w = f.art.w * .5f, h = f.art.h * .5f + grow;
        sprite(f.art, v.dir < 0 ? a + dx + f.x * .5f : a + dx - f.x * .5f - w, b + dy + f.y * .5f - grow, v.dir < 0 ? w : -w, h, 0, color, alpha, sheet);
    };
    if (passing > 0)
    {
        const float left = 1 - bound((t - .5f) / 1.4f, 0, 1), jar = rounded(2 * sine(world * 80) * left);
        sprite(Glow, a - 110, b - 158, 220, 220, 0, ghost, left);
        for (int j = 0; j < 11 && left > 0; ++j)
            ghostFire(a + (j - 5) * 12, b + 3, 38, 60 + 90 * (1 - left) + j * 17 % 30, j, .9f * low(1, left * 2), (j - 5) * .05f);
        draw(jar, 0, 0xffffff, bound(left * 1.6f - .6f, 0, 1), undeadSheet);
        draw(-jar, 0, ghost, left * .8f, undeadSheet, 60 * (1 - left) * (1 - left));
        // The souls he had taken leave him.
        for (int j = 0; j < 14; ++j)
        {
            const float u = (t - .35f - j * .1f) / 1.3f;
            if (u <= 0 || u >= 1)
                continue;
            const float sx = a + sine(j * 2.4f + u * 3) * (20 + 90 * u), sy = b - 50 - 280 * u * u;
            sprite(Glow, sx - 18, sy - 18, 36, 36, 0, ghost, 1 - u);
            sprite(frameOf(SoulArt, (int(world * 12) + j) % 4, soulStep), sx - 23, sy - 15, 46, 30, -1.2f, 0xffffff, low(1, (1 - u) * 2), hauntSheet);
        }
        const float u = t / .5f, size = 60 + 560 * u;
        if (u < 1)
            sprite(GhostRing, a - size / 2, b - 60 - size / 2, size, size, 0, 0xffffff, 1 - u, hauntSheet);
        return;
    }
    if (!bones)
    {
        // The life goes out of him, and then something else comes in.
        const float dim = bound((t - .3f) / 1.1f, 0, 1), fill = bound((t - wispsAt - .5f) / (risesAt - wispsAt - .5f), 0, 1);
        const float jar = t < .6f ? rounded(3 * sine(world * 85) * (1 - t / .6f)) : rounded(2 * fill * sine(world * 90));
        sprite(Glow, a - 110, b - 158, 220, 220, 0, fill > 0 ? ghost : scarlet, fill > 0 ? fill : 1 - dim);
        for (int j = 0; j < 11 && fill > 0; ++j)
            ghostFire(a + (j - 5) * 12, b + 4, 36, (30 + j * 17 % 30) * (.3f + fill), j, .8f * fill, (j - 5) * .05f);
        const auto fade = [&](int from, int to) { return int(from + (to - from) * dim); };
        draw(jar, 0, fade(255, 74) << 16 | fade(255, 64) << 8 | fade(255, 104), 1, bossSheet);
        if (fill > 0)
            draw(-jar, 0, ghost, .45f * fill * (.7f + .3f * sine(world * 23)), undeadSheet);
        return;
    }
    const float since = t - risesAt, rise = bound(since / .5f, 0, 1);
    sprite(Glow, a - 110, b - 158, 220, 220, 0, ghost);
    for (int j = 0; j < 13; ++j)
        ghostFire(a + (j - 6) * 12, b + 4, 40, 70 + 60 * (1 - rise) + j * 17 % 34, j, .75f, (j - 6) * .05f);
    draw(rounded(2 * sine(world * 90)), 0, 0xffffff, 1, undeadSheet);
    draw(0, 0, paleGhost, high(0, 1 - since / .35f), undeadSheet);
    for (int i = 0; i < 2; ++i)
    {
        const float ex = a - v.dir * (((i ? -9 : -30.5f) + gazes[pose].x) * .5f), ey = b + ((i ? -181 : -178) + gazes[pose].y) * .5f;
        sprite(Glow, ex - 20, ey - 20, 40, 40, 0, ghost);
    }
}
// What his spells have set loose, and what warns of it.
inline void Run::hauntFront(float offset)
{
    if (stage != EclipseShrine || (!undead && rebirth <= 0))
        return;
    const Enemy &v = enemies[0];
    const float ground = plats[0].y, a = rounded(v.x - offset), px = rounded(x - offset), py = rounded(y);
    if (rebirth > wispsAt && rebirth < risesAt + .5f)
    {
        // Ghosts come out of the ground all over the arena and wind into him.
        for (int j = 0; j < 26; ++j)
        {
            const float u = (rebirth - wispsAt - j * .045f) / .85f;
            if (u <= 0 || u >= 1 || rebirth > risesAt)
                continue;
            const float from = float(j * 197 % 640), turn = u * 5 + j, near = (1 - u) * (1 - u);
            const float sx = a + (from - a) * near + cosine(turn) * 46 * (1 - u) * u * 4, sy = ground - 60 + 60 * near - 150 * u * (1 - u) + sine(turn) * 26 * u * (1 - u) * 4;
            sprite(Glow, sx - 20, sy - 20, 40, 40, 0, ghost, .9f);
            if (j % 2)
                sprite(frameOf(SoulArt, (int(world * 12) + j) % 4, soulStep), sx - 23, sy - 15, from < a ? 46.f : -46.f, 30, 0, 0xffffff, low(1, u * 5), hauntSheet);
            else
                ghostFire(sx, sy + 8, 14, 26, j);
        }
        const float since = rebirth - risesAt;
        if (since > 0)
        {
            const float w = 130 * (1 - since / .5f), u = since / .5f, size = 60 + 620 * u;
            sprite(frameOf(PillarArt, int(world * 20) % 4, pillarStep), a - w / 2, -14, w, ground + 18, 0, 0xffffff, low(1, (1 - u) * 2), hauntSheet);
            for (int j = 0; j < 3; ++j)
                sprite(Glow, a - 90, ground - 150 - j * 90, 180, 180, 0, ghost, 1 - u);
            sprite(GhostRing, a - size / 2, ground - 60 - size / 2, size, size, 0, 0xffffff, 1 - u, hauntSheet);
        }
    }
    if (!undead || rebirth > 0)
        return;
    for (const auto &q : graves)
    {
        const float gx = rounded(q.x - offset);
        if (q.ttl > 0)
        {
            // The ground glows and cracks open, faster and faster.
            const float u = 1 - q.ttl / graveLead, w = 16 + 24 * u, beat = .65f + .35f * sine(world * (18 + 30 * u));
            sprite(Glow, gx - 34, q.y - 24, 68, 40, 0, ghost, .5f + .5f * u);
            box(gx - w / 2 - 1, q.y - 3, w + 2, 5, navy);
            box(gx - w / 2, q.y - 2, w, 3, u > .7f ? paleGhost : ghost, beat);
            for (int j = -1; j <= 1; ++j)
                ghostFire(gx + j * 10, q.y, 12, (8 + 22 * u) * (j ? .7f : 1), j + 3, .9f);
            for (int j = 0; j < 4; ++j)
                box(gx + sine(j * 2.1f + world * 3) * 14, q.y - 6 - float(int(world * 70 + j * 13) % 44), 2, 2, ghost, u);
        }
        else if (q.ttl > -graveHold - graveSink)
        {
            const float out = bound(-q.ttl / .06f, 0, 1), sink = bound((-q.ttl - graveHold) / graveSink, 0, 1);
            const float h = (graveTall + 10) * out * (1 - sink * sink), full = GraveHand.h * .46f;
            Tile hand = frameOf(GraveHand, -q.ttl < .09f ? 0 : -q.ttl < .17f ? 1 : 2, graveStep);
            hand.h = int(hand.h * bound(h / full, .02f, 1));
            sprite(Glow, gx - 40, q.y - 66, 80, 80, 0, ghost, 1 - sink);
            sprite(hand, gx - 25, q.y + 2 - h, q.x < x ? 50.f : -50.f, h, 0, 0xffffff, 1, hauntSheet);
            for (int j = -2; j <= 2; ++j)
                ghostFire(gx + j * 8, q.y + 2, 14, (34 - mag(float(j)) * 7) * (1 - sink), j + 5, .85f);
        }
    }
    for (const auto &q : scythes)
    {
        if (!q.live)
            continue;
        const float sx = q.x - offset;
        const int i = int(world * 20) % 3;
        for (int j = 2; j >= 0; --j)
        {
            const float back = sx - q.dir * j * 22.f, alpha = j ? .36f - .1f * j : 1;
            if (q.tall)
                sprite(frameOf(HighWave, (i + j) % 3, highStep), q.dir > 0 ? back - 50 : back - 10, ground - tallTop - 6, q.dir * 60.f, tallTop - tallFrom + 8, 0, 0xffffff,
                       alpha, hauntSheet);
            else
                sprite(frameOf(LowWave, (i + j) % 3, lowStep), q.dir > 0 ? back - 74 : back - 11, ground - 38, q.dir * 85.f, 40, 0, 0xffffff, alpha, hauntSheet);
        }
        sprite(Glow, sx - 45, q.tall ? ground - 140 : ground - 55, 90, q.tall ? 110 : 80, 0, ghost);
    }
    for (int i = 0; i < 10; ++i)
    {
        const auto &q = souls[i];
        if (q.ttl <= 0)
            continue;
        const float sx = q.x - offset, grow = q.wait > 0 ? low(1, (soulLead + i * soulGap - q.wait) * 2.5f) : 1, fade = low(1, q.ttl * 3);
        const int side = q.wait > 0 ? sign(x - q.x) : sign(q.vx);
        sprite(Glow, sx - 25, q.y - 25, 50, 50, 0, ghost, grow * fade);
        sprite(frameOf(SoulArt, (int(world * 12) + i) % 4, soulStep), sx - 28 * grow - side * 12, q.y - 18 * grow, side * 56 * grow, 36 * grow,
               q.wait > 0 ? 0.f : bound(angle(q.vy, mag(q.vx)), -.9f, .9f), 0xffffff, fade, hauntSheet);
    }
    const bool giant = v.attack > 0 && spell == GiantDead && roar <= 0;
    const float t = spellAge;
    if (giant)
    {
        for (int i = 0; i < slams; ++i)
        {
            const float u = (t - giantRise - i * slamGap) / slamLead;
            if (i != parts || u < 0 || u > 1.55f)
                continue;
            const float sx = rounded(slamX - offset);
            if (u < 1)
            {
                // Its shadow grows where the hand will fall.
                const float w = slamHalf * 2 * (.45f + .55f * low(1, u * 1.6f)), beat = .6f + .4f * sine(world * (16 + 24 * u));
                box(sx - w / 2, 0, w, ground, ghost, .07f + .09f * u);
                sprite(Glow, sx - w * .7f, ground - 30, w * 1.4f, 52, 0, ghost);
                box(sx - w / 2 - 1, ground - 4, w + 2, 6, navy);
                box(sx - w / 2, ground - 3, w, 4, u > .75f ? paleGhost : ghost, beat);
                for (int side = -1; side <= 1; side += 2)
                    box(sx + side * w / 2 - 1, ground - 26, 2, 26, ghost, beat);
            }
            const float fall = bound((u - .82f) / .18f, 0, 1), lift = bound((u - 1.25f) / .3f, 0, 1);
            const float tips = ground + 4 - 330 * (1 - fall * fall) - 330 * lift * lift - (u < .82f ? 20 * sine(u * 9) : 0);
            if (tips > 0)
                sprite(GiantHand, sx - 172, tips - 172 - 75, 344, 150, -pi / 2, 0xffffff, 1, hauntSheet);
            if (u >= 1)
                for (int j = -5; j <= 5; ++j)
                    ghostFire(sx + j * 11, ground + 3, 24, (56 - mag(float(j)) * 7) * (1 - lift), j + 6, .9f);
        }
        if (t > breathAt && t < floodAt)
        {
            const float u = (t - breathAt) / (floodAt - breathAt), beat = .6f + .4f * sine(world * (12 + 20 * u));
            box(0, ground - floodTop, 640, floodTop, ghost, (.06f + .12f * u) * beat);
            box(0, ground - 3, 640, 4, u > .75f ? paleGhost : ghost, beat);
            for (int j = 0; j < 27; ++j)
                ghostFire(j * 25.f, ground + 3, 18, 8 + 18 * u, j, .8f);
            // Arrows point up at the ledges.
            for (int i = 1; i < 3; ++i)
            {
                const float lx = plats[i].x + plats[i].w / 2 - offset, ly = plats[i].y;
                box(plats[i].x - offset, ly, plats[i].w, 3, cyan, beat);
                for (int j = 0; j < 2; ++j)
                    for (int side = -1; side <= 1; side += 2)
                        sprite(White, lx + side * 6 - 9, ly + 46 + j * 13 - 6 * beat, 18, 4, side * .7f, cyan, beat);
            }
        }
        if (t > floodAt && t < floodAt + floodTime + .25f)
        {
            const float reach = (t - floodAt) * 1500, left = 1 - bound((t - floodAt - floodTime) / .25f, 0, 1);
            for (int j = 0; j < 46; ++j)
            {
                const float fx = j * 14.3f, far = mag(fx - 320);
                if (far < reach)
                    ghostFire(fx, ground + 5, 42, (62 + j * 23 % 30 + 8 * sine(world * 9 + j)) * left, j, .95f);
            }
            for (int j = 0; j < 7; ++j)
                sprite(Glow, j * 100 - 70.f, ground - 90, 180, 130, 0, ghost, left);
        }
    }
    if (mode != Running || roar > 0 || daze > 0)
        return;
    const float lx = bound(px, 80, 560);
    if (giant && t > breathAt && t < floodAt + .3f && y > 200)
        label("GET UP HIGH!", lx, py - 74, 2, int(time * 8) % 2 ? paleGhost : ghost);
    else if (v.attack > 0 && spell == Reaping && parts < (dire ? 5 : 3) && t > reapLead + parts * reapGap(dire) - .5f)
        label(tall ? "CROUCH!" : "JUMP!", lx, py - 74, 2, tall ? paleGhost : amber);
}
// His eyes in the dark, and his new name.
inline void Run::deadTitle()
{
    const float t = rebirth;
    const auto ease = [](float u) { u = bound(u, 0, 1); return u * u * (3 - 2 * u); };
    constexpr int night = 0x010806;
    if (t < skullAt)
        box(0, 0, 640, 360, night, ease((t - darkenAt) / (skullAt - darkenAt - .05f)));
    else if (t < deadCardAt)
    {
        const float u = t - skullAt, grow = 1 + u * .06f, w = 640 * grow, h = 180 * grow, left = 320 - w / 2, top = 180 - h / 2, lit = t - burnAt;
        box(0, 0, 640, 360, night);
        sprite(SkullArt, left, top, w, h, 0, 0xffffff, low(1, u * 6) * (lit > 0 ? 1.f : .55f), rebornSheet);
        if (lit > 0)
        {
            const float spark = high(0, 1 - lit / .3f), glow = low(1, lit * 12);
            box(0, top, 640, h, 0x2aff70, .5f * spark * spark);
            for (int i = 0; i < 34; ++i)
            {
                const float turn = i * 2.4f + int(lit * 15) * .7f, reach = 250 + i * 37 % 90, len = 50 + i * 29 % 70;
                const float cx = 320 + cosine(turn) * reach, cy = 180 + sine(turn) * reach * .5f;
                if (mag(cy - 180) < h / 2 - 12)
                    sprite(White, cx - len / 2, cy - .5f, len, 1, angle(sine(turn) * .5f, cosine(turn)), ghost, .5f);
            }
            for (int i = 0; i < 2; ++i)
            {
                const float cx = left + deadEyeX[i] * w, cy = top + deadEyeY[i] * h, size = .5f * grow * (i ? 1.08f : .92f) * (1 + .5f * spark);
                const float ew = EyeFireArt.w * size, eh = EyeFireArt.h * size * (1 + .1f * sine(world * 19 + i * 2));
                // The flames lean away from his nose.
                const int side = i ? 1 : -1;
                sprite(EyeFireArt, side > 0 ? cx - fireEyeX * size : cx - ew + fireEyeX * size, cy - eh * fireEyeY / EyeFireArt.h, side * ew, eh, 0, 0xffffff, glow,
                       rebornSheet);
                const float fw = DeadFlareArt.w * .5f * (1 + spark), fh = DeadFlareArt.h * .5f * (.4f + .8f * spark);
                sprite(DeadFlareArt, cx - fw / 2, cy - fh / 2, fw, fh, 0, 0xffffff, spark, rebornSheet);
            }
        }
        box(0, 0, 640, top, night);
        box(0, top + h, 640, 360 - top - h, night);
    }
    else
    {
        const float u = t - deadCardAt, in = high(0, 1 - u / .35f), drift = u * 3;
        float jar = 0;
        for (float at : deadSlamAt)
            if (t > at)
                jar += 7 * high(0, 1 - (t - at) / .22f);
        const float sx = rounded(jar * sine(u * 97)), sy = rounded(jar * .7f * sine(u * 131 + 1));
        sprite(DeadSkyArt, -18 + drift + sx * .5f, -10 + sy * .5f, 676, 380, 0, 0xffffff, 1, rebornSheet);
        for (int i = 0; i < 34; ++i)
        {
            const float a = float(i * 197 % 640), b = 380 - float(int(i * 83 + u * (30 + i % 5 * 14)) % 400);
            if (i % 4)
                box(a + sine(u * 2 + i) * 5, b, i % 3 ? 1.f : 2.f, i % 3 ? 1.f : 2.f, i % 2 ? paleGhost : ghost, .8f);
            else
                ghostFire(a + sine(u * 2 + i) * 9, b, 12, 24, i, .7f);
        }
        const float kx = 11 - drift + 60 * in * in * in + sx, ky = 7.5f + sy;
        for (int j = 0; j < 15; ++j)
            ghostFire(kx + 250 + j * 24, 372, 90, 120 + j * 37 % 70, j, .55f);
        sprite(DeadKingArt, kx, ky, DeadKingArt.w * .5f, DeadKingArt.h * .5f, 0, 0xffffff, 1, rebornSheet);
        for (int i = 0; i < 2; ++i)
        {
            const float ex = kx + (i ? 397 : 367.5f), ey = ky + (i ? 85.4f : 89.3f), size = 34 + 7 * sine(u * 11 + i);
            sprite(Glow, ex - size / 2, ey - size / 2, size, size, 0, ghost);
            ghostFire(ex + 5, ey + 3, 13, 34, i + 2, .9f, .35f);
        }
        struct Part { Tile art; float x, y; };
        constexpr Part parts[] = {{KanjiFuArt, 26, 14}, {KanjiShiArt, 26, 107}, {KanjiOArt, 26, 201}, {DeadNameArt, 22, 303}};
        for (int i = 0; i < 4; ++i)
        {
            const float age = t - deadSlamAt[i] + .09f;
            if (age <= 0)
                continue;
            const float fly = high(0, 1 - age / .09f), size = .5f * (1 + 1.6f * fly * fly);
            const Tile art = parts[i].art;
            sprite(art, parts[i].x + art.w * (.25f - size / 2) + sx, parts[i].y + art.h * (.25f - size / 2) + sy, art.w * size, art.h * size, 0, 0xffffff,
                   1 - .5f * fly, rebornSheet);
        }
        const float flash = high(high(0, .9f - u * 5), t > deadSlamAt[3] ? .35f - (t - deadSlamAt[3]) * 2.5f : 0);
        box(0, 0, 640, 360, 0xe8fff0, flash);
        box(0, 0, 640, 360, 0xe8fff0, ease((t - rebirthEnd + .1f) / .1f));
    }
}
} // namespace blast
