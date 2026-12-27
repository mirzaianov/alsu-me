import Image, { getImageProps } from "next/image";

import alsuAboutTablet from "../../assets/img/about/alsu-about-tablet.png";
import alsuAbout from "../../assets/img/about/alsu-about.png";

import styles from "./photo-card.module.css";

const PhotoCard = () => {
  const alt = "Alsu in a formal office suit";

  const {
    props: { srcSet: tabletSrcSet },
  } = getImageProps({
    src: alsuAboutTablet,
    alt,
    quality: 100,
    sizes: "(min-width: 1921px) 540px, (min-width: 1161px) 480px, 450px",
  });

  return (
    <div className={styles.aboutPhotoCard}>
      <div className={styles.inner}>
        <div className={styles.color} />
        <picture>
          <source
            media="(width >= 577px)"
            sizes="(min-width: 1921px) 540px, (min-width: 1161px) 480px, 450px"
            srcSet={tabletSrcSet}
          />
          <Image
            quality={100}
            sizes="(max-width: 576px) 255px, (min-width: 1921px) 540px, (min-width: 1161px) 480px, 450px"
            src={alsuAbout}
            alt={alt}
            className={styles.image}
          />
        </picture>
      </div>
    </div>
  );
};

export default PhotoCard;
