# Motion patterns used in the immersion pass (max 8)

1. **View Transitions API for tab morphs**: the active rail tab carries `view-transition-name: fmtab`, the page crossfades. https://developer.chrome.com/docs/web-platform/view-transitions
2. **Fallback for browsers without it**: a class-driven fade and rise (`vtin`), transform and opacity only. https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API
3. **Dolly between rooms**: the old room is cloned, scaled up and blurred out with the Web Animations API while the new one fades in. https://developer.mozilla.org/en-US/docs/Web/API/Element/animate
4. **Pointer parallax capped at 6px**: CSS variables driven by the pointer, applied through `translate`. https://motion.dev/docs (the Motion One "follow the pointer" pattern)
5. **Line drawing with `stroke-dashoffset` and `pathLength="1"`**, reusing `drillSvg`/`DPAT`. https://css-tricks.com/svg-line-animation-works/
6. **Runners on the paths with SVG `animateMotion` and `mpath`**, in the style of GSAP's MotionPathPlugin but without the dependency. https://gsap.com/docs/v3/Plugins/MotionPathPlugin/
7. **Count-up numbers and bars that fill**, eased with ease-out cubic on rAF, with `scaleX` for the bars. https://21st.dev (number ticker / animated counter components)
8. **A light sweep on glass when you hover**: a pseudo-element gradient moved with `transform`. https://uimotion.com (shine/sheen hover pattern)

All of these have an instant path under `prefers-reduced-motion: reduce`.
