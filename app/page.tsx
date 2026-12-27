import SiteFooter from "../src/layout/site-footer/site-footer";
import SiteHeader from "../src/layout/site-header/site-header";
import About from "../src/sections/about/about";
import Contact from "../src/sections/contact/contact";
import Hero from "../src/sections/hero/hero";
import Pricing from "../src/sections/pricing/pricing";
import Services from "../src/sections/services/services";
import Testimonials from "../src/sections/testimonials/testimonials";
import BackToTop from "../src/widgets/back-to-top/back-to-top";

import styles from "./page.module.css";

export const dynamic = "error";
export const revalidate = false;

const HomePage = () => (
  <div id="app" className={styles.app}>
    <SiteHeader />
    <Hero />
    <About />
    <Services />
    <Pricing />
    <Testimonials />
    <Contact />
    <SiteFooter />
    <BackToTop />
  </div>
);

export default HomePage;
