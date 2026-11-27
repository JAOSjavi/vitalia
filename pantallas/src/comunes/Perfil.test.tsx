import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";

import { apiDeMentira, mostrar } from "../ayudas-de-prueba";
import { FORMULARIO } from "../historia-de-prueba";
import { Perfil } from "./Perfil";

const PACIENTE = {
  usuario_id: "u1",
  rol: "paciente",
  tipo_documento: "CC",
  numero_documento: "41652318",
  nombres: "Rosa Elena",
  apellidos: "Duarte",
  correo: "rosa@ejemplo.test",
  telefono: "3185550116",
  fecha_nacimiento: "1958-03-02",
  registro_profesional: null,
  identificacion: { sexo: null, ocupacion: null },
};

function api(extra: Record<string, { estado?: number; cuerpo?: unknown }> = {}) {
  return apiDeMentira({
    "GET /api/v1/yo/perfil": { cuerpo: PACIENTE },
    "GET /api/v1/yo/foto": { estado: 204 },
    "GET /api/v1/historia-clinica/formulario": { cuerpo: FORMULARIO },
    ...extra,
  });
}

test("lo que identifica la historia clínica se ve, pero se pide corregir en el consultorio", async () => {
  api();
  mostrar("/perfil", { "/perfil": <Perfil /> });

  const datos = await screen.findByRole("region", { name: "Mis datos" });
  expect(within(datos).getByText("Rosa Elena Duarte")).toBeInTheDocument();
  expect(within(datos).getByText("41652318")).toBeInTheDocument();
  expect(within(datos).getByText(/pídalo en el consultorio/)).toBeInTheDocument();
  expect(within(datos).queryByRole("textbox")).not.toBeInTheDocument();
});

test("cambiar el teléfono pide la contraseña y la envía con los datos", async () => {
  const pedidos = api({ "PUT /api/v1/yo/contacto": { estado: 204 } });
  mostrar("/perfil", { "/perfil": <Perfil /> });

  const datos = await screen.findByRole("region", { name: "Mis datos" });
  await userEvent.click(within(datos).getByRole("button", { name: "Cambiar teléfono o correo" }));
  const telefono = within(datos).getByLabelText("Teléfono");
  await userEvent.clear(telefono);
  await userEvent.type(telefono, "300 555 0199");
  await userEvent.click(within(datos).getByRole("button", { name: "Guardar" }));
  expect(await within(datos).findByText("Escriba su contraseña para confirmar")).toBeInTheDocument();

  await userEvent.type(within(datos).getByLabelText("Su contraseña, para confirmar"), "girasol2026");
  await userEvent.click(within(datos).getByRole("button", { name: "Guardar" }));

  expect(await within(datos).findByText("Sus datos quedaron guardados.")).toBeInTheDocument();
  const enviado = pedidos.find((p) => p.clave === "PUT /api/v1/yo/contacto");
  expect(enviado?.cuerpo).toEqual({
    telefono: "300 555 0199",
    correo: "rosa@ejemplo.test",
    contrasena: "girasol2026",
  });
});

test("la contraseña nueva muestra qué reglas cumple y solo se envía cuando las cumple todas", async () => {
  const pedidos = api({ "PUT /api/v1/yo/contrasena": { estado: 204 } });
  mostrar("/perfil", { "/perfil": <Perfil /> });

  const seccion = await screen.findByRole("region", { name: "Contraseña" });
  const boton = within(seccion).getByRole("button", { name: "Cambiar contraseña" });
  await userEvent.type(within(seccion).getByLabelText("Contraseña actual"), "girasol2026");
  await userEvent.type(within(seccion).getByLabelText("Contraseña nueva"), "x41652318");
  expect(within(seccion).getByText("Sin su número de documento")).toHaveTextContent("falta");
  expect(boton).toBeDisabled();

  await userEvent.clear(within(seccion).getByLabelText("Contraseña nueva"));
  await userEvent.type(within(seccion).getByLabelText("Contraseña nueva"), "margarita2027");
  await userEvent.type(within(seccion).getByLabelText("Repita la contraseña nueva"), "margarita2027");
  await userEvent.click(boton);

  expect(await within(seccion).findByText(/Se cerraron sus otras sesiones/)).toBeInTheDocument();
  const enviado = pedidos.find((p) => p.clave === "PUT /api/v1/yo/contrasena");
  expect(enviado?.cuerpo).toEqual({ actual: "girasol2026", nueva: "margarita2027" });
});
