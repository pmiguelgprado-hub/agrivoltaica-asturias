# PRODUCT.md

register: product

## Product purpose

**CERA — Comunidades Energéticas Rurales Agroganaderas.** Plataforma SaaS de estudio y
gestión de agrivoltaica ganadera en la cornisa cantábrica. Estima, con datos PVGIS
reales de cualquier ubicación, cuánto ahorra una granja instalando placas elevadas
sobre el pasto (pérgola ~4 m) manteniendo el uso ganadero del suelo; y gestiona la
comunidad: cartera de granjas con estados tipo CRM, cuadro de mando económico tipo
Power BI y exportación en los formatos de importación de CRM/ERP de mercado
(HubSpot/Odoo/Holded). Genera una memoria imprimible con todas las cifras, su fuente y
su fundamento teórico (defendible con contenidos de MUII/grado —
`docs/fundamentos-muii.md`).

## Users

1. **Ganadero/a asturiano** (50-70 años, poca soltura digital): entra por el Resumen,
   necesita español llano, texto grande, cinco cifras claras y una frase-veredicto.
2. **Técnico / evaluador** (ingeniero, jurado de convocatoria): entra por Recurso,
   Economía y Doble uso; espera rigor (PVGIS citado, PR, LCOE, LER, THI, sensibilidad)
   y desconfía de números sin fuente.
3. **Gestor de comunidad / cooperativa**: entra por Cartera y Cuadro de mando; sigue
   varias granjas a la vez y se lleva los datos a su CRM/ERP.

Accesibilidad híbrida: Resumen accesible; ventanas profundas técnicas y densas.

## Brand / tone

- Rural asturiano digno, no folclórico. Profesional de ingeniería, cercano en el Resumen.
- Español de España, tuteo. Decimales españoles (coma decimal, punto de miles).
- Cada número con su fuente o su regla de cálculo. Nada "de memoria".
- Sin emojis, sin imágenes de stock, sin anglicismos gratuitos en las vistas accesibles.

## Anti-references

- El look "enterprise dashboard" genérico (It-8, rechazado): rejilla uniforme de KPIs
  y gráficas amontonadas sin jerarquía.
- SaaS-cream / hero-metric con gradientes. Panel de control de eléctrica comercial.
- Cualquier rastro de redacción-plantilla IA: em dashes, regla de tres, promesas vacías.

## Strategic principles

- Una gráfica protagonista por ventana; el resto la apoya.
- El usuario mete sus datos (precio, consumo, ubicación); la app da referencias oficiales
  citadas como punto de partida, nunca las impone.
- El cálculo vive en `app/core/` (testeado); la UI solo renderiza.
