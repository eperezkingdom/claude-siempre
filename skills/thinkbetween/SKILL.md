---
name: thinkbetween
description: Úsalo cuando el usuario escriba «@thinkbetween» seguido de un problema, una decisión o una idea. Claude, GPT y Gemini lo resuelven por separado, se critican entre sí y firman una sola conclusión que sirve de base para ejecutar.
---

# @thinkbetween: tres IA piensan, se corrigen y firman

Guion: `consejo.py`, junto a este archivo (`pensar`, `mesa` y `firmar`). Usted dirige y redacta; en `pensar`, la voz de Claude corre aparte, en limpio, para que esta conversación no la incline.

**Dos formas.** Crear algo (producto, campaña, nombre): **mesa**, donde usted también opina. Decidir entre opciones ya planteadas: **a ciegas**.

## Mesa
1. Cree una carpeta con `problema.md`: el encargo, los hechos comprobados con su fuente, las restricciones y lo ya descartado con su razón.
2. Escriba su propuesta en `yo.md` **antes** de leer las otras y corra `python consejo.py mesa <carpeta>`. La primera ronda es a ciegas; después todos leen `acta.md` y se contestan por el nombre.
3. Entre ronda y ronda, compruebe con datos reales lo que esté en discusión y llévelo al siguiente `yo.md`.
4. Opine, ceda y retire su idea si el dato la tumba. Tres o cuatro rondas; pare cuando nadie aporte algo nuevo.
5. Escriba `conclusion.md` y corra `firmar <carpeta>`: firman GPT y Gemini.

## A ciegas
1. **Arme `problema.md`** igual. Ponga la idea del usuario como hipótesis que se puede cambiar, sin decir cuál prefieren él ni usted.
2. **`pensar <carpeta>`.** Lea los `r2_*.md`. No abra `voces.json` todavía: juzgue el argumento, no la marca.
3. **Compruebe usted** el dato que las voces marquen como decisivo. Que coincidan no lo vuelve cierto. Es el paso que más mejora la conclusión.
4. **Escriba `conclusion.md`:** decisión, qué se comprobó, qué se hace en orden, cómo se mide, cuándo se para y qué desacuerdo queda. No promedie: elija y diga por qué.
5. **`firmar <carpeta>`.** Ante un OBJETO de fondo, corrija y firme una vez más, o déjelo escrito como desacuerdo. Máximo dos firmas.
6. **Respuesta corta:** la conclusión, qué cambió gracias al debate, quién no estuvo de acuerdo y en qué, y el primer paso.

El problema se envía a tres empresas distintas. No incluya claves ni datos de clientes, y pregunte antes de mandar información reservada.
Si una voz falla, siga con dos y dígalo. Para una pregunta simple o un dato que se puede consultar, no use esto: conteste.
