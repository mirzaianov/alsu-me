import { clsx } from "clsx";
import Image from "next/image";
import type { StaticImageData } from "next/image";

import styles from "./badge.module.css";

interface BadgeProps {
  icon: StaticImageData | string;
  type?: string;
  alt: string;
  text?: string;
  size?: string;
  isReversed?: boolean;
  isAnimated?: boolean;
}

const isStaticImageData = (
  icon: StaticImageData | string
): icon is StaticImageData => typeof icon !== "string";

const Badge = ({
  icon,
  type,
  alt,
  text = "",
  size = "",
  isReversed = false,
  isAnimated = false,
}: BadgeProps) => {
  const isSvgIcon = isStaticImageData(icon)
    ? icon.src.endsWith(".svg")
    : icon.endsWith(".svg");

  return (
    <div
      className={clsx(
        styles.badge,
        styles[type || "primary"],
        size === "large" && styles.large,
        isReversed && styles.reversed
      )}
    >
      <Image
        className={clsx(styles.icon, isAnimated && styles.animated)}
        src={icon}
        alt={alt}
        quality={100}
        sizes="(max-width: 576px) 64px, 96px"
        unoptimized={isSvgIcon}
      />
      {text}
    </div>
  );
};

export default Badge;
