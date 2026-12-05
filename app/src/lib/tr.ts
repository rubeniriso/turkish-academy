const ALFABETO = "abcçdefgğhıijklmnoöprsştuüvyz";

/** Minúsculas turcas: I → ı, İ → i. */
export function trLower(s: string): string {
  return s.replace(/I/g, "ı").replace(/İ/g, "i").toLocaleLowerCase("tr");
}

/** Comparador en orden alfabético turco (a, b, c, ç, d, …). */
export function trCompare(a: string, b: string): number {
  const ka = [...trLower(a)], kb = [...trLower(b)];
  for (let i = 0; i < Math.min(ka.length, kb.length); i++) {
    const x = ALFABETO.indexOf(ka[i]), y = ALFABETO.indexOf(kb[i]);
    const d = (x < 0 ? 100 + ka[i].charCodeAt(0) : x) - (y < 0 ? 100 + kb[i].charCodeAt(0) : y);
    if (d) return d;
  }
  return ka.length - kb.length;
}

export function fechaCorta(iso?: string | null): string {
  if (!iso) return "";
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d).toLocaleDateString("es-ES", { day: "numeric", month: "short" });
}
