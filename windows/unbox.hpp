// MiaoBreak · Jeffry＆Lumos
#pragma once
#include "platform.hpp"
#include <cmath>

namespace miao::unbox {
namespace gd = Gdiplus;
constexpr Tick Duration=1500, CaptionAt=760;
constexpr int Base=102, Lid=103;

inline float phase(float t, float begin, float end) {
    return std::clamp((t-begin)/(end-begin),0.f,1.f);
}
inline float ease(float t, float begin, float end) {
    float p=phase(t,begin,end);
    return p*p*(3-2*p);
}
inline gd::Color tint(unsigned color, float opacity) {
    return gd::Color(color | (unsigned(std::clamp(opacity,0.f,1.f)*255+.5f)<<24));
}

inline void ground(gd::Graphics& g, float opacity) {
    gd::GraphicsPath mound;
    mound.AddBezier(0,460,60,402,193,377,400,386);
    mound.AddBezier(400,386,607,377,740,402,800,460);
    gd::SolidBrush cream(tint(0xfffdf7,opacity)), shadow(tint(0xd7e6cb,opacity));
    g.FillPath(&cream,&mound);
    g.FillEllipse(&shadow,211,400,378,32);
}

inline void glow(gd::Graphics& g, float t) {
    float opacity=ease(t,355,575)*(1-ease(t,655,1170));
    if (opacity<=0) return;
    float r=158+153*ease(t,390,850);
    gd::GraphicsPath circle;
    circle.AddEllipse(400-r,213-r,2*r,2*r);
    gd::PathGradientBrush light(&circle);
    auto outer=tint(0xffde65,0);
    int n=1;
    light.SetCenterColor(tint(0xfffbb6,opacity));
    light.SetSurroundColors(&outer,&n);
    g.FillPath(&light,&circle);
}

inline void sparkle(gd::Graphics& g, float x, float y, float size, float alpha) {
    gd::PointF points[]={{x,y-size},{x+size*.16f,y-size*.18f},{x+size*.8f,y},
                       {x+size*.16f,y+size*.18f},{x,y+size},{x-size*.16f,y+size*.18f},
                       {x-size*.8f,y},{x-size*.16f,y-size*.18f}};
    gd::SolidBrush gold(tint(0xffdc56,alpha));
    gd::Pen edge(tint(0xfffdef,alpha),1+size*.075f);
    g.FillPolygon(&gold,points,8);
    g.DrawPolygon(&edge,points,8);
}

inline void burst(gd::Graphics& g, float t) {
    // Fixed trajectories keep replays identical and independent of the draw RNG.
    constexpr unsigned colors[]={0xff786d,0xffc24a,0x74e7c4,0xac99ff,0xff92b6};
    for (int i=0;i<20;++i) {
        float start=490+float(i*47%170);
        float p=phase(t,start,Duration-float(i*37%170));
        if (p<=0 || p>=1) continue;
        float side=i%2 ? -1.f : 1.f;
        float x=400+side*(75+(182+i*53%141)*p*(2-p));
        float y=205-(242+i*91%277)*p+362*p*p;
        float alpha=ease(p,0,.15f)*(1-ease(p,.60f,1));
        if (i%3==0) {
            sparkle(g,x,y,(10+i%5*3)*(.5f+alpha*.5f),alpha);
        } else {
            float angle=i*2.4f+side*7*p;
            float dx=std::cos(angle)*7, dy=std::sin(angle)*7;
            gd::Pen strip(tint(colors[i%5],alpha),6);
            strip.SetLineCap(gd::LineCapRound,gd::LineCapRound,gd::DashCapRound);
            g.DrawLine(&strip,x-dx,y-dy,x+dx,y+dy);
        }
    }
}

// Coordinates are in the same 800 × 460 space as the individual SVG layers.
template<class DrawLayer,class DrawCat>
void paint(gd::Graphics& g, float t, DrawLayer layer, DrawCat cat) {
    glow(g,t);
    if (t<980) ground(g,1-ease(t,650,980));
    float drop=phase(t,680,1120);
    float descent=285*drop*drop;
    if (t>=565) {
        // Ease out past the final height, then settle back onto the foreground.
        float left=1-phase(t,565,1250);
        float rise=left*left*(2.65f*left-1.65f);
        auto state=g.Save();
        // Keep paws and props behind the parcel until its lower edge drops away.
        g.SetClip(gd::RectF(0,0,800,405+descent),gd::CombineModeIntersect);
        cat(150*rise,1-.44f*rise,ease(t,565,680));
        g.Restore(state);
    }

    if (t<1120) {
        float p=phase(t,0,500);
        float tilt=4.5f*std::sin(p*12.56637f)*(1-.45f*p);
        float squash=ease(t,320,500)*(1-ease(t,500,640));
        auto state=g.Save();
        // Rock around the bottom edge so the parcel stays planted as it squashes.
        g.TranslateTransform(400,405);
        g.RotateTransform(tilt);
        g.ScaleTransform(1+.035f*squash,1-.08f*squash);
        g.TranslateTransform(-400,-405);
        auto closed=g.Save();
        g.TranslateTransform(0,descent);
        layer(Base,1-ease(t,870,1120));
        g.Restore(closed);
        if (t<960) {
            float fly=phase(t,500,960);
            g.TranslateTransform(400+275*fly,185-600*fly+310*fly*fly);
            g.RotateTransform(68*fly);
            g.TranslateTransform(-400,-185);
            layer(Lid,1-ease(t,685,960));
        }
        g.Restore(state);
    }
    if (t<645) {
        float alpha=1-ease(t,440,645);
        float twinkle=std::sin(t*.015f)*6;
        sparkle(g,156,224,28+twinkle,alpha);
        sparkle(g,635,129,25-twinkle,alpha);
        sparkle(g,675,91,13+twinkle*.5f,alpha);
    }
    burst(g,t);
}
} // namespace miao::unbox
