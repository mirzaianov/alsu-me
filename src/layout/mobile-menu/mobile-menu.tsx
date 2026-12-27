"use client";

import { Dialog } from "@base-ui/react/dialog";
import { clsx } from "clsx";
import type { ReactNode } from "react";

import { commonUiContent } from "../../content/ru/common";

import styles from "./mobile-menu.module.css";

interface MobileMenuProps {
  children: ReactNode;
  isFixed?: boolean;
}

const MobileMenu = ({ children, isFixed }: MobileMenuProps) => (
  <Dialog.Portal>
    <Dialog.Backdrop className={styles.backdrop} />
    <Dialog.Popup
      className={clsx(
        styles.mobileMenu,
        isFixed ? styles.fixed : styles.default
      )}
    >
      <Dialog.Title className="srOnly">
        {commonUiContent.mobileMenu.title}
      </Dialog.Title>
      <div className={styles.content}>{children}</div>
      <Dialog.Close className="srOnly">
        {commonUiContent.mobileMenu.close}
      </Dialog.Close>
    </Dialog.Popup>
  </Dialog.Portal>
);

export default MobileMenu;
