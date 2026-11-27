import "./ZonaMedico.css";

import { useQuery } from "@tanstack/react-query";
import { Navigate, NavLink, Route, Routes } from "react-router";

import { verConsultorio } from "../api/consultorio";
import { FOTO_PROPIA } from "../api/perfil";
import {
  CalendarBlankIcon,
  CalendarCheckIcon,
  ClipboardTextIcon,
  CreditCardIcon,
  SignOutIcon,
  SlidersHorizontalIcon,
  UsersIcon,
} from "../comunes/iconos";
import { Perfil } from "../comunes/Perfil";
import { Avatar } from "../comunes/piezas/Avatar";
import { Marca } from "../comunes/piezas/Marca";
import { useCerrarSesion } from "../comunes/sesion";
import { Atencion } from "./Atencion";
import { Bloqueos } from "./Bloqueos";
import { Calendario } from "./Calendario";
import { Cobro } from "./Cobro";
import { Configuracion } from "./Configuracion";
import { DatosDelConsultorio } from "./DatosDelConsultorio";
import { Ficha } from "./Ficha";
import { Hoy } from "./Hoy";
import { NuevaCita } from "./NuevaCita";
import { Pacientes } from "./Pacientes";

// Panel del médico, como en el lienzo (Médico · Hoy): menú a la izquierda y, abajo, quién
// está conectado. Bitácora aparece como "Pronto" hasta que exista (HU-037). Cobro emite la
// factura electrónica con Factus (D-35).
export default function ZonaMedico() {
  return (
    <div className="zona-medico">
      <aside className="zona-medico__menu">
        <Marca conNombre />
        <nav aria-label="Panel del médico" className="zona-medico__enlaces">
          <NavLink to="/medico/hoy" className="zona-medico__enlace">
            <CalendarCheckIcon aria-hidden="true" />
            Hoy
          </NavLink>
          <NavLink to="/medico/calendario" className="zona-medico__enlace">
            <CalendarBlankIcon aria-hidden="true" />
            Calendario
          </NavLink>
          <NavLink to="/medico/pacientes" className="zona-medico__enlace">
            <UsersIcon aria-hidden="true" />
            Pacientes
          </NavLink>
          <NavLink to="/medico/cobro" className="zona-medico__enlace">
            <CreditCardIcon aria-hidden="true" />
            Cobro
          </NavLink>
          <NavLink to="/medico/configuracion" className="zona-medico__enlace">
            <SlidersHorizontalIcon aria-hidden="true" />
            Configuración
          </NavLink>
          <span className="zona-medico__enlace zona-medico__enlace--pronto" aria-disabled="true">
            <ClipboardTextIcon aria-hidden="true" />
            <span className="zona-medico__texto">Bitácora</span>
            <span className="zona-medico__pronto">Pronto</span>
          </span>
        </nav>
        <QuienEsta />
      </aside>
      <Routes>
        <Route index element={<Navigate to="hoy" replace />} />
        <Route path="hoy" element={<Hoy />} />
        <Route path="calendario" element={<Calendario />} />
        <Route path="bloqueos" element={<Bloqueos />} />
        <Route path="pacientes" element={<Pacientes />} />
        <Route path="pacientes/:paciente" element={<Ficha />} />
        <Route path="atenciones/:atencion" element={<Atencion />} />
        <Route path="citas/nueva" element={<NuevaCita />} />
        <Route path="citas/:cita/mover" element={<NuevaCita />} />
        <Route path="cobro" element={<Cobro />} />
        <Route path="configuracion" element={<Configuracion />} />
        <Route path="consultorio" element={<DatosDelConsultorio />} />
        <Route
          path="perfil"
          element={<Perfil className="zona-medico__contenido zona-medico__contenido--angosto" />}
        />
        <Route path="ajustes" element={<Navigate to="/medico/perfil" replace />} />
        <Route path="*" element={<Navigate to="/medico" replace />} />
      </Routes>
    </div>
  );
}

/** El médico conectado: abre su perfil (HU-048, CA-1); al lado, el botón para salir. */
function QuienEsta() {
  const consultorio = useQuery({ queryKey: ["consultorio"], queryFn: verConsultorio });
  const cerrar = useCerrarSesion();
  const datos = consultorio.data;
  const nombre = datos
    ? `${datos.medico_nombres.split(" ")[0]} ${datos.medico_apellidos.split(" ")[0]}`.trim()
    : "";

  return (
    <div className="zona-medico__quien">
      <NavLink to="/medico/perfil" className="zona-medico__perfil" aria-label={`Mi perfil, ${nombre}`}>
        <Avatar ruta={FOTO_PROPIA} nombre={nombre} />
        <span className="zona-medico__datos">
          <span className="zona-medico__nombre">{nombre}</span>
          <span className="zona-medico__registro">
            {datos?.registro_profesional ?? "Mi perfil"}
          </span>
        </span>
      </NavLink>
      <button type="button" className="zona-medico__salir" aria-label="Cerrar sesión" onClick={cerrar}>
        <SignOutIcon aria-hidden="true" />
      </button>
    </div>
  );
}
