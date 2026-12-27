import { clsx } from "clsx";
import type { ReactNode } from "react";

import styles from "./note.module.css";

interface NoteProps {
  children: ReactNode;
  type?: string;
}

const Note = ({ type, children }: NoteProps) => (
  <div
    className={clsx(styles.note, type === "translator" && styles.translator)}
  >
    {children}
  </div>
);

export default Note;
