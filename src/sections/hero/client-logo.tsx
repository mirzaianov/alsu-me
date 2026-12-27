import Image from "next/image";
import type { StaticImageData } from "next/image";

import styles from "./client-logo.module.css";

interface ClientLogoProps {
  src: StaticImageData | string;
  alt: string;
}

const ClientLogo = ({ src, alt }: ClientLogoProps) => (
  <Image className={styles.heroInfiniteLogo} src={src} alt={alt} unoptimized />
);

export default ClientLogo;
