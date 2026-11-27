import "./Marca.css";

import { LogoVitalia } from "./LogoVitalia";

type Propiedades = { tamano?: "grande" | "pequena"; conNombre?: boolean };

/** El logo de Vitalia (D-44). Grande en el ingreso, pequeño en los menús. */
export function Marca({ tamano = "pequena", conNombre = false }: Propiedades) {
  return (
    <span className={`marca marca--${tamano}`}>
      <LogoVitalia className="marca__logo" titulo={conNombre ? undefined : "Vitalia"} />
      {conNombre && <span className="marca__nombre">Vitalia</span>}
    </span>
  );
}
