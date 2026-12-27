"use client";

import { useGSAP } from "@gsap/react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useEffect, useRef, useState } from "react";
import type { FocusEvent, PointerEvent } from "react";

import { clientLogoContent } from "../../content/ru/hero";
import {
  getResponsiveMarqueeSpeed,
  responsiveMarqueeMediaQueries,
} from "../../utils/gsap/responsive-marquee-speed";
import {
  createScrollResponsiveMarquee,
  createViewportPausedAnimation,
  keepMarqueeLoopingInReverse,
  MARQUEE_NORMAL_TIME_SCALE,
} from "../../utils/gsap/scroll-responsive-marquee";
import ClientLogo from "./client-logo";

import styles from "./logo-marquee.module.css";

const visualLogoSetCount = 3;

gsap.registerPlugin(useGSAP, ScrollTrigger);

const LogoMarquee = () => {
  const [isFocusPaused, setIsFocusPaused] = useState(false);
  const [isHoverPaused, setIsHoverPaused] = useState(false);
  const rootRef = useRef<HTMLElement | null>(null);
  const trackRef = useRef<HTMLDivElement | null>(null);
  const isFocusPausedRef = useRef(isFocusPaused);
  const isHoverPausedRef = useRef(isHoverPaused);
  const syncTimelinePausedRef = useRef<(() => void) | null>(null);

  const pauseForHover = (event: PointerEvent<HTMLElement>) => {
    if (event.pointerType === "touch") {
      return;
    }

    setIsHoverPaused(true);
  };

  const isPointerOverMarquee = (event: PointerEvent<HTMLElement>) => {
    const root = rootRef.current;

    if (!root || event.pointerType === "touch") {
      return false;
    }

    const rect = root.getBoundingClientRect();

    return (
      event.clientX >= rect.left &&
      event.clientX <= rect.right &&
      event.clientY >= rect.top &&
      event.clientY <= rect.bottom
    );
  };

  const syncHoverPause = (event: PointerEvent<HTMLElement>) => {
    setIsHoverPaused(isPointerOverMarquee(event));
  };

  const handleFocusCapture = (event: FocusEvent<HTMLElement>) => {
    const focusedElement = event.target;

    if (!(focusedElement instanceof HTMLElement)) {
      return;
    }

    window.requestAnimationFrame(() => {
      setIsFocusPaused(focusedElement.matches(":focus-visible"));
    });
  };

  const handleBlurCapture = (event: FocusEvent<HTMLElement>) => {
    const nextFocusedElement = event.relatedTarget;

    if (
      nextFocusedElement instanceof Node &&
      event.currentTarget.contains(nextFocusedElement)
    ) {
      return;
    }

    setIsFocusPaused(false);
  };

  useGSAP(
    () => {
      const root = rootRef.current;
      const track = trackRef.current;

      if (!root || !track) {
        return;
      }

      const items = gsap.utils.toArray<HTMLElement>(
        `[data-logo-marquee-item]`,
        track
      );

      if (items.length === 0) {
        return;
      }

      const media = gsap.matchMedia();

      media.add(
        {
          isDesktop: responsiveMarqueeMediaQueries.desktop,
          isMobile: responsiveMarqueeMediaQueries.mobile,
          isTablet: responsiveMarqueeMediaQueries.tablet,
          reduceMotion: "(prefers-reduced-motion: reduce)",
        },
        (context) => {
          const isDesktop = Boolean(context.conditions?.isDesktop);
          const isTablet = Boolean(context.conditions?.isTablet);
          const reduceMotion = Boolean(context.conditions?.reduceMotion);

          gsap.set(items, { x: 0, xPercent: 0 });

          if (reduceMotion) {
            return;
          }

          const pixelsPerSecond = getResponsiveMarqueeSpeed({
            isDesktop,
            isTablet,
          });

          const widths: number[] = [];
          const xPercents: number[] = [];
          const startX = items[0].offsetLeft;
          const snap = gsap.utils.snap(1);

          gsap.set(items, {
            xPercent: (index, item) => {
              const width = Number(
                String(gsap.getProperty(item, "width", "px")).replace(
                  /px$/u,
                  ""
                )
              );

              widths[index] = width;

              const x = Number(
                String(gsap.getProperty(item, "x", "px")).replace(/px$/u, "")
              );

              const xPercent = Number(gsap.getProperty(item, "xPercent"));

              xPercents[index] = snap((x / width) * 100 + xPercent);

              return xPercents[index];
            },
          });
          gsap.set(items, { x: 0 });

          const lastItem = items.at(-1);

          if (!lastItem) {
            return;
          }

          const totalWidth =
            lastItem.offsetLeft +
            (xPercents[items.length - 1] / 100) * widths[items.length - 1] -
            startX +
            lastItem.offsetWidth * Number(gsap.getProperty(lastItem, "scaleX"));

          const timeline = gsap.timeline({
            repeat: -1,
            defaults: { ease: "none" },
          });

          keepMarqueeLoopingInReverse(timeline);

          for (const [index, item] of items.entries()) {
            const currentX = (xPercents[index] / 100) * widths[index];
            const distanceToStart = item.offsetLeft + currentX - startX;

            const distanceToLoop =
              distanceToStart +
              widths[index] * Number(gsap.getProperty(item, "scaleX"));

            timeline
              .to(
                item,
                {
                  duration: distanceToLoop / pixelsPerSecond,
                  xPercent: snap(
                    ((currentX - distanceToLoop) / widths[index]) * 100
                  ),
                },
                0
              )
              .fromTo(
                item,
                {
                  xPercent: snap(
                    ((currentX - distanceToLoop + totalWidth) / widths[index]) *
                      100
                  ),
                },
                {
                  duration:
                    (currentX - distanceToLoop + totalWidth - currentX) /
                    pixelsPerSecond,
                  immediateRender: false,
                  xPercent: xPercents[index],
                },
                distanceToLoop / pixelsPerSecond
              );
          }

          timeline
            .progress(1, true)
            .progress(0, true)
            .timeScale(MARQUEE_NORMAL_TIME_SCALE);

          const viewportAnimation = createViewportPausedAnimation({
            animation: timeline,
            delayedPaused: () => isHoverPausedRef.current,
            isPaused: () => isFocusPausedRef.current,
            trigger: root,
          });

          syncTimelinePausedRef.current = viewportAnimation.sync;

          const cleanupScrollResponsiveMarquee = createScrollResponsiveMarquee({
            animation: timeline,
            isActive: viewportAnimation.isActive,
          });

          return () => {
            cleanupScrollResponsiveMarquee();
            viewportAnimation.kill();
            timeline.kill();

            if (syncTimelinePausedRef.current === viewportAnimation.sync) {
              syncTimelinePausedRef.current = null;
            }
          };
        },
        track
      );

      return () => {
        media.revert();
      };
    },
    { scope: rootRef }
  );

  useEffect(() => {
    isFocusPausedRef.current = isFocusPaused;
    isHoverPausedRef.current = isHoverPaused;
    syncTimelinePausedRef.current?.();
  }, [isFocusPaused, isHoverPaused]);

  return (
    <section
      ref={rootRef}
      id="infinite-logos"
      className={styles.heroInfiniteLogos}
      onBlurCapture={handleBlurCapture}
      onFocusCapture={handleFocusCapture}
      onPointerCancel={syncHoverPause}
      onPointerDown={pauseForHover}
      onPointerEnter={pauseForHover}
      onPointerLeave={syncHoverPause}
      onPointerUp={syncHoverPause}
    >
      <div className={styles.marqueeViewport}>
        <div ref={trackRef} className={styles.track}>
          {Array.from({ length: visualLogoSetCount }, (_, setIndex) =>
            clientLogoContent.map((logo) => {
              const isDuplicateSet = setIndex > 0;

              return (
                <div
                  key={`${setIndex}-${logo.alt}`}
                  className={styles.item}
                  aria-hidden={isDuplicateSet ? true : undefined}
                  data-logo-marquee-item
                >
                  <ClientLogo
                    alt={isDuplicateSet ? "" : logo.alt}
                    src={logo.src}
                  />
                </div>
              );
            })
          )}
        </div>
      </div>
    </section>
  );
};

export default LogoMarquee;
