---
type: reference
status: active
tags: [licencias, imagenes, beca]
created: 2026-07-08
related: [../DESIGN.md]
---

# Licencias de imagen

Registro de cada imagen que no es dibujada a código (ver `DESIGN.md` § Fotografía).
Obligatorio mantener al día: es lo que justifica ante el jurado de la beca que las
imágenes son de uso legítimo.

## app/ui/assets/picos-de-europa-cornisa.jpg

- **Uso**: banda fotográfica de la portada (`app/ui/views/inicio.py`), entre la
  demo de la pérgola y las granjas tipo.
- **Fuente**: Unsplash, foto de Hayffield L (@hayffield).
- **URL original**: https://unsplash.com/photos/a-herd-of-animals-grazing-on-a-lush-green-hillside-Pud6D2XHGG8
- **Licencia**: Unsplash License — uso comercial y no comercial libre, sin permiso
  necesario, sin atribución obligatoria. Texto completo: https://unsplash.com/license
- **Recorte**: crop paisaje 1200×800 vía parámetros imgix de la propia URL de origen
  (`fit=crop&crop=focalpoint`), sin edición adicional.
- **Motivo de la elección**: Picos de Europa, cornisa cantábrica — lugar real y
  reconocible de la zona del proyecto, no paisaje genérico. Sin ganado en el encuadre
  elegido a propósito: el croquis de código ya explica el mecanismo (pérgola + vacas);
  la foto aporta autenticidad de lugar, no repite el diagrama.
