import "./Ajustes.css";
import "./Perfil.css";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useId, useRef, useState, type PointerEvent } from "react";

import { ErrorDeApi } from "../api/cliente";
import { TIPOS_DE_DOCUMENTO } from "../api/cuentas";
import type { Valor } from "../api/historia";
import {
  CLAVE_DEL_PERFIL,
  FOTO_PROPIA,
  cambiarContacto,
  cambiarContrasena,
  guardarMiIdentificacion,
  ponerFoto,
  quitarFoto,
  verPerfil,
  type Perfil as DatosDelPerfil,
} from "../api/perfil";
import { SelectorDeTema } from "./Ajustes";
import { BotonSalir } from "./BotonSalir";
import { fechaConAnio } from "./fechas";
import { Avatar, claveDeLaFoto, useFoto } from "./piezas/Avatar";
import { Boton, BotonEnlace } from "./piezas/Boton";
import { Campo, Entrada, EntradaDeContrasena } from "./piezas/Campo";
import { Hoja } from "./piezas/Hoja";
import { Nota } from "./piezas/Nota";
import { CORREO, TELEFONO, sinSeparadores } from "./reglas";
import { useFormulario } from "./VistaDeAtencion";

/** El perfil de quien tiene la sesión: datos, foto, contraseña, apariencia y salir (HU-048). */
export function Perfil({ className = "" }: { className?: string }) {
  const perfil = useQuery({ queryKey: CLAVE_DEL_PERFIL, queryFn: verPerfil });
  const datos = perfil.data;

  return (
    <main className={`perfil ${className}`}>
      <header className="perfil__encabezado">
        <h1>Perfil</h1>
      </header>
      {perfil.isError && <Nota tono="rojo">No se pudo cargar su perfil. Intente de nuevo.</Nota>}
      {datos && (
        <>
          <FotoDePerfil nombre={`${datos.nombres} ${datos.apellidos}`} rol={datos.rol} />
          <MisDatos perfil={datos} />
          {datos.identificacion && <DatosParaLaHistoria identificacion={datos.identificacion} />}
          <CambioDeContrasena documento={datos.numero_documento} />
        </>
      )}
      <SelectorDeTema />
      <div className="perfil__salida">
        <BotonSalir className="perfil__salir" />
      </div>
    </main>
  );
}

function Listo({ children }: { children: string }) {
  return (
    <p className="perfil__listo" role="status">
      <span className="perfil__punto perfil__punto--verde" aria-hidden="true" />
      {children}
    </p>
  );
}

function mensajeDe(error: unknown) {
  return error instanceof Error ? error.message : "No se pudo guardar. Intente de nuevo.";
}

// --- Foto (HU-049) ----------------------------------------------------------------------------

const TAMANO_MAXIMO = 5 * 1024 * 1024;
const LADO_DE_LA_FOTO = 512;

function FotoDePerfil({ nombre, rol }: { nombre: string; rol: DatosDelPerfil["rol"] }) {
  const cliente = useQueryClient();
  const tieneFoto = useFoto(FOTO_PROPIA);
  const [archivo, setArchivo] = useState<File | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);
  const entrada = useRef<HTMLInputElement>(null);
  const id = useId();

  const quitar = useMutation({
    mutationFn: quitarFoto,
    onSuccess: () => cliente.invalidateQueries({ queryKey: claveDeLaFoto(FOTO_PROPIA) }),
  });

  function elegir(elegido: File | undefined) {
    if (entrada.current) entrada.current.value = "";
    if (!elegido) return;
    if (!["image/jpeg", "image/png"].includes(elegido.type)) {
      setAviso("Elija una foto JPG o PNG.");
    } else if (elegido.size > TAMANO_MAXIMO) {
      setAviso("La foto pesa más de 5 MB. Elija una más liviana.");
    } else {
      setAviso(null);
      setArchivo(elegido);
    }
  }

  return (
    <section className="ajustes__grupo" aria-labelledby={`${id}-titulo`}>
      <h2 id={`${id}-titulo`} className="ajustes__titulo">
        Foto
      </h2>
      <div className="perfil__foto">
        <Avatar ruta={FOTO_PROPIA} nombre={nombre} tamano="grande" />
        <div className="perfil__foto-texto">
          <p className="texto-suave">
            {rol === "paciente"
              ? "La ve usted y el médico, para reconocerlo al llamarlo."
              : "La ven sus pacientes en su inicio."}
          </p>
          <div className="perfil__acciones">
            <label htmlFor={`${id}-archivo`} className="boton boton--borde perfil__elegir">
              {tieneFoto.data ? "Cambiar foto" : "Poner foto"}
            </label>
            <input
              ref={entrada}
              id={`${id}-archivo`}
              type="file"
              accept="image/jpeg,image/png"
              className="visualmente-oculto"
              onChange={(e) => elegir(e.target.files?.[0])}
            />
            {tieneFoto.data && (
              <Boton clase="neutro" disabled={quitar.isPending} onClick={() => quitar.mutate()}>
                Quitar foto
              </Boton>
            )}
          </div>
        </div>
      </div>
      {aviso && <Nota tono="rojo">{aviso}</Nota>}
      {quitar.isError && <Nota tono="rojo">{mensajeDe(quitar.error)}</Nota>}
      {archivo && <RecorteDeFoto archivo={archivo} alCerrar={() => setArchivo(null)} />}
    </section>
  );
}

/** Ajustar la foto al cuadro: se arrastra para moverla y la barra la acerca. */
function RecorteDeFoto({ archivo, alCerrar }: { archivo: File; alCerrar: () => void }) {
  const cliente = useQueryClient();
  const lienzo = useRef<HTMLCanvasElement>(null);
  const [imagen, setImagen] = useState<HTMLImageElement | null>(null);
  const [fallo, setFallo] = useState(false);
  const [zoom, setZoom] = useState(1);
  // El centro del recorte, como fracción del ancho y del alto de la foto.
  const [centro, setCentro] = useState({ x: 0.5, y: 0.5 });
  const arrastre = useRef<{ x: number; y: number; centro: { x: number; y: number } } | null>(null);

  useEffect(() => {
    // Una carga que ya no vale (otro archivo, o la pantalla se cerró) no avisa nada.
    let vigente = true;
    const direccion = URL.createObjectURL(archivo);
    const nueva = new Image();
    nueva.onload = () => vigente && setImagen(nueva);
    nueva.onerror = () => vigente && setFallo(true);
    nueva.src = direccion;
    return () => {
      vigente = false;
      URL.revokeObjectURL(direccion);
    };
  }, [archivo]);

  const recorte = imagen ? cuadro(imagen, zoom, centro) : null;

  useEffect(() => {
    const contexto = lienzo.current?.getContext("2d");
    if (!imagen || !contexto) return;
    const recorte = cuadro(imagen, zoom, centro);
    contexto.drawImage(
      imagen,
      recorte.x,
      recorte.y,
      recorte.lado,
      recorte.lado,
      0,
      0,
      LADO_DE_LA_FOTO,
      LADO_DE_LA_FOTO,
    );
  }, [imagen, zoom, centro]);

  const guardar = useMutation({
    mutationFn: async () => {
      // Al dibujarla de nuevo, la foto pierde la ubicación y los demás datos de la cámara.
      const foto = await new Promise<Blob | null>((listo) =>
        lienzo.current?.toBlob(listo, "image/jpeg", 0.86),
      );
      if (!foto) throw new Error("No se pudo preparar la foto. Elija otra.");
      await ponerFoto(foto);
    },
    onSuccess: async () => {
      await cliente.invalidateQueries({ queryKey: claveDeLaFoto(FOTO_PROPIA) });
      alCerrar();
    },
  });

  function mover(evento: PointerEvent<HTMLCanvasElement>) {
    if (!arrastre.current || !imagen || !recorte) return;
    const escala = recorte.lado / evento.currentTarget.clientWidth;
    const inicio = arrastre.current;
    setCentro(
      limitado(imagen, zoom, {
        x: inicio.centro.x - ((evento.clientX - inicio.x) * escala) / imagen.naturalWidth,
        y: inicio.centro.y - ((evento.clientY - inicio.y) * escala) / imagen.naturalHeight,
      }),
    );
  }

  return (
    <Hoja titulo="Ajustar la foto" alCerrar={alCerrar}>
      {fallo ? (
        <Nota tono="rojo">No se pudo abrir esa foto. Elija otra.</Nota>
      ) : (
        <div className="recorte">
          <canvas
            ref={lienzo}
            width={LADO_DE_LA_FOTO}
            height={LADO_DE_LA_FOTO}
            className="recorte__lienzo"
            aria-label="Vista previa de la foto. Arrástrela para moverla."
            onPointerDown={(e) => {
              e.currentTarget.setPointerCapture(e.pointerId);
              arrastre.current = { x: e.clientX, y: e.clientY, centro };
            }}
            onPointerMove={mover}
            onPointerUp={() => (arrastre.current = null)}
            onPointerCancel={() => (arrastre.current = null)}
          />
          <label className="recorte__zoom">
            <span>Acercar</span>
            <input
              type="range"
              min={1}
              max={3}
              step={0.05}
              value={zoom}
              onChange={(e) => {
                const nuevo = Number(e.target.value);
                setZoom(nuevo);
                if (imagen) setCentro(limitado(imagen, nuevo, centro));
              }}
            />
          </label>
          <p className="texto-suave recorte__ayuda">Arrástrela para que su cara quede en el centro.</p>
        </div>
      )}
      {guardar.isError && <Nota tono="rojo">{mensajeDe(guardar.error)}</Nota>}
      <div className="perfil__acciones perfil__acciones--final">
        <Boton clase="neutro" onClick={alCerrar}>
          Cancelar
        </Boton>
        <Boton disabled={!imagen || guardar.isPending} onClick={() => guardar.mutate()}>
          {guardar.isPending ? "Guardando…" : "Guardar foto"}
        </Boton>
      </div>
    </Hoja>
  );
}

function cuadro(imagen: HTMLImageElement, zoom: number, centro: { x: number; y: number }) {
  const lado = Math.min(imagen.naturalWidth, imagen.naturalHeight) / zoom;
  return {
    lado,
    x: centro.x * imagen.naturalWidth - lado / 2,
    y: centro.y * imagen.naturalHeight - lado / 2,
  };
}

/** El centro, sin dejar que el recorte se salga de la foto. */
function limitado(imagen: HTMLImageElement, zoom: number, centro: { x: number; y: number }) {
  const lado = Math.min(imagen.naturalWidth, imagen.naturalHeight) / zoom;
  const medioX = lado / 2 / imagen.naturalWidth;
  const medioY = lado / 2 / imagen.naturalHeight;
  return {
    x: Math.min(Math.max(centro.x, medioX), 1 - medioX),
    y: Math.min(Math.max(centro.y, medioY), 1 - medioY),
  };
}

// --- Datos (HU-040, CA-1 y CA-2) ------------------------------------------------------------

function MisDatos({ perfil }: { perfil: DatosDelPerfil }) {
  const [editando, setEditando] = useState(false);
  const [guardado, setGuardado] = useState(false);
  const id = useId();
  const documento =
    TIPOS_DE_DOCUMENTO.find((t) => t.valor === perfil.tipo_documento)?.nombre ??
    perfil.tipo_documento;
  const esPaciente = perfil.rol === "paciente";

  return (
    <section className="ajustes__grupo" aria-labelledby={`${id}-titulo`}>
      <h2 id={`${id}-titulo`} className="ajustes__titulo">
        Mis datos
      </h2>
      <dl className="perfil__datos">
        <Dato nombre="Nombre">{`${perfil.nombres} ${perfil.apellidos}`}</Dato>
        <Dato nombre={documento}>{perfil.numero_documento}</Dato>
        {perfil.fecha_nacimiento && (
          <Dato nombre="Fecha de nacimiento">
            {fechaConAnio(`${perfil.fecha_nacimiento}T12:00:00`)}
          </Dato>
        )}
        {!esPaciente && (
          <Dato nombre="Registro profesional">{perfil.registro_profesional ?? "Sin escribir"}</Dato>
        )}
        {esPaciente && <Dato nombre="Teléfono">{perfil.telefono ?? "—"}</Dato>}
        <Dato nombre="Correo">{perfil.correo ?? "—"}</Dato>
      </dl>
      <p className="texto-suave perfil__ayuda">
        {esPaciente
          ? "Su nombre, su documento y su fecha de nacimiento identifican su historia clínica. Para corregirlos, pídalo en el consultorio."
          : "Su nombre y su registro profesional se cambian en los datos del consultorio."}
      </p>
      {guardado && !editando && <Listo>Sus datos quedaron guardados.</Listo>}
      {editando ? (
        <FormularioDeContacto
          perfil={perfil}
          alCerrar={(listo) => {
            setEditando(false);
            setGuardado(listo);
          }}
        />
      ) : (
        <div className="perfil__acciones">
          <Boton clase="borde" onClick={() => setEditando(true)}>
            {esPaciente ? "Cambiar teléfono o correo" : "Cambiar correo"}
          </Boton>
          {!esPaciente && (
            <BotonEnlace a="/medico/consultorio" clase="neutro">
              Datos del consultorio
            </BotonEnlace>
          )}
        </div>
      )}
    </section>
  );
}

function Dato({ nombre, children }: { nombre: string; children: string }) {
  return (
    <div className="perfil__dato">
      <dt className="texto-suave">{nombre}</dt>
      <dd>{children}</dd>
    </div>
  );
}

function FormularioDeContacto({
  perfil,
  alCerrar,
}: {
  perfil: DatosDelPerfil;
  alCerrar: (guardado: boolean) => void;
}) {
  const cliente = useQueryClient();
  const esPaciente = perfil.rol === "paciente";
  const [telefono, setTelefono] = useState(perfil.telefono ?? "");
  const [correo, setCorreo] = useState(perfil.correo ?? "");
  const [contrasena, setContrasena] = useState("");
  const [errores, setErrores] = useState<Record<string, string>>({});
  const id = useId();

  const guardar = useMutation({
    mutationFn: () =>
      cambiarContacto({
        telefono: esPaciente ? telefono : null,
        correo,
        contrasena,
      }),
    onSuccess: async () => {
      await cliente.invalidateQueries({ queryKey: CLAVE_DEL_PERFIL });
      alCerrar(true);
    },
    onError: (error) => setErrores(error instanceof ErrorDeApi ? error.campos : {}),
  });

  function enviar() {
    const faltas: Record<string, string> = {};
    if (esPaciente && !TELEFONO.test(sinSeparadores(telefono))) {
      faltas.telefono = "Escriba un teléfono de 7 a 15 números";
    }
    if (!CORREO.test(correo.trim())) faltas.correo = "Escriba un correo válido";
    if (!contrasena) faltas.contrasena = "Escriba su contraseña para confirmar";
    setErrores(faltas);
    if (Object.keys(faltas).length === 0) guardar.mutate();
  }

  return (
    <form
      className="perfil__formulario"
      noValidate
      onSubmit={(e) => {
        e.preventDefault();
        enviar();
      }}
    >
      {esPaciente && (
        <Campo id={`${id}-telefono`} etiqueta="Teléfono" error={errores.telefono}>
          <Entrada
            id={`${id}-telefono`}
            type="tel"
            inputMode="tel"
            autoComplete="tel"
            value={telefono}
            invalido={!!errores.telefono}
            onChange={(e) => setTelefono(e.target.value)}
          />
        </Campo>
      )}
      <Campo id={`${id}-correo`} etiqueta="Correo" error={errores.correo}>
        <Entrada
          id={`${id}-correo`}
          type="email"
          inputMode="email"
          autoComplete="email"
          value={correo}
          invalido={!!errores.correo}
          onChange={(e) => setCorreo(e.target.value)}
        />
      </Campo>
      <Campo
        id={`${id}-contrasena`}
        etiqueta="Su contraseña, para confirmar"
        error={errores.contrasena}
      >
        <EntradaDeContrasena
          id={`${id}-contrasena`}
          autoComplete="current-password"
          value={contrasena}
          invalido={!!errores.contrasena}
          onChange={(e) => setContrasena(e.target.value)}
        />
      </Campo>
      {guardar.isError && Object.keys(errores).length === 0 && (
        <Nota tono="rojo">{mensajeDe(guardar.error)}</Nota>
      )}
      <div className="perfil__acciones perfil__acciones--final">
        <Boton clase="neutro" onClick={() => alCerrar(false)}>
          Cancelar
        </Boton>
        <Boton type="submit" disabled={guardar.isPending}>
          {guardar.isPending ? "Guardando…" : "Guardar"}
        </Boton>
      </div>
    </form>
  );
}

// --- Datos para la historia clínica (HU-041, CA-1) -------------------------------------------

function DatosParaLaHistoria({ identificacion }: { identificacion: Record<string, Valor> }) {
  const cliente = useQueryClient();
  const formulario = useFormulario();
  const [datos, setDatos] = useState<Record<string, Valor>>({ ...identificacion });
  const [errores, setErrores] = useState<Record<string, string>>({});
  const [guardado, setGuardado] = useState(false);
  const id = useId();

  const guardar = useMutation({
    mutationFn: () => guardarMiIdentificacion(datos),
    onSuccess: async () => {
      setErrores({});
      setGuardado(true);
      await cliente.invalidateQueries({ queryKey: CLAVE_DEL_PERFIL });
    },
    onError: (error) => setErrores(error instanceof ErrorDeApi ? error.campos : {}),
  });

  const campos = formulario.data?.identificacion;
  const faltan = campos
    ? Object.entries(campos).filter(([c, d]) => d.obligatorio && !identificacion[c]).length
    : 0;

  return (
    <section className="ajustes__grupo" aria-labelledby={`${id}-titulo`}>
      <h2 id={`${id}-titulo`} className="ajustes__titulo">
        Datos para su historia clínica
      </h2>
      <p className="texto-suave perfil__ayuda">
        Los pide la Resolución 1995 de 1999. Si los completa aquí, no se los preguntan en la
        consulta.
        {faltan > 0 && ` Faltan ${faltan === 1 ? "1 dato obligatorio" : `${faltan} datos obligatorios`}.`}
      </p>
      {campos && formulario.data && (
        <form
          className="perfil__rejilla"
          noValidate
          onSubmit={(e) => {
            e.preventDefault();
            setGuardado(false);
            guardar.mutate();
          }}
        >
          {Object.entries(campos).map(([campo, descripcion]) => {
            const control = `${id}-${campo}`;
            const valor = datos[campo] == null ? "" : String(datos[campo]);
            const lista = descripcion.lista ? formulario.data.listas[descripcion.lista] : null;
            return (
              <Campo
                key={campo}
                id={control}
                etiqueta={`${descripcion.nombre}${
                  campo === "aseguradora" ? " (si no es particular)" : descripcion.obligatorio ? "" : " (opcional)"
                }`}
                error={errores[campo]}
              >
                {lista ? (
                  <select
                    id={control}
                    className="perfil__lista"
                    value={valor}
                    onChange={(e) => setDatos({ ...datos, [campo]: e.target.value || null })}
                  >
                    <option value="">Elija una opción</option>
                    {Object.entries(lista).map(([codigo, nombre]) => (
                      <option key={codigo} value={codigo}>
                        {nombre}
                      </option>
                    ))}
                  </select>
                ) : (
                  <Entrada
                    id={control}
                    maxLength={descripcion.largo}
                    value={valor}
                    invalido={!!errores[campo]}
                    onChange={(e) => setDatos({ ...datos, [campo]: e.target.value })}
                  />
                )}
              </Campo>
            );
          })}
          <div className="perfil__acciones perfil__acciones--final perfil__rejilla-entera">
            {guardado && <Listo>Quedaron guardados en su historia clínica.</Listo>}
            {guardar.isError && Object.keys(errores).length === 0 && (
              <Nota tono="rojo">{mensajeDe(guardar.error)}</Nota>
            )}
            <Boton type="submit" disabled={guardar.isPending}>
              {guardar.isPending ? "Guardando…" : "Guardar datos"}
            </Boton>
          </div>
        </form>
      )}
    </section>
  );
}

// --- Contraseña (HU-050) ---------------------------------------------------------------------

const SEPARADORES = /[\s.-]/g;

function CambioDeContrasena({ documento }: { documento: string }) {
  const [actual, setActual] = useState("");
  const [nueva, setNueva] = useState("");
  const [repetida, setRepetida] = useState("");
  const [listo, setListo] = useState(false);
  const id = useId();

  const reglas = [
    { texto: "Al menos 8 caracteres", cumple: nueva.length >= 8 },
    { texto: "Al menos un número", cumple: /\d/.test(nueva) },
    {
      texto: "Sin su número de documento",
      cumple:
        nueva.length > 0 &&
        !nueva.replace(SEPARADORES, "").toUpperCase().includes(documento.toUpperCase()),
    },
    { texto: "Las dos coinciden", cumple: nueva.length > 0 && nueva === repetida },
  ];
  const sirve = reglas.every((r) => r.cumple) && actual.length > 0;

  const cambiar = useMutation({
    mutationFn: () => cambiarContrasena({ actual, nueva }),
    onSuccess: () => {
      setActual("");
      setNueva("");
      setRepetida("");
      setListo(true);
    },
  });

  return (
    <section className="ajustes__grupo" aria-labelledby={`${id}-titulo`}>
      <h2 id={`${id}-titulo`} className="ajustes__titulo">
        Contraseña
      </h2>
      <form
        className="perfil__formulario"
        noValidate
        onSubmit={(e) => {
          e.preventDefault();
          setListo(false);
          if (sirve) cambiar.mutate();
        }}
      >
        <Campo id={`${id}-actual`} etiqueta="Contraseña actual">
          <EntradaDeContrasena
            id={`${id}-actual`}
            autoComplete="current-password"
            value={actual}
            onChange={(e) => setActual(e.target.value)}
          />
        </Campo>
        <Campo id={`${id}-nueva`} etiqueta="Contraseña nueva">
          <EntradaDeContrasena
            id={`${id}-nueva`}
            autoComplete="new-password"
            value={nueva}
            aria-describedby={`${id}-reglas`}
            onChange={(e) => setNueva(e.target.value)}
          />
        </Campo>
        <Campo id={`${id}-repetida`} etiqueta="Repita la contraseña nueva">
          <EntradaDeContrasena
            id={`${id}-repetida`}
            autoComplete="new-password"
            value={repetida}
            onChange={(e) => setRepetida(e.target.value)}
          />
        </Campo>
        <ul id={`${id}-reglas`} className="perfil__reglas" aria-label="Reglas de la contraseña">
          {reglas.map((r) => (
            <li key={r.texto} className={r.cumple ? "perfil__regla--cumple" : undefined}>
              <span
                className={`perfil__punto ${r.cumple ? "perfil__punto--verde" : "perfil__punto--gris"}`}
                aria-hidden="true"
              />
              {r.texto}
              <span className="visualmente-oculto">{r.cumple ? ": cumple" : ": falta"}</span>
            </li>
          ))}
        </ul>
        {listo && <Listo>Listo. Se cerraron sus otras sesiones; esta sigue abierta.</Listo>}
        {cambiar.isError && <Nota tono="rojo">{mensajeDe(cambiar.error)}</Nota>}
        <div className="perfil__acciones perfil__acciones--final">
          <Boton type="submit" disabled={!sirve || cambiar.isPending}>
            {cambiar.isPending ? "Cambiando…" : "Cambiar contraseña"}
          </Boton>
        </div>
      </form>
    </section>
  );
}
