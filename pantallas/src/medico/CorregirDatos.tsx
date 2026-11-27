import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useId, useState } from "react";
import { Link } from "react-router";

import { ErrorDeApi } from "../api/cliente";
import { TIPOS_DE_DOCUMENTO } from "../api/cuentas";
import type { FichaDelPaciente } from "../api/documentos";
import { corregirPaciente, type Correccion } from "../api/perfil";
import { Boton } from "../comunes/piezas/Boton";
import { Campo, Entrada } from "../comunes/piezas/Campo";
import { Hoja } from "../comunes/piezas/Hoja";
import { Nota } from "../comunes/piezas/Nota";

/**
 * El médico corrige cualquier dato del paciente; la bitácora guarda el antes y el después
 * (HU-040, CA-3). Un documento que ya es de otra cuenta no se repite y se dice de quién es (CA-4).
 */
export function CorregirDatos({
  paciente,
  alCerrar,
}: {
  paciente: FichaDelPaciente["paciente"];
  alCerrar: () => void;
}) {
  const cliente = useQueryClient();
  const id = useId();
  const [datos, setDatos] = useState<Correccion>({
    tipo_documento: paciente.tipo_documento,
    numero_documento: paciente.numero_documento,
    nombres: paciente.nombres,
    apellidos: paciente.apellidos,
    fecha_nacimiento: paciente.fecha_nacimiento,
    telefono: paciente.telefono,
    correo: paciente.correo ?? "",
  });
  const [errores, setErrores] = useState<Record<string, string>>({});

  const guardar = useMutation({
    mutationFn: () => corregirPaciente(paciente.id, datos),
    onSuccess: async () => {
      await cliente.invalidateQueries({ queryKey: ["ficha", paciente.id] });
      alCerrar();
    },
    onError: (error) => setErrores(error instanceof ErrorDeApi ? error.campos : {}),
  });

  const otro =
    guardar.error instanceof ErrorDeApi && guardar.error.codigo === "documento_de_otro_paciente"
      ? ((guardar.error.detalle as { paciente_id: string | null } | undefined)?.paciente_id ?? null)
      : undefined;

  function campo(nombre: keyof Correccion, etiqueta: string, tipo = "text") {
    return (
      <Campo id={`${id}-${nombre}`} etiqueta={etiqueta} error={errores[nombre]}>
        <Entrada
          id={`${id}-${nombre}`}
          type={tipo}
          value={datos[nombre]}
          invalido={!!errores[nombre]}
          onChange={(e) => setDatos({ ...datos, [nombre]: e.target.value })}
        />
      </Campo>
    );
  }

  return (
    <Hoja titulo="Corregir los datos del paciente" alCerrar={alCerrar} ancha>
      <p className="ficha__ayuda-hoja">
        El cambio queda en la bitácora con el valor anterior y el nuevo. Si cambia el documento,
        el paciente entra desde ahora con el nuevo.
      </p>
      <form
        className="ficha__correccion"
        noValidate
        onSubmit={(e) => {
          e.preventDefault();
          guardar.mutate();
        }}
      >
        {campo("nombres", "Nombres")}
        {campo("apellidos", "Apellidos")}
        <Campo id={`${id}-tipo`} etiqueta="Tipo de documento">
          <select
            id={`${id}-tipo`}
            className="ficha__lista"
            value={datos.tipo_documento}
            onChange={(e) =>
              setDatos({ ...datos, tipo_documento: e.target.value as Correccion["tipo_documento"] })
            }
          >
            {TIPOS_DE_DOCUMENTO.map((t) => (
              <option key={t.valor} value={t.valor}>
                {t.nombre}
              </option>
            ))}
          </select>
        </Campo>
        {campo("numero_documento", "Número de documento")}
        {campo("fecha_nacimiento", "Fecha de nacimiento", "date")}
        {campo("telefono", "Teléfono", "tel")}
        {campo("correo", "Correo", "email")}
        <div className="ficha__correccion-final">
          {otro !== undefined && (
            <Nota tono="rojo">
              Ese documento ya lo tiene otra cuenta.{" "}
              {otro ? (
                <Link to={`/medico/pacientes/${otro}`} onClick={alCerrar}>
                  Ver ese paciente
                </Link>
              ) : (
                "Es la del médico."
              )}
            </Nota>
          )}
          {guardar.isError && otro === undefined && Object.keys(errores).length === 0 && (
            <Nota tono="rojo">
              {guardar.error instanceof Error ? guardar.error.message : "No se pudo guardar."}
            </Nota>
          )}
          <div className="ficha__correccion-botones">
            <Boton clase="neutro" onClick={alCerrar}>
              Cancelar
            </Boton>
            <Boton type="submit" disabled={guardar.isPending}>
              {guardar.isPending ? "Guardando…" : "Guardar cambios"}
            </Boton>
          </div>
        </div>
      </form>
    </Hoja>
  );
}
