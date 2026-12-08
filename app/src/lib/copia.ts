// Copia limpia (#29): al copiar un trozo de la app solo sale el texto tal cual se lee.
// Los tooltips de las palabras, los popovers, los botones y demás añadidos de la interfaz
// siguen en el DOM aunque no se vean, y entrarían en la selección. Aquí se quitan.

/** Lo que nunca se copia. `data-nocopy` sirve para marcar cualquier otro añadido. */
export const NO_COPIAR = [
  "[data-nocopy]",
  ".tip",
  "[role=tooltip]",
  "[role=dialog]",
  "button",
  "input",
  "select",
  "textarea",
  "svg",
  "script",
  "style",
  "[aria-hidden=true]",
].join(",");

function elementoDe(n: Node): Element | null {
  return n.nodeType === Node.ELEMENT_NODE ? (n as Element) : n.parentElement;
}

/** Texto de la selección sin los añadidos. Devuelve null si no hay nada que limpiar. */
export function textoLimpio(sel: Selection | null): string | null {
  if (!sel || sel.isCollapsed || !sel.rangeCount) return null;

  const trozos: string[] = [];
  let tocado = false;

  for (let i = 0; i < sel.rangeCount; i++) {
    const rango = sel.getRangeAt(i);
    const comun = elementoDe(rango.commonAncestorContainer);
    if (!comun) continue;

    // Selección hecha a propósito dentro de un añadido (p. ej. el lema del popover): se copia tal cual.
    if (comun.closest(NO_COPIAR)) {
      trozos.push(rango.toString());
      continue;
    }

    const fragmento = rango.cloneContents();
    const fuera = fragmento.querySelectorAll(NO_COPIAR);
    if (!fuera.length) {
      trozos.push(rango.toString());
      continue;
    }
    tocado = true;
    fuera.forEach((el) => el.remove());

    // innerText respeta los saltos de párrafo, pero solo funciona con el nodo pintado.
    // Se pinta fuera de la pantalla dentro de un clon vacío del contenedor común,
    // para que le sigan llegando los estilos (rejillas, bloques, white-space).
    const caja = comun.cloneNode(false) as HTMLElement;
    caja.removeAttribute("id");
    caja.setAttribute("aria-hidden", "true");
    caja.style.cssText += ";position:fixed!important;left:-100000px!important;top:0!important;opacity:0!important;pointer-events:none!important;";
    caja.appendChild(fragmento);
    (comun.parentElement ?? document.body).appendChild(caja);
    trozos.push(caja.innerText);
    caja.remove();
  }

  if (!tocado) return null;
  return trozos.join("\n").replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
}

function enCampoDeTexto(): boolean {
  const a = document.activeElement;
  return a instanceof HTMLInputElement || a instanceof HTMLTextAreaElement || (a instanceof HTMLElement && a.isContentEditable);
}

/** Escucha `copy` y `cut` en todo el documento. Devuelve la función que lo quita. */
export function instalarCopiaLimpia(doc: Document = document): () => void {
  const alCopiar = (e: ClipboardEvent) => {
    // Dentro de un campo de los ejercicios se copia lo que hay escrito, como siempre.
    if (enCampoDeTexto() || !e.clipboardData) return;
    const texto = textoLimpio(doc.getSelection());
    if (texto === null) return;
    e.clipboardData.setData("text/plain", texto);
    e.preventDefault();
  };
  doc.addEventListener("copy", alCopiar);
  doc.addEventListener("cut", alCopiar);
  return () => {
    doc.removeEventListener("copy", alCopiar);
    doc.removeEventListener("cut", alCopiar);
  };
}
