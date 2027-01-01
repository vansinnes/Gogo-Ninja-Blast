#pragma once
#include "Sprites.h"
namespace blast
{
#ifdef __wasm__
extern "C" float sinf(float), cosf(float), atan2f(float, float);
inline float sine(float v)
{
    return sinf(v);
}
inline float cosine(float v)
{
    return cosf(v);
}
inline float angle(float y, float x)
{
    return atan2f(y, x);
}
#else
inline float sine(float v)
{
    return std::sin(v);
}
inline float cosine(float v)
{
    return std::cos(v);
}
inline float angle(float y, float x)
{
    return std::atan2(y, x);
}
#endif
constexpr int bossLife = 42;
constexpr float pi = 3.14159265f, dt = 1.f / 120;
inline float mag(float x)
{
    return x < 0 ? -x : x;
}
inline float low(float a, float b)
{
    return a < b ? a : b;
}
inline float high(float a, float b)
{
    return a > b ? a : b;
}
inline float bound(float x, float a, float b)
{
    return low(b, high(a, x));
}
inline int sign(float x)
{
    return x < 0 ? -1 : 1;
}
inline int rounded(float x)
{
    return int(x + 4096.5f) - 4096;
}
enum Key
{
    Left = 1,
    Right = 2,
    Jump = 4,
    Cut = 8,
    Dodge = 16,
    Confirm = 32,
    Back = 64,
    Mute = 128,
    Help = 256,
    Restart = 512,
    Full = 1024,
    Up = 2048,
    Down = 4096
};
enum Mode
{
    Title,
    Instructions,
    Running,
    Paused,
    Dead,
    Cleared,
    Won
};
enum Cue
{
    Leap,
    Swipe,
    Dash,
    Clash,
    Hurt,
    Collect,
    Checkpoint,
    EnemyShot,
    Warning,
    Clear,
    Death,
    Menu,
    Count
};
enum Kind
{
    Patrol = 1,
    Thrower,
    Flyer,
    Demon
};
enum Stage
{
    Roofs,
    MoonGate,
    JadeFalls,
    EmberKeep,
    EclipseShrine
};
struct Strip
{
    int gap, y, width, enemy, extra = 0;
};
// Extra 1 = spikes, 2 = checkpoint, 3 = floating ledge, 4 = spikes + flier,
// 5 = stone stairs from the previous height to y, 6 = pond pedestal. Stairs are joined with gap 0.
inline constexpr Strip City[] = {
    {0, 268, 290, 1},     {85, 224, 142, 2},     {89, 270, 120, 1},     {92, 211, 91, 3, 3},
    {102, 173, 165, 1},   {123, 235, 194, 2, 1}, {105, 284, 140, 1},    {131, 230, 127, 0, 2},
    {86, 176, 112, 2},    {128, 239, 94, 3, 3},  {105, 281, 210, 1, 1}, {155, 202, 114, 2},
    {146, 168, 96, 3, 3}, {126, 247, 146, 1},    {104, 201, 133, 2},    {140, 264, 277, 1}};
inline constexpr Strip Temple[] = {
    {0, 250, 420, 1},     {0, 274, 48, 0, 5},   {0, 274, 372, 2},     {104, 240, 72, 0, 6},
    {96, 214, 72, 0, 6},  {104, 246, 340, 1},   {0, 198, 96, 0, 5},   {0, 198, 250, 2},
    {118, 158, 84, 3, 3}, {104, 124, 84, 0, 3}, {128, 186, 264, 1},   {0, 234, 96, 0, 5},
    {0, 234, 250, 0, 2},  {110, 262, 72, 0, 6}, {100, 226, 72, 3, 6}, {108, 256, 320, 1, 1},
    {0, 208, 96, 0, 5},   {0, 208, 210, 2},     {120, 168, 84, 3, 3}, {112, 200, 84, 0, 3},
    {116, 286, 220, 2},   {0, 262, 48, 0, 5},   {0, 262, 470, 1}};
inline constexpr Strip Falls[] = {{0, 261, 218, 1},      {113, 188, 109, 3, 3}, {151, 247, 191, 2, 1},
                                  {134, 166, 107, 1},    {149, 216, 84, 3, 3},  {128, 278, 132, 2},
                                  {113, 198, 92, 1, 3},  {275, 161, 120, 0, 2}, {152, 242, 196, 2, 4},
                                  {165, 192, 87, 1, 3},  {182, 253, 110, 2},    {129, 169, 94, 3, 3},
                                  {153, 218, 195, 1, 1}, {125, 275, 116, 2},    {162, 207, 90, 3, 3},
                                  {285, 168, 105, 1},    {126, 255, 194, 2, 4}, {142, 191, 260, 1}};
inline constexpr Strip Keep[] = {
    {0, 266, 205, 1},      {148, 182, 93, 2},    {178, 233, 82, 3, 3},  {133, 159, 94, 1},
    {168, 250, 195, 2, 4}, {168, 199, 76, 1, 3}, {325, 269, 116, 2},    {147, 177, 89, 3, 3},
    {158, 221, 122, 0, 2}, {178, 160, 91, 2},    {239, 254, 182, 1, 4}, {169, 174, 76, 3, 3},
    {186, 232, 92, 2},     {161, 166, 75, 1, 3}, {162, 278, 195, 2, 4}, {186, 193, 98, 0, 2},
    {290, 151, 87, 2, 3},  {317, 235, 79, 3, 3}, {147, 151, 88, 1},     {199, 264, 191, 2, 4},
    {224, 172, 78, 3, 3},  {324, 227, 260, 1}};
inline constexpr const char *names[] = {"MOONLIT ROOFS", "MOON GATE TEMPLE", "JADE FALLS", "EMBER KEEP",
                                        "ECLIPSE SHRINE"};
struct Platform
{
    float x, y, w;
    int type;
    float origin = 0, timer = 0;
    // Walkable height at px. Stairs climb from origin to y, everything else is level.
    float top(float px) const
    {
        return type == 5 ? origin + (y - origin) * bound((px - x) / w, 0, 1) : y;
    }
};
struct Enemy
{
    int kind, hp, platform;
    float x, y, base, clock;
    int dir = -1, lastHit = -1;
    float flash = 0, attack = 0, target = 0, vault = 0, launch = 0;
    int pattern = 0;
};
struct Shot
{
    float x, y, vx, vy, ttl;
};
struct Mote
{
    float x, y, vx, vy, ttl;
    int color;
};
struct Jewel
{
    float x, y;
    bool taken;
};
struct Quad
{
    float x, y, w, h, rotation, alpha;
    int tx, ty, tw, th, color, sheet;
};
struct Run
{
    Mode mode = Title, prev = Title;
    int stage = 0, choice = 0, sounds = 0, held = 0, pressed = 0, queued = 0;
    bool muted = false, fullscreen = false;
    float mx = 320, my = 180, lastMx = -1, lastMy = -1, acc = 0, time = 0, world = 0, elapsed = 0;
    Platform plats[32];
    Enemy enemies[48];
    Shot shots[100]{};
    Mote sparks[180]{};
    Jewel gems[90];
    int np = 0, ne = 0, ng = 0, shotId = 0, sparkId = 0, seed = 123;
    int hp = 5, score = 0, stash = 0, deaths = 0, kills = 0, save = 0, saveKills = 0, saveStash = 0,
        saveScore = 0;
    float x = 0, y = 0, vx = 0, vy = 0, cam = 0, end = 0, aim = 0, swingAim = 0;
    float coy = 0, buffer = 0, swordBuffer = 0, dashBuffer = 0, slash = 0, lock = 0, dash = 0, cool = 0,
          iframe = 0, stun = 0, shake = 0, stop = 0, banner = 0, delay = 0;
    int floorId = -1, face = 1, swings = 0, dashDir = 1, air = 1;
    bool airDash = true, clickBlocked = false;
    Quad list[2400];
    int count = 0;
    float random()
    {
        seed = int((unsigned(seed) * 1664525u + 1013904223u) & 0x7fffffffu);
        return float(seed % 4096) / 4096;
    }
    void sound(int s)
    {
        if (!muted)
            sounds |= 1 << s;
    }
    void burst(float a, float b, int n, int color, float speed = 120)
    {
        while (n--)
        {
            float t = random() * pi * 2, v = (.3f + random()) * speed;
            sparks[sparkId++ % 180] = {a, b, cosine(t) * v, sine(t) * v - 40, .15f + random() * .23f, color};
        }
    }
    void enemy(int kind, int i, float pos)
    {
        auto q = plats[i];
        float a = q.x + pos * q.w, b = q.y - (kind == Flyer ? 76 : 0);
        enemies[ne++] = {kind,
                         kind == Demon ? bossLife : (kind == Patrol ? 2 : 1),
                         i,
                         a,
                         b,
                         b,
                         kind == Demon ? 1.7f : .8f};
    }
    // The temple shares the roofs' tuning, so the later stages keep their original difficulty.
    int tier() const
    {
        return stage > MoonGate ? stage - 1 : 0;
    }
    void load(int num, bool retry = false)
    {
        if (!retry)
        {
            save = 0;
            saveKills = kills;
            saveStash = stash;
            saveScore = score;
        }
        stage = num;
        mode = Running;
        np = ne = ng = 0;
        world = cam = acc = 0;
        kills = saveKills;
        stash = saveStash;
        score = saveScore;
        for (auto &q : shots)
            q.ttl = 0;
        for (auto &q : sparks)
            q.ttl = 0;
        if (stage == EclipseShrine)
        {
            plats[np++] = {0, 289, 640, 0};
            plats[np++] = {60, 195, 108, 3};
            plats[np++] = {472, 195, 108, 3};
            enemy(Demon, 0, .78f);
            end = 640;
        }
        else
        {
            constexpr const Strip *maps[] = {City, Temple, Falls, Keep};
            constexpr int lengths[] = {
                int(sizeof City / sizeof(Strip)), int(sizeof Temple / sizeof(Strip)),
                int(sizeof Falls / sizeof(Strip)), int(sizeof Keep / sizeof(Strip))};
            const Strip *seq = maps[stage];
            int n = lengths[stage];
            end = 0;
            for (int i = 0; i < n; ++i)
            {
                Strip v = seq[i];
                end += v.gap;
                plats[np++] = {end, float(v.y), float(v.width), v.extra,
                               float(v.extra == 5 ? seq[i - 1].y : v.y)};
                if (i >= save)
                {
                    if (v.enemy)
                        enemy(v.enemy, i, i == 0 ? .79f : i == n - 1 ? .37f : .68f);
                    if (v.extra == 4)
                        enemy(Flyer, i, .24f);
                    if (v.extra == 5)
                    {
                        for (int k = 1; k <= 3; ++k)
                        {
                            float gx = end + v.width * k * .25f;
                            gems[ng++] = {gx, plats[i].top(gx) - 32, false};
                        }
                    }
                    else if (i > save && v.gap)
                    {
                        float top = low(plats[i - 1].y, float(v.y));
                        for (int k = 1; k <= 3; ++k)
                            gems[ng++] = {end - v.gap * k * .25f, top - (k == 2 ? 54 : 39.f), false};
                    }
                }
                end += v.width;
            }
        }
        auto q = plats[save];
        x = q.x + (save ? 40 : 76);
        y = q.y;
        floorId = save;
        cam = bound(x - 185, 0, end - 640);
        air = face = 1;
        airDash = true;
        hp = 5;
        vx = vy = coy = buffer = swordBuffer = dashBuffer = slash = lock = dash = cool = iframe = stun =
            shake = stop = delay = 0;
        banner = 1.65f;
        aim = swingAim = 0;
        clickBlocked = (held & Cut) != 0;
    }
    void start()
    {
        deaths = kills = score = stash = 0;
        elapsed = 0;
        load(0);
        sound(Menu);
    }
    bool inside(float a, float b, float w, float h) const
    {
        return mx >= a && mx < a + w && my >= b && my < b + h;
    }
    void menu()
    {
        bool click = (pressed & Cut) != 0, ok = (pressed & Confirm) != 0;
        if ((pressed & Mute) || (click && inside(564, 10, 29, 25)))
        {
            muted = !muted;
            sound(Menu);
            if (click)
            {
                pressed &= ~Cut;
                clickBlocked = true;
            }
            return;
        }
        if ((pressed & Full) || (click && inside(599, 10, 29, 25)))
        {
            fullscreen = true;
            if (click)
            {
                pressed &= ~Cut;
                clickBlocked = true;
            }
            return;
        }
        if (mode == Title)
        {
            bool first = inside(76, 218, 181, 32), second = inside(76, 255, 181, 32);
            if ((mx != lastMx || my != lastMy) && (first || second))
                choice = second;
            if (pressed & (Up | Down | Left | Right))
            {
                choice ^= 1;
                sound(Menu);
                return;
            }
            if ((pressed & Help) || (ok && choice) || (click && second))
            {
                prev = Title;
                mode = Instructions;
                sound(Menu);
            }
            else if (ok || (pressed & Jump) || (click && first))
                start();
        }
        else if (mode == Instructions)
        {
            if (click || ok || (pressed & (Help | Back | Jump)))
            {
                mode = prev;
                sound(Menu);
                clickBlocked = click;
            }
        }
        else if (mode == Running)
        {
            if (pressed & Back)
            {
                mode = Paused;
                sound(Menu);
            }
            else if (pressed & Help)
            {
                prev = Paused;
                mode = Instructions;
            }
        }
        else if (mode == Paused)
        {
            if ((pressed & (Back | Confirm | Jump)) || (click && inside(230, 151, 180, 31)))
            {
                mode = Running;
                clickBlocked = click;
                sound(Menu);
            }
            else if ((pressed & Help) || (click && inside(230, 187, 180, 31)))
            {
                prev = Paused;
                mode = Instructions;
            }
            else if ((pressed & Restart) || (click && inside(230, 223, 180, 31)))
            {
                mode = Title;
                choice = 0;
            }
        }
        else if (delay <= 0 && (ok || (pressed & (Jump | Restart)) || (click && inside(230, 213, 180, 32))))
        {
            if (mode == Dead)
                load(stage, true);
            else if (mode == Cleared)
                load(stage + 1);
            else
            {
                mode = Title;
                choice = 0;
            }
            sound(Menu);
        }
        lastMx = mx;
        lastMy = my;
    }
    void fail()
    {
        if (mode != Running)
            return;
        mode = Dead;
        deaths++;
        delay = .27f;
        sound(Death);
    }
    void hurt(float from)
    {
        if (iframe > 0 || dash > 0 || mode != Running)
            return;
        --hp;
        iframe = 1.15f;
        stun = .095f;
        shake = 5;
        vx = sign(x - from) * 95.f;
        vy = -142;
        floorId = -1;
        burst(x, y - 20, 14, 0xff3a46);
        sound(Hurt);
        if (hp <= 0)
            fail();
    }
    void fire(float a, float b, float theta, float speed)
    {
        shots[shotId++ % 100] = {a, b, cosine(theta) * speed, sine(theta) * speed, 4.f};
        sound(EnemyShot);
    }
    bool cone(float dx, float dy, float reach)
    {
        float distance = dx * dx + dy * dy, dot = dx * cosine(swingAim) + dy * sine(swingAim);
        return slash > 0 && distance < reach * reach &&
               (distance < 350 || (dot > 0 && dot * dot > distance * .126f));
    }
    void boss(Enemy &b)
    {
        bool rage = b.hp <= bossLife / 2;
        if (b.vault > 0)
        {
            b.vault = high(0, b.vault - dt);
            float u = 1 - b.vault / .78f;
            b.x = b.launch + (b.target - b.launch) * u;
            b.y = b.base - 156 * 4 * u * (1 - u);
            b.dir = sign(x - b.x);
            if (mag(x - b.x) < 32 && mag(y - b.y) < 53)
                hurt(b.x);
            return;
        }
        if (b.attack > 0)
        {
            b.attack -= dt;
            if (b.pattern % 3 == 1)
            {
                b.x = bound(b.x + b.dir * dt * (rage ? 710 : 580), 40, 600);
                if (b.x <= 40 || b.x >= 600)
                    b.attack = 0;
                if (mag(x - b.x) < 52 && y > 224)
                    hurt(b.x);
            }
            else if (b.pattern % 3 == 2)
            {
                for (int k = -2; k <= 2; ++k)
                    if (mag(x - b.target - k * 136) < 23)
                        hurt(b.target + k * 136);
            }
            if (b.attack <= 0)
            {
                b.clock = rage ? 1.05f : 1.43f;
                if (b.pattern % 3 != 1)
                {
                    b.vault = .78f;
                    b.launch = b.x;
                    b.target = x > 320 ? 105.f : 535.f;
                    burst(b.x, b.y - 10, 23, 0xee55ba);
                    sound(Dash);
                }
                b.pattern++;
            }
            return;
        }
        b.dir = sign(x - b.x);
        b.clock -= dt;
        if (b.clock > .6f)
        {
            b.target = x;
            if (mag(x - b.x) > 96)
                b.x += b.dir * dt * (rage ? 100 : 67);
            if (b.clock - dt <= .6f)
                sound(Warning);
        }
        if (b.clock <= 0)
        {
            int type = b.pattern % 3;
            if (type == 0)
            {
                int n = rage ? 4 : 2;
                for (int i = -n; i <= n; ++i)
                    fire(b.x, b.y - 46, angle(y - 22 - (b.y - 46), x - b.x) + i * .245f, rage ? 218 : 178);
                b.attack = .15f;
            }
            else if (type == 1)
                b.attack = 1.03f;
            else
            {
                b.attack = .26f;
                shake = 4;
                sound(Clash);
            }
        }
    }
    void foes()
    {
        for (int i = 0; i < ne; ++i)
        {
            auto &b = enemies[i];
            if (!b.hp || (b.kind != Demon && mag(b.x - x) > 490))
                continue;
            float dx = b.x - x, dy = b.y - y, cy = b.y - (b.kind == Demon ? 44 : b.kind == Flyer ? 15 : 21);
            b.flash -= dt;
            if (b.lastHit != swings && cone(dx, cy - y + 22, b.kind == Demon ? 100 : 83))
            {
                b.lastHit = swings;
                b.hp--;
                b.flash = .115f;
                shake = 2;
                stop = .033f;
                sound(Clash);
                burst(b.x, cy, 10, 0xffec94, 156);
                score += 40;
                if (sine(swingAim) > .59f && floorId < 0)
                {
                    vy = -290;
                    air = 1;
                }
                if (!b.hp)
                {
                    burst(b.x, cy, 28, 0xff4162, 211);
                    kills++;
                    score += 150;
                    if (b.kind == Demon)
                    {
                        mode = Won;
                        delay = .6f;
                        sound(Clear);
                        score += 2500;
                        return;
                    }
                    continue;
                }
            }
            if (b.kind == Demon)
            {
                boss(b);
                if (b.vault <= 0 && mag(x - b.x) < 34 && y > 216)
                    hurt(b.x);
                continue;
            }
            auto q = plats[b.platform];
            b.clock -= dt;
            if (q.timer > .68f && b.kind != Flyer)
                continue;
            if (b.kind == Patrol)
            {
                float a = q.x + 16, z = q.x + q.w - 16;
                if (q.type == 1 || q.type == 4)
                    a = q.x + 85;
                if (b.attack > 0)
                {
                    b.attack -= dt;
                    b.x = bound(b.x + b.dir * dt * 188, a, z);
                    if (mag(dx) < 55 && dx * b.dir < 10 && mag(dy) < 35)
                        hurt(b.x);
                    if (b.attack <= 0)
                        b.clock = .87f;
                }
                else if (mag(dx) < 85 && mag(dy) < 45)
                {
                    b.dir = sign(-dx);
                    b.clock = low(.41f, b.clock);
                    if (b.clock <= 0)
                    {
                        b.attack = .18f;
                        sound(Swipe);
                    }
                }
                else
                {
                    b.clock = high(.41f, b.clock);
                    if (b.x <= a || b.x >= z)
                        b.dir = b.x <= a ? 1 : -1;
                    b.x = bound(b.x + b.dir * (43 + tier() * 10) * dt, a, z);
                }
            }
            else if (b.kind == Thrower)
            {
                b.dir = sign(-dx);
                if (mag(dx) > 350)
                    b.clock = high(.5f, b.clock);
                if (b.clock <= 0 && mag(dx) < 350)
                {
                    float t = angle(dy * -1.f, -dx);
                    fire(b.x, b.y - 22, t, 147 + tier() * 26);
                    if (stage == EmberKeep)
                        fire(b.x, b.y - 22, t + b.dir * .24f, 173);
                    b.clock = 2.1f - tier() * .22f;
                }
            }
            else
            {
                b.y = b.base + sine(world * 4 + i) * 19;
                if (mag(dx) < 210)
                {
                    b.x -= sign(dx) * dt * (58 + tier() * 12);
                    b.base += bound(y - 6 - b.base, -62, 62) * dt;
                }
            }
            if (b.flash <= 0 && mag(dx) < 23 && mag(cy - y + 22) < 28)
                hurt(b.x);
        }
        for (auto &q : shots)
            if (q.ttl > 0)
            {
                q.x += q.vx * dt;
                q.y += q.vy * dt;
                q.ttl -= dt;
                if (cone(q.x - x, q.y - y + 22, 78))
                {
                    q.ttl = 0;
                    score += 25;
                    burst(q.x, q.y, 9, 0x68faff);
                    sound(Clash);
                }
                else if (mag(q.x - x) < 15 && mag(q.y - y + 22) < 20 && dash <= 0)
                {
                    q.ttl = 0;
                    hurt(q.x);
                }
            }
    }
    // The player and grounded enemies inherit a lift's displacement before collision checks.
    void platforms()
    {
        if (stage != JadeFalls && stage != EmberKeep)
            return;
        for (int i = 0; i < np; ++i)
        {
            auto &q = plats[i];
            if (q.type != 3)
                continue;
            float last = q.y;
            if (stage == JadeFalls)
                q.y = q.origin + 26 * sine(world * 2.35f + i * 2);
            else if (floorId == i || q.timer > 0)
            {
                q.timer += dt;
                if (q.timer > .68f)
                {
                    if (floorId == i)
                    {
                        floorId = -1;
                        coy = .085f;
                    }
                    q.y = q.origin + 850 * (q.timer - .68f);
                    if (q.timer > 2.9f)
                    {
                        q.timer = 0;
                        q.y = q.origin;
                    }
                }
            }
            if (floorId == i)
                y += q.y - last;
            for (int j = 0; j < ne; ++j)
                if (enemies[j].platform == i && enemies[j].kind != Flyer)
                    enemies[j].y = q.y;
        }
    }
    void move(int taps)
    {
        int direction = int((held & Right) != 0) - int((held & Left) != 0);
        if (taps & Jump)
            buffer = .115f;
        if (taps & Dodge)
            dashBuffer = .085f;
        if ((taps & Cut) && !clickBlocked)
            swordBuffer = .078f;
        if (floorId >= 0)
            coy = .09f;
        if (stun <= 0 && dash <= 0)
        {
            if (buffer > 0 && (coy > 0 || air))
            {
                if (coy <= 0)
                {
                    air = 0;
                    burst(x, y, 10, 0x8beeff, 90);
                }
                buffer = coy = 0;
                vy = -402;
                floorId = -1;
                sound(Leap);
            }
            if (dashBuffer > 0 && cool <= 0 && (floorId >= 0 || airDash))
            {
                dashBuffer = 0;
                dash = .135f;
                cool = .68f;
                dashDir = direction ? direction : face;
                airDash = false;
                vy = 0;
                iframe = high(iframe, .18f);
                sound(Dash);
            }
            if (!clickBlocked && ((held & Cut) || swordBuffer > 0) && lock <= 0)
            {
                swordBuffer = 0;
                swingAim = aim;
                slash = .146f;
                lock = .218f;
                swings++;
                sound(Swipe);
            }
            if (direction)
                vx = direction * 214.f;
            else
                vx *= floorId >= 0 ? .38f : .77f;
            if (!(held & Jump) && vy < -165)
                vy = -165;
        }
        const float last = y, lastX = x;
        const int lastFloor = floorId;
        if (dash > 0)
        {
            x += dashDir * dt * 625;
            burst(x, y - 18, 1, 0x75edff, 50);
        }
        else
        {
            x += vx * dt;
            vy = low(575, vy + dt * 1050);
            y += vy * dt;
        }
        x = bound(x, 12, end - 12);
        floorId = -1;
        for (int i = 0; i < np; ++i)
        {
            auto q = plats[i];
            if (q.timer > .68f || x < q.x - 6 || x > q.x + q.w + 6)
                continue;
            // Compare with the surface under the previous position so stairs can be climbed at any speed.
            const float top = q.top(x), before = q.top(lastX);
            const bool descending = lastFloor >= 0 && vy >= 0 && (q.type == 5 || plats[lastFloor].type == 5) &&
                                    y < top && top - y < 6;
            const float reach = lastFloor >= 0 && plats[lastFloor].type == 5 ? 4.f : 0.f;
            if (!descending && (last > before + reach || y < top || (vy < 0 && q.type != 5)))
                continue;
            // Where stairs meet a terrace both are in reach. Stand on the higher one.
            if (i + 1 < np && plats[i + 1].x <= q.x + q.w && x >= plats[i + 1].x &&
                plats[i + 1].top(x) <= top)
                continue;
            if (vy > 200)
                burst(x, y, 5, 0xd1e4fe, 62);
            y = top;
            floorId = i;
            vy = 0;
            air = 1;
            airDash = true;
            if (q.type == 2 && i > save)
            {
                save = i;
                saveScore = score;
                saveStash = stash;
                saveKills = kills;
                hp = 5;
                banner = 1.45f;
                sound(Checkpoint);
                burst(x, y - 26, 28, 0x60ffee);
            }
            if ((q.type == 1 || q.type == 4) && x > q.x + 19 && x < q.x + 78)
                hurt(q.x + 48);
            break;
        }
        if (y > 404)
            fail();
        if (stage != EclipseShrine)
        {
            float goal = bound(x - 202, 0, end - 640);
            cam += (goal - cam) * .094f;
            for (int i = 0; i < ng; ++i)
            {
                auto &j = gems[i];
                if (!j.taken && mag(j.x - x) < 21 && mag(j.y - y + 22) < 27)
                {
                    j.taken = true;
                    sound(Collect);
                    score += 50;
                    burst(j.x, j.y, 6, 0xffd24b, 70);
                    if (++stash >= 8)
                    {
                        stash = 0;
                        if (hp < 5)
                            hp++;
                        else
                            score += 200;
                    }
                }
            }
            if (x > end - 90 && floorId == np - 1 && !enemies[ne - 1].hp)
            {
                mode = Cleared;
                delay = .32f;
                sound(Clear);
                score += 500;
            }
        }
    }
    float viewDrop() const
    {
        return high(0, 86 - y) * .84f;
    }
    void update(float seconds, int keys, int taps, float mouseX, float mouseY)
    {
        float frame = bound(seconds, 0, .075f);
        time += frame;
        delay -= frame;
        held = keys;
        pressed = taps;
        mx = mouseX;
        my = mouseY;
        if (!(held & Cut))
            clickBlocked = false;
        Mode before = mode;
        menu();
        if (mode != Running || before != Running)
        {
            queued = 0;
            return;
        }
        queued |= pressed;
        acc += frame;
        elapsed += frame;
        while (acc >= dt && mode == Running)
        {
            acc -= dt;
            if (stop > 0)
            {
                stop -= dt;
                continue;
            }
            world += dt;
            banner -= dt;
            buffer -= dt;
            coy -= dt;
            swordBuffer -= dt;
            dashBuffer -= dt;
            slash -= dt;
            lock -= dt;
            dash -= dt;
            cool -= dt;
            iframe -= dt;
            stun -= dt;
            shake = high(0, shake - dt * 24);
            for (auto &m : sparks)
                if (m.ttl > 0)
                {
                    m.ttl -= dt;
                    m.x += m.vx * dt;
                    m.y += m.vy * dt;
                    m.vy += 380 * dt;
                }
            float dx = mx + cam - x, dy = my - y + 22 - viewDrop();
            if (dx * dx + dy * dy > 4)
                aim = angle(dy, dx);
            if (mag(dx) > 2)
                face = sign(dx);
            platforms();
            move(queued);
            queued = 0;
            if (mode == Running)
                foes();
        }
    }
    void render();
    void scene();
    void templeBack();
    void templeDecor(float offset);
    void masonry(float a, float b, float w, float h, float offset);
    void templeGround(const Platform &q, int i, float offset);
    void overlay();
    void sprite(Tile q, float a, float b, float w = 0, float h = 0, float rot = 0, int tint = 0xffffff,
                float alpha = 1, int sheet = 0);
    void box(float a, float b, float w, float h, int color, float alpha = 1);
    void label(const char *str, float a, float b, float size = 1, int tint = 0xffffff, bool center = true);
    void number(int n, int digits, float a, float b, int tint = 0xffffff);
    void button(int a, int b, const char *str, bool active = true, int icon = 0);
};
} // namespace blast
