import "./Marca.css";

type Propiedades = { tamano?: "grande" | "pequena"; conNombre?: boolean };

// La marca es la del médico (D-42, opción A): el rombo JL y su nombre. Vitalia queda solo como
// nombre del sistema en la pestaña del navegador.
export const NOMBRE_DE_LA_MARCA = "Jaime Lozano";

/** El logo del consultorio. Grande en el ingreso, pequeño en los menús. */
export function Marca({ tamano = "pequena", conNombre = false }: Propiedades) {
  return (
    <span className={`marca marca--${tamano}`}>
      <img
        src="/marca/logo-jl.svg"
        alt={conNombre ? "" : NOMBRE_DE_LA_MARCA}
        className="marca__logo"
        width={tamano === "grande" ? 64 : 40}
        height={tamano === "grande" ? 64 : 40}
      />
      {conNombre && <span className="marca__nombre">{NOMBRE_DE_LA_MARCA}</span>}
    </span>
  );
}
