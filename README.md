# Earth 2027 Civilizations

Mod para **Sid Meier's Civilization V** con las civilizaciones y los líderes actuales del mundo, unidades propias por país y una civilización de **España** liderada por Alberto Núñez Feijóo.

Parte de *Earth 2021 Civilizations* e incorpora las unidades de *Earth 2022 (v2)*.

## Contenido

- **Líderes actualizados** con nombres y fotografías actuales.
- **España (Feijóo)**, con unidades propias y modelos 3D repintados con marcas españolas:
  - **Armada:**
    - Fragata F-110 *Bonifaz* (F-111).
    - Fragata F-100 *Álvaro de Bazán* (F-101).
    - Fragata F-75 *Extremadura* (clase Baleares).
    - LHD *Juan Carlos I* (L-61).
    - Portaaviones *Príncipe de Asturias*.
    - Submarino S-81 *Isaac Peral*.
  - **Aire:** F-35B, Eurofighter, Harrier, EF-18.
  - **Tierra:** Leopardo 2E (modelo propio) y Boinas Verdes (MOE).
- **Nuevas civilizaciones:** Ucrania, Sudáfrica, Argelia y Palestina.
- **Unidades de Earth 2022** asignadas a cada país.

## Modelos 3D propios

Estos seis barcos, el carro Leopardo 2E y los aviones AV-8B+, EF-18M, Eurofighter C.16 y F-35B tienen modelos 3D generados por código para este mod (`tools/shipgen.py` y `tools/ships/`). Son vistas previas del modelo tal como está en el mod: desde proa, desde popa y de costado. Todos están hechos a partir de fotos, planos y datos publicados de las unidades reales.

### Fragata F-110 *Bonifaz* (F-111)

![F-111](docs/previews/F-111.png)

### Fragata F-100 *Álvaro de Bazán* (F-101)

![F-101](docs/previews/F-101.png)

### Fragata F-75 *Extremadura*

![F-75](docs/previews/F-75.png)

### LHD *Juan Carlos I* (L-61)

![L-61](docs/previews/L-61.png)

### Portaaviones R-11 *Príncipe de Asturias*

![R-11](docs/previews/R-11.png)

### Submarino S-81 *Isaac Peral*

![S-81](docs/previews/S-81.png)

### Carro de combate Leopardo 2E

![Leopardo 2E](docs/previews/Leopardo-2E.png)

### Avión AV-8B+ *Harrier II Plus*

![AV-8B](docs/previews/AV-8B.png)

### Avión EF-18M *Hornet*

![EF-18](docs/previews/EF-18.png)

### Avión Eurofighter *Typhoon* C.16

![C-16](docs/previews/C-16.png)

### Avión F-35B *Lightning II*

España no tiene este avión: los colores y las marcas de la Armada son hipotéticos.

![F-35B](docs/previews/F-35B.png)

## Requisitos

- Civilization V con las expansiones **Gods & Kings** y **Brave New World**. El mod usa las eras Atómica y de la Información.
- Opcional: el DLC *Civilization and Scenario Pack: Spain and Inca*. Si no lo tienes, todo funciona igual, salvo el mapa de fondo de la pantalla de carga de España.

## Instalación

1. Descarga el repositorio con **Code → Download ZIP** o con:
   ```
   git clone https://github.com/gallegomanuel8/Civilization-2027.git
   ```
2. Copia la carpeta **`Earth 2027 Civilizations (v 1)`** entera, sin cambiarle el nombre, a la carpeta `MODS` del juego. Copia solo esa carpeta; la carpeta `tools` no hace falta.

   | Sistema | Carpeta `MODS` |
   |---|---|
   | Windows | `Documentos\My Games\Sid Meier's Civilization 5\MODS` |
   | Linux (Steam con Proton) | `~/.local/share/Steam/steamapps/compatdata/8930/pfx/drive_c/users/steamuser/Documents/My Games/Sid Meier's Civilization 5/MODS` |
   | Linux (versión nativa) | `~/.local/share/Aspyr/Sid Meier's Civilization 5/MODS` |
   | macOS | `~/Documents/Aspyr/Sid Meier's Civilization 5/MODS` |

   Si la carpeta `MODS` no existe, abre una vez el menú **Mods** del juego y ciérralo, o créala a mano.

   Debe quedar así: `MODS/Earth 2027 Civilizations (v 1)/Earth 2027 Civilizations (v 1).modinfo`.
3. Abre el juego y entra en **Mods**.
4. Activa **Earth 2027 Civilizations**.
5. **Desactiva** *Earth 2021 Civilizations* y *Earth 2022* si los tienes instalados. Comparten civilizaciones y unidades y entran en conflicto con este mod.
6. Pulsa **Siguiente → Partida individual → Configurar partida** y elige la civilización.

### Actualizar a una versión nueva

Borra la carpeta `Earth 2027 Civilizations (v 1)` de `MODS` y copia la nueva. Si el juego sigue mostrando contenido antiguo, borra también la caché:

- Windows: `Documentos\My Games\Sid Meier's Civilization 5\cache`
- Linux y macOS: la carpeta `cache` que está junto a `MODS`

## Problemas frecuentes

- **Las unidades aparecen como lanceros:** el juego no ha cargado el arte del mod. Comprueba que la carpeta está completa y que *Earth 2021* y *Earth 2022* están desactivados. Después borra la caché.
- **El mod no aparece en la lista:** el archivo `.modinfo` tiene que estar justo dentro de `MODS/Earth 2027 Civilizations (v 1)/`, no en una subcarpeta más.
- **Las partidas guardadas** con el mod solo se pueden cargar con el mod activado.

## Herramientas (`tools/`)

Son scripts en Python 3 para mantener el mod; no hacen falta para jugar. Algunos tienen rutas fijas de este equipo, así que hay que ajustarlas antes de usarlos en otro.

| Script | Para qué sirve |
|---|---|
| `repaint_units.py` | Genera los modelos españoles repintados en `Modelos personalizados/`. |
| `import_earth2022.py` | Importa y asigna las unidades de Earth 2022. |
| `gr2_retexture.py` | Lee y escribe modelos Granny `.gr2` (descompresor Oodle1 en Python). |
| `gr2_mesh.py` | Lee la geometría de los modelos y genera vistas previas. |
| `previews.py` | Genera las vistas previas del README en `docs/previews/`. |
| `update_md5.py` | Recalcula las sumas MD5 del `.modinfo` después de cambiar archivos. |
| `validate_mod.py` | Busca referencias rotas y filas duplicadas en el XML. |
| `sync_samba.py` | Copia el mod a una carpeta compartida de la red local. |

Dependencias: `pip install pillow numpy`.

## Créditos

- Mod base: *Earth 2021 Civilizations* (Alan) y *Earth 2022 (v2)*, con los recursos de sus autores: SMAN (WAW assets), DPurdy, Voltrock, Megamod y otros.
- Las fotos e imágenes de España tienen sus fuentes y licencias en `Earth 2027 Civilizations (v 1)/Spain (Feijoo)/CREDITOS.md`; las de las civilizaciones nuevas, en `Nuevas civilizaciones/CREDITOS.md`.
- `tools/gr2_retexture.py` es una adaptación a Python del código de opengr2 (MPL-2.0).

Es un mod de aficionado sin ánimo de lucro, sin relación con Firaxis ni 2K Games.
