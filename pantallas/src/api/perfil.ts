import { enviar, llamar, pedir } from "./cliente";
import type { Rol, TipoDocumento } from "./cuentas";
import type { Valor } from "./historia";

export type Perfil = {
  usuario_id: string;
  rol: Rol;
  tipo_documento: TipoDocumento;
  numero_documento: string;
  nombres: string;
  apellidos: string;
  correo: string | null;
  telefono: string | null;
  fecha_nacimiento: string | null;
  registro_profesional: string | null;
  // Solo del paciente: los datos que pide su historia clínica (HU-041).
  identificacion: Record<string, Valor> | null;
};

export const CLAVE_DEL_PERFIL = ["perfil"] as const;
export const FOTO_PROPIA = "/api/v1/yo/foto";
export const FOTO_DEL_MEDICO = "/api/v1/medico/foto";

export function fotoDelPaciente(paciente: string) {
  return `/api/v1/pacientes/${paciente}/foto`;
}

export function verPerfil() {
  return pedir<Perfil>("/api/v1/yo/perfil");
}

export function cambiarContacto(datos: {
  telefono: string | null;
  correo: string;
  contrasena: string;
}) {
  return enviar<void>("/api/v1/yo/contacto", "PUT", datos);
}

export function guardarMiIdentificacion(datos: Record<string, Valor>) {
  return enviar<void>("/api/v1/yo/identificacion", "PUT", { datos });
}

export function cambiarContrasena(datos: { actual: string; nueva: string }) {
  return enviar<void>("/api/v1/yo/contrasena", "PUT", datos);
}

/** La foto ya recortada y reducida en el equipo, como JPEG (HU-049). */
export function ponerFoto(foto: Blob) {
  return pedir<void>(FOTO_PROPIA, {
    method: "PUT",
    body: foto,
    headers: { "Content-Type": "image/jpeg" },
  });
}

export function quitarFoto() {
  return enviar<void>(FOTO_PROPIA, "DELETE");
}

/** La foto, o null si no tiene: el servidor responde 204 y no queda un error en la consola. */
export async function traerFoto(ruta: string): Promise<Blob | null> {
  const respuesta = await llamar(ruta, { method: "GET" });
  return respuesta.status === 204 ? null : respuesta.blob();
}

export type Correccion = {
  tipo_documento: TipoDocumento;
  numero_documento: string;
  nombres: string;
  apellidos: string;
  fecha_nacimiento: string;
  telefono: string;
  correo: string;
};

/** El médico corrige los datos de un paciente (HU-040, CA-3 y CA-4). */
export function corregirPaciente(paciente: string, datos: Correccion) {
  return enviar<{ cambios: Record<string, [string | null, string | null]> }>(
    `/api/v1/pacientes/${paciente}/datos`,
    "PUT",
    datos,
  );
}
