import Background from "./background";
import HeroCta from "./hero-cta";
import HeroDynamicHighlights from "./hero-dynamic-highlights";
import Introduction from "./introduction";
import LogoMarquee from "./logo-marquee";
import ProfileSummary from "./profile-summary";

import styles from "./hero.module.css";

const Hero = () => (
  <section className={styles.hero}>
    <Background />
    <HeroDynamicHighlights>
      <ProfileSummary />
      <Introduction />
    </HeroDynamicHighlights>
    <HeroCta />
    <article className={styles.logos}>
      <LogoMarquee />
    </article>
  </section>
);

export default Hero;
