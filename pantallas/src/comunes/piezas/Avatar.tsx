import "./Avatar.css";

import { useQuery } from "@tanstack/react-query";

import { traerFoto } from "../../api/perfil";

type Tamano = "pequeno" | "mediano" | "grande";

/** Las dos primeras iniciales del nombre, como las del lienzo. */
export function iniciales(nombre: string) {
  return nombre
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((parte) => parte[0])
    .join("")
    .toUpperCase();
}

/** La clave con que se guarda en memoria la foto de una ruta; se invalida al cambiarla. */
export function claveDeLaFoto(ruta: string) {
  return ["foto", ruta] as const;
}

/** La foto como texto en memoria (data:), o null si no tiene. Pesa pocos KB. */
async function fotoEnMemoria(ruta: string): Promise<string | null> {
  const foto = await traerFoto(ruta);
  if (!foto) return null;
  return new Promise((listo, fallo) => {
    const lector = new FileReader();
    lector.onload = () => listo(lector.result as string);
    lector.onerror = () => fallo(lector.error);
    lector.readAsDataURL(foto);
  });
}

/** La foto de una ruta. Se pide una vez por sesión y se vuelve a pedir al cambiarla. */
export function useFoto(ruta: string | null) {
  return useQuery({
    queryKey: claveDeLaFoto(ruta ?? ""),
    queryFn: () => fotoEnMemoria(ruta ?? ""),
    enabled: ruta !== null,
    staleTime: Infinity,
    retry: false,
  });
}

/**
 * La foto de una persona o, si no tiene, sus iniciales (HU-049).
 * Sin ruta muestra solo las iniciales: por ejemplo, mientras se sabe de quién es.
 */
export function Avatar({
  ruta,
  nombre,
  tamano = "mediano",
  className = "",
}: {
  ruta: string | null;
  nombre: string;
  tamano?: Tamano;
  className?: string;
}) {
  const foto = useFoto(ruta);
  return (
    <span className={`avatar avatar--${tamano} ${className}`} aria-hidden="true">
      {foto.data ? <img src={foto.data} alt="" className="avatar__foto" /> : iniciales(nombre)}
    </span>
  );
}
