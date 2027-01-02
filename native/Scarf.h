#pragma once
#include "HeroFrames.h"
#include "Run.h"
namespace blast
{
// The two tails of the ninja's scarf are ropes of points that hang from its knot. They have weight and momentum
// and drag through the air, so they stream, whip round and settle by themselves. In the flips they wind round him.
constexpr float scarfStep[] = {3.9f, 3.3f};
inline void Run::hangScarf()
{
    knotX = knotY = 0;
    for (int k = 0; k < 2; ++k)
        for (int i = 0; i < scarfPoints; ++i)
            scarf[k][i] = {x - face * (4 + i * scarfStep[k] * .8f), y - 32 + i * scarfStep[k] * .6f, 0, 0};
}
inline void Run::moveScarf()
{
    const Look look = pose();
    const auto &at = hero::joints[look.frame];
    // The knot glides from frame to frame instead of jumping.
    const float toX = look.side * at.knotX * .5f, toY = at.knotY * .5f;
    const bool fresh = knotX == 0 && knotY == 0;
    knotX += (toX - knotX) * (fresh ? 1 : .4f);
    knotY += (toY - knotY) * (fresh ? 1 : .4f);
    const float ax = x + knotX, ay = y + knotY;
    // After a jump in place, such as god mode's rescue, it starts over.
    if (mag(scarf[0][0].x - ax) > 50 || mag(scarf[0][0].y - ay) > 50)
        hangScarf();
    const bool flipping = flip > 0;
    const float ground = floorId >= 0 ? y - 1.5f : 9999.f;
    for (int k = 0; k < 2; ++k)
    {
        auto &tail = scarf[k];
        const float step = scarfStep[k];
        // A tight curl leaves room for the scarf to lie close round him. One tail crosses in front of him.
        const float clear = flipping ? (k ? 10.f : 14.f) : 0.f;
        float oldX[scarfPoints], oldY[scarfPoints];
        for (int i = 0; i < scarfPoints; ++i)
        {
            auto &p = tail[i];
            oldX[i] = p.x;
            oldY[i] = p.y;
            // A breeze keeps it off his legs, and ripples run down it, stronger in fast air.
            const float fast = low(1, root(p.vx * p.vx + p.vy * p.vy) / 220), t = float(i) / scarfPoints;
            const float ripple = sine(world * (7 + 9 * fast) - i * .75f + k * 2.1f) * (35 + 120 * fast) * t;
            // In the flips he carries the air along and it holds the light cloth back hard. So the scarf follows
            // the path of its knot and curls round him, and is not flung straight out.
            const float drag = flipping ? 21.f - 13 * t : 9.f;
            const float airX = flipping ? vx * .8f : -look.side * (48.f + k * 14), airY = flipping ? vy * .8f : ripple;
            const float across = mag(p.vy) / (mag(p.vx) + mag(p.vy) + 1);
            p.vx += drag * (airX + (flipping ? 0 : ripple * across) - p.vx) * dt;
            p.vy += (drag * (airY - p.vy) + (flipping ? 120.f : 430.f)) * dt;
            // It slides off his back rather than through his legs.
            if (!flipping)
                p.vx -= look.side * high(0, (p.x - ax) * look.side + low(float(i), 6) * 1.2f) * 130 * dt;
            p.x += p.vx * dt;
            p.y += p.vy * dt;
        }
        for (int pass = 0; pass < 10; ++pass)
        {
            tail[0].x = ax;
            tail[0].y = ay;
            // pull moves two points to a distance. Joints may fold only so far, or the cloth would crease.
            const auto pull = [&](int i, int j, float size, bool apart) {
                auto &a = tail[i], &b = tail[j];
                const float dx = b.x - a.x, dy = b.y - a.y, d = high(root(dx * dx + dy * dy), .01f);
                if (apart && d >= size)
                    return;
                const float share = i ? .5f : 1.f, by = (d - size) / d;
                if (i)
                {
                    a.x += dx * by * .5f;
                    a.y += dy * by * .5f;
                }
                b.x -= dx * by * share;
                b.y -= dy * by * share;
            };
            for (int i = 1; i < scarfPoints; ++i)
                pull(i - 1, i, step, false);
            for (int i = 2; i < scarfPoints; ++i)
                pull(i - 2, i, step * 1.9f, true);
            for (int i = 1; i < scarfPoints; ++i)
            {
                auto &p = tail[i];
                const float dx = p.x - x, dy = p.y - (y - 23), d = high(root(dx * dx + dy * dy), .01f);
                // The cloth lies closest to him near the knot, so it leaves it in a smooth curve.
                const float near = clear * low(1, .55f + i * .15f);
                if (d < near)
                {
                    p.x = x + dx / d * near;
                    p.y = y - 23 + dy / d * near;
                }
                p.y = low(p.y, ground);
            }
        }
        for (int i = 0; i < scarfPoints; ++i)
        {
            tail[i].vx = bound((tail[i].x - oldX[i]) / dt, -900, 900);
            tail[i].vy = bound((tail[i].y - oldY[i]) / dt, -900, 900);
        }
    }
}
// Paints a tail as a row of overlapping dots on the art's pixel grid: outline, cloth, then light and shade.
inline void Run::drawTail(int k, float px, float py)
{
    const auto &tail = scarf[k];
    constexpr int each = 5, dots = (scarfPoints - 1) * each + 1;
    float ax[dots], ay[dots], size[dots], nx[dots], ny[dots];
    for (int n = 0; n < dots; ++n)
    {
        // A smooth curve through the points.
        const int i = low(n / each, scarfPoints - 2);
        const float t = n / float(each) - i;
        const auto &a = tail[i ? i - 1 : 0], &b = tail[i], &c = tail[i + 1], &d = tail[i + 2 < scarfPoints ? i + 2 : i + 1];
        const auto curve = [&](float p, float q, float r, float s) {
            return q + .5f * t * (r - p + t * (2 * p - 5 * q + 4 * r - s + t * (3 * (q - r) + s - p)));
        };
        ax[n] = px + curve(a.x, b.x, c.x, d.x) - x;
        ay[n] = py + curve(a.y, b.y, c.y, d.y) - y;
        const float dx = c.x - b.x, dy = c.y - b.y, far = high(root(dx * dx + dy * dy), .01f);
        // Light comes from above, so the lit edge is whichever one faces up.
        const float up = dx < 0 ? 1.f : -1.f;
        nx[n] = -dy / far * -up;
        ny[n] = dx / far * up;
        const float along = n / float(dots - 1);
        const float taper = along < .7f ? 1 : 1 - (along - .7f) / .3f * .85f;
        // Ripples turn the cloth partly edge-on.
        const float turned = .86f + .14f * sine(along * 9 - world * 8 + k * 2);
        size[n] = (2.8f + 3.5f * sine(low(1, along * 1.6f) * pi * .55f)) * taper * turned * (k ? .85f : 1.f);
    }
    const auto dot = [&](int n, float r, float shift, int color) {
        const int i = int(bound(r + .5f, 1, float(hero::dotSizes))) - 1;
        const Tile q{hero::Dot.x + i * hero::Dot.w, hero::Dot.y, hero::Dot.w, hero::Dot.h};
        const float half = hero::Dot.w * .25f;
        sprite(q, rounded((ax[n] + nx[n] * shift - half) * 2) * .5f, rounded((ay[n] + ny[n] * shift - half) * 2) * .5f,
               half * 2, half * 2, 0, color, 1, hero::sheet);
    };
    const int shades[2][4] = {{0x050618, 0xa31234, 0xe3233f, 0xff6a58}, {0x050618, 0x6e0d2a, 0xa31c3a, 0xc93045}};
    for (int n = 0; n < dots; ++n)
        dot(n, size[n] + 1, 0, shades[k][0]);
    for (int n = 0; n < dots; ++n)
        dot(n, size[n], 0, shades[k][1]);
    for (int n = 0; n < dots; ++n)
        if (size[n] > 1.5f)
            dot(n, size[n] * .7f, size[n] * .16f, shades[k][2]);
    for (int n = 2; n < dots; ++n)
        if (size[n] > 2.4f && sine(n * .33f - world * 8 + k) > -.35f)
            dot(n, 1, size[n] * .36f, shades[k][3]);
}
} // namespace blast
