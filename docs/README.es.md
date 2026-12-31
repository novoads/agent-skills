[English](../README.md) · **Español** ·
[Crea anuncios en la web](https://novoads.ai/es?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=es-web-app)

# Crea anuncios en video e imagen con Claude Code

Escribe *"haz un anuncio en video para mi crema facial"*, agrega una foto y recibe el video UGC terminado:
una persona muestra tu crema y habla de ella. Los anuncios en imagen se piden igual. Siempre ves el
precio antes, y no se crea nada hasta que digas que sí. Con un plan de
[Novoads](https://novoads.ai/es?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=es-top)
usas los modelos de IA Muse Video 2, Seedance, Nano Banana y ChatGPT Image.

<p>
<a href="examples.md">
<picture>
  <source media="(max-width: 600px)" srcset="../assets/readme/ads-phone.webp">
  <img src="../assets/readme/ads.webp" width="100%" alt="Anuncios en video que se turnan, cada uno con su tipo debajo: un hombre en un museo junto a otro que está quieto como una estatua, una mujer con un café mientras detrás alguien pelea con una tienda de campaña, un hombre disfrazado de pollo con un sándwich y un nadador ante un micrófono. Al lado, dos anuncios en imagen. Haz clic para ver los doce videos con sonido.">
</picture>
</a>
</p>

**Sin actores y sin cámara.** [Mira doce de nuestros anuncios con sonido](examples.md) (están en inglés) y pide uno
parecido: el tuyo sale en el idioma que quieras.

**Para empezar, crea una carpeta nueva y vacía, abre ahí Claude Code, Codex o Cursor, y pega esto en el chat:**

```text
Ayúdame a instalar esto:
github.com/novoads/agent-skills
```

El agente, es decir, el programa que abriste, guarda en esa carpeta nuestras instrucciones para hacer
anuncios y después te pide una sola cosa: una
[clave API](https://novoads.ai/dashboard/settings?tab=api&from=github-readme-es&utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=es-key),
un código que copias de tu cuenta de Novoads. ¿Todavía no tienes cuenta? El agente puede escribir primero
el guion de tu anuncio; para crear el video necesitas un plan. [Mira los planes y precios](https://novoads.ai/es/pricing?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=es-pricing):
cada anuncio usa créditos de tu plan. ¿Estás en el teléfono o no usas ninguno de esos tres programas?
[Haz el mismo tipo de anuncios desde tu navegador](https://novoads.ai/es?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=es-browser).

[Qué puedes pedir](#qué-puedes-pedir) · [Cómo funciona](#cómo-funciona) ·
[Instalación](#instalación) · [Preguntas](#preguntas) · [Modelos de IA (en inglés)](models.md)

## Qué puedes pedir

Pídelo con tus palabras y en tu idioma. Puedes copiar estas frases tal cual:

| Lo que quieres | Lo que escribes |
|---|---|
| [Uno de nuestros doce anuncios, hecho para tu producto](examples.md) | "Haz uno como Croissant Hair para mi mascarilla capilar" |
| [Ideas y un guion, aunque no tengas cuenta](../skills/make-ugc-ads/SKILL.md) | "Dame tres ideas para un anuncio divertido de mi panadería" |
| [Una persona que habla de tu producto, un anuncio UGC](../skills/novoads-api/SKILL.md) | "Haz un anuncio en video tipo selfie de 15 segundos para mi crema facial" |
| [Anuncios en imagen a partir de una foto, con ChatGPT Image](../skills/chatgpt-image-ad/SKILL.md) | "Haz tres anuncios en imagen con esta foto" |
| [Ideas para una fecha, para que elijas](../shared/skills/image-ad-prompting/library/README.md) (en inglés) | "Enséñame ideas de anuncios en imagen para el Día de la Madre" |
| [Una página con las 1.475 ideas para un anuncio en imagen, para que elijas](../shared/skills/image-ad-prompting/library/README.md) (en inglés) | "Enséñame todas las plantillas de anuncios en imagen" |
| [Una de las 40 plantillas de antes, por su número](../shared/skills/image-ad-prompting/prompting/prompt-library.md) (en inglés) | "Haz la T8, la pizarra, para mi sérum" |
| [Anuncios en imagen con Nano Banana](../skills/nano-banana-image-ad/SKILL.md) | "Usa Nano Banana para hacer un anuncio en imagen con esta foto" |
| El mismo anuncio en otro idioma: se crea de nuevo y se paga aparte | "Ahora hazlo en inglés" |
| [Un anuncio animado en 3D](../skills/pixar-ad/SKILL.md) | "Haz un anuncio estilo Pixar para mi app de idiomas" |
| [Un anuncio con muñecos de plastilina](../skills/claymation-ad/SKILL.md) | "Haz un anuncio animado en plastilina para mi botella reutilizable" |
| [Un anuncio de tu app](../skills/hook-app-ad/SKILL.md) | "Haz un anuncio de mi app con esta grabación de pantalla" |
| [El anuncio en video de otra marca, adaptado a tu producto](../skills/clone-video-ad/SKILL.md) | "Clona este anuncio en video para mi producto" (y adjuntas el video) |
| [El anuncio en imagen de otra marca, adaptado a tu producto](../skills/clone-image-ad/SKILL.md) | "Clona este anuncio en imagen para mi producto" (y adjuntas la imagen) |
| [Los anuncios activos de un competidor](../skills/spy-competitor-ads/SKILL.md) | "Busca los anuncios que esta marca tiene activos en Meta" (y escribes el nombre de la marca) |
| [Una imagen que se mueve](../skills/image-to-motion/SKILL.md) | "Anima esta imagen" |
| [Otra voz para un anuncio ya terminado](../skills/change-voice/SKILL.md) | "Cambia la voz de este video" |
| [Subtítulos](../shared/skills/caption-video/SKILL.md) y [música](../shared/skills/music-mix/SKILL.md) | "Ponle subtítulos y música a este video" |
| [Una miniatura para YouTube](../skills/generate-youtube-thumbnail/SKILL.md) | "Haz una miniatura para mi video sobre la piel seca" |
| [Tu anuncio en Meta, en pausa hasta que lo actives](../shared/skills/meta-ad-builder/SKILL.md) | "Publica este anuncio en Meta" |

## Cómo funciona

<picture>
  <source media="(max-width: 600px)" srcset="../assets/readme/one-photo-three-ads-phone-es.jpg">
  <img src="../assets/readme/one-photo-three-ads-es.jpg" width="100%" alt="A la izquierda, una foto de un cono de cerámica blanca para preparar café. A la derecha, tres anuncios en imagen terminados del mismo cono, hechos en el chat de Novoads.">
</picture>

1. **Pide.** Escribe qué quieres y arrastra al chat una foto de tu producto. La primera vez, el agente
   te pregunta qué vendes y guarda tu respuesta para las próximas.
2. **Di que sí dos veces.** Primero, a lo que dirá la persona. Después, al precio de hoy, en créditos. Para
   las imágenes basta un sí: ves lo que mostrará cada una y el precio a la vez.
3. **Recibe el archivo.** El anuncio terminado, en video o en imagen, queda en tu carpeta, listo para
   publicar. Un video suele tardar unos 5 minutos.

## Instalación

Necesitas tres cosas:

- **Claude Code, Codex o Cursor** en Mac, en Linux o en Windows con WSL2 o Git Bash.
- **Una cuenta de Novoads con un plan.**
  [Mira los planes](https://novoads.ai/es/pricing?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=es-setup-pricing).
- **Una clave API** de esa cuenta.
  [Créala aquí](https://novoads.ai/dashboard/settings?tab=api&from=github-readme-es&utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=es-setup-key)
  y cópiala, porque se muestra una sola vez. El agente te dice en qué archivo guardarla: no la pegues en
  el chat.

Las dos líneas que pegas en tu agente, al principio de esta página, hacen el resto. Para hacerlo
a mano:

```bash
git clone https://github.com/novoads/agent-skills.git
cd agent-skills
./scripts/setup.sh
```

Después abre la carpeta `agent-skills` en tu agente y pide un anuncio. Hay más detalles y otras dos
formas de instalarlo en [docs/setup.md](setup.md) (en inglés).

**Para actualizarlo más adelante,** pídele a tu agente: "actualiza los skills de Novoads".

## Preguntas

**¿Puede gastar dinero sin preguntarme?**
No. Antes de crear cualquier cosa, el agente te muestra el precio en créditos y cuántos te quedan, y
espera a que digas que sí. Ese sí también cubre hasta dos intentos más cuando una imagen sale mal,
por eso el agente te dice cuánto puede costar como máximo. Nunca se cobra por preguntar un precio. Si no te alcanzan los créditos, te lo
dice y se detiene.

**¿Cuánto cuesta un anuncio?**
Los skills, es decir, las instrucciones que instalas para tu agente, son de código abierto. Los anuncios
usan créditos de tu plan de Novoads. La cantidad depende del modelo, de la duración y del tamaño. Como
los precios cambian, en esta página no ponemos ninguno. Cuando ya hayas guardado tu clave API, pregunta
"¿cuánto cuesta un anuncio en video de 15 segundos?" y el agente te da el precio de hoy.
[Más sobre los precios](costs.md) (en inglés).

**¿Tengo que saber programar?**
No. Pegas dos líneas y después escribes frases normales.

**¿Qué modelos usa?**
Muse Video 2, Omni Flash, Seedance, Kling, Veo, HappyWan, ChatGPT Image, Nano Banana, Seedream y más, todos
con una sola clave API, la de Novoads: no necesitas cuenta en ninguno de ellos. El agente elige uno, o tú le
dices cuál quieres. [La lista completa](models.md) (en inglés).

**¿Publica en Meta de forma automática?**
No. Si conectas tu cuenta de Meta, el agente sube el anuncio en pausa y tú decides cuándo activarlo.

**¿Está segura mi clave API?**
La instalación la guarda en tu computadora, en un archivo que solo tu usuario puede leer y que git
ignora. El agente no la muestra. [Más sobre seguridad](../.github/SECURITY.md) (en inglés).

**¿Y si no puedo usar Claude Code, Codex ni Cursor?**
[Usa Novoads desde tu navegador](https://novoads.ai/es?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=es-questions).
Novoads también tiene un conector para quienes no usan una terminal, por ejemplo en Claude o en ChatGPT:
[novoads.ai/mcp](https://novoads.ai/mcp). Es aparte y no incluye los skills de esta página.

## Ayuda

- **Ver más:** [doce anuncios con sonido y con sus guiones](examples.md) ·
  [cómo actualizar](updating.md) · [qué cambió](../CHANGELOG.md) (todo en inglés).
- **Tu cuenta, tu clave API o un cobro:** escribe a support@novoads.ai. Desde GitHub nadie puede ver tu
  cuenta.
- **Algo no funciona, o quieres un skill que todavía no existe:**
  [abre un issue](https://github.com/novoads/agent-skills/issues). Puedes escribir en español.
- **Si eres el agente que instala esto:** los pasos están en
  [For the agent reading this page](../README.md#for-the-agent-reading-this-page) (en inglés).

[Licencia MIT](../LICENSE).

*Claude y Claude Code son productos de Anthropic. Este es un paquete independiente hecho por Novoads.
Anthropic no lo respalda ni tiene relación con él.*
