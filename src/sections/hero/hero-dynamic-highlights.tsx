"use client";

import { useGSAP } from "@gsap/react";
import { gsap } from "gsap";
import { useRef } from "react";
import type { ReactNode } from "react";

import {
  createHeroHighlightTimeline,
  heroHighlightMediaQueries,
} from "../../utils/gsap/hero-highlight-timeline";

import styles from "./hero.module.css";

interface HeroDynamicHighlightsProps {
  children: ReactNode;
}

gsap.registerPlugin(useGSAP);

const HeroDynamicHighlights = ({ children }: HeroDynamicHighlightsProps) => {
  const rootRef = useRef<HTMLElement | null>(null);

  useGSAP(
    () => {
      const root = rootRef.current;

      if (!root) {
        return;
      }

      const media = gsap.matchMedia();

      media.add(
        heroHighlightMediaQueries,
        (context) => {
          const reduceMotion = Boolean(context.conditions?.reduceMotion);

          createHeroHighlightTimeline({ reduceMotion, root });
        },
        root
      );

      return () => {
        media.revert();
      };
    },
    { scope: rootRef }
  );

  return (
    <article ref={rootRef} className={styles.content}>
      {children}
    </article>
  );
};

export default HeroDynamicHighlights;
