"""
ui/help_es.py

Texto de ayuda en español para el menú de ayuda de la interfaz (traducción de ui/help_text.py).
Las anclas (primera columna de SECTIONS) son idénticas en todos los idiomas.
"""

from __future__ import annotations

SECTIONS = [
    ("was", "¿Qué hace el programa?"),
    ("schnellstart", "Inicio rápido"),
    ("scan", "¿Qué se analiza?"),
    ("erkennung", "¿Cómo se reconoce una entrada como «huérfana»?"),
    ("score", "La puntuación"),
    ("zusatz", "Registro de paquetes y fecha de modificación"),
    ("stufen", "Niveles: Confirmado, Probable, Poco claro"),
    ("kategorien", "Categorías"),
    ("oberflaeche", "La interfaz"),
    ("pruefen", "Verificar entradas (Verificar...)"),
    ("schutz", "Protección, lista blanca y lista negra"),
    ("loeschen", "Eliminar y restaurar"),
    ("config", "Archivo de configuración"),
    ("konsole", "Modos de consola"),
    ("grenzen", "Límites y precauciones"),
    ("pakete", "Paquetes huérfanos"),
    ("faq", "Preguntas frecuentes"),
]


HELP_HTML = """
<h1>orphan-detector - Ayuda</h1>

<p>
<a href="#was">¿Qué hace el programa?</a> &middot;
<a href="#schnellstart">Inicio rápido</a> &middot;
<a href="#scan">¿Qué se analiza?</a> &middot;
<a href="#erkennung">Reconocimiento</a> &middot;
<a href="#score">Puntuación</a> &middot;
<a href="#zusatz">Registro de paquetes</a> &middot;
<a href="#stufen">Niveles</a> &middot;
<a href="#kategorien">Categorías</a> &middot;
<a href="#oberflaeche">Interfaz</a> &middot;
<a href="#pruefen">Verificar</a> &middot;
<a href="#schutz">Protección</a> &middot;
<a href="#loeschen">Eliminar / Restaurar</a> &middot;
<a href="#config">Configuración</a> &middot;
<a href="#konsole">Consola</a> &middot;
<a href="#grenzen">Límites</a> &middot;
<a href="#pakete">Paquetes</a> &middot;
<a href="#faq">FAQ</a>
</p>

<hr>

<a name="was"></a>
<h2>¿Qué hace el programa?</h2>
<p>
Cuando desinstalas un programa, sus ajustes, cachés y datos
suelen quedarse en el directorio personal - por ejemplo en
<code>~/.config</code>, <code>~/.cache</code> o <code>~/.local/share</code>.
Estos restos se llaman <b>entradas huérfanas</b> (ingl. <i>orphans</i>).
Ocupan espacio y hacen que las carpetas sean difíciles de abarcar. No se trata
<b>de</b> <i>paquetes</i> huérfanos (como con <code>pacman -Qdt</code>), sino de
archivos y carpetas de tu directorio personal.
</p>
<p>
<b>orphan-detector</b> busca justamente estos restos. El programa compara los
nombres de las carpetas y archivos de tus directorios de usuario con todo lo que está
instalado en tu sistema y asigna a cada entrada una <b>puntuación</b> que indica
lo probable que es que sea huérfana. Después puedes revisar los
resultados, filtrarlos, seleccionarlos y <b>moverlos a la papelera</b>
- nada se elimina definitivamente y todo puede restaurarse.
</p>
<p>
Importante: el programa <b>adivina</b> a partir de los nombres. No conoce el contenido
de las carpetas y no sabe si aún las necesitas. Tú decides qué se
elimina. Lee también la sección
<a href="#grenzen">Límites y precauciones</a>.
</p>

<a name="schnellstart"></a>
<h2>Inicio rápido</h2>
<ol>
<li>Haz clic en <b>Analizar</b> a la derecha. El análisis no se inicia automáticamente. Se ejecuta
    en segundo plano, la interfaz sigue siendo utilizable y la barra de progreso
    muestra el estado.</li>
<li>Tras el análisis, los resultados aparecen en la tabla, ordenados por
    nivel (<b>Huérfano confirmado</b>, <b>Probable</b>, <b>Poco claro</b>) y puntuación.
    Con el cuadro de selección <b>Mostrar</b> decides qué niveles son visibles,
    con el cuadro de búsqueda filtras por nombre.</li>
<li>Haz clic en una entrada. En el campo de detalles de la derecha ves el tamaño, el número de
    archivos, la última modificación y por qué se valoró así la entrada. Si tienes
    dudas, <b>Verificar entrada...</b> examina la entrada a fondo.</li>
<li>Marca en la primera columna las entradas que deben desaparecer - o usa
    <b>Seleccionar todo lo visible</b>.</li>
<li>Haz clic en <b>Eliminar (a la papelera)</b>, revisa la lista en el
    diálogo de confirmación y confirma.</li>
<li>Si te has equivocado: <b>Papelera / Restaurar</b> devuelve las
    entradas a su ubicación original.</li>
</ol>

<a name="scan"></a>
<h2>¿Qué se analiza?</h2>
<p>Solo se analizan las carpetas en las que los programas guardan sus ajustes, cachés
y datos (las ubicaciones estándar XDG; siguen las variables de entorno
<code>XDG_CONFIG_HOME</code>, <code>XDG_CACHE_HOME</code>,
<code>XDG_DATA_HOME</code> y <code>XDG_STATE_HOME</code>, si están definidas).
Tus propios archivos - por ejemplo <code>~/Downloads</code>,
<code>~/Documents</code> o <code>~/Pictures</code> - <b>no</b> se
analizan y nunca se proponen:</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Carpeta (predeterminada)</th><th>Categoría</th></tr>
<tr><td><code>~/.config</code></td><td>config</td></tr>
<tr><td><code>~/.cache</code></td><td>cache</td></tr>
<tr><td><code>~/.local/share</code></td><td>data</td></tr>
<tr><td><code>~/.local/state</code></td><td>state</td></tr>
<tr><td><code>~/.var/app</code></td><td>flatpak</td></tr>
<tr><td><code>~/snap</code></td><td>snap</td></tr>
</table>
<p>Además se analizan las carpetas de datos de las <b>aplicaciones Flatpak</b>
(<code>~/.var/app</code>, una carpeta por ID de aplicación) y de los <b>paquetes Snap</b>
(<code>~/snap</code>, una carpeta por nombre de paquete). Aquí solo cuenta la
<b>comparación exacta</b>: si la aplicación o el paquete ya no está instalado,
la carpeta es un resto (nivel «Huérfano confirmado»); si está instalado, la
carpeta no se muestra en absoluto. Si la consulta de <code>flatpak</code> o
<code>snap</code> falla, el programa no propone nada para estas carpetas.</p>
<p>Se aplica lo siguiente:</p>
<ul>
<li><b>Solo el nivel superior.</b> Cada entrada directa de una carpeta de análisis
    (por ejemplo <code>~/.config/vlc</code>) se considera <i>una</i> unidad
    y se valora por su propio nombre. El contenido no se desglosa en
    archivos individuales - solo se calculan el tamaño y el número de archivos.</li>
<li><b>Los enlaces simbólicos se omiten.</b></li>
<li>Las entradas llamadas <code>.git</code>, <code>__pycache__</code>,
    <code>.cache</code> y <code>.tmp</code> se ignoran.</li>
<li>Los datos propios del programa (<code>orphan-detector</code>, también la antigua
    carpeta <code>orphan-cleaner</code>) y la
    papelera del sistema (<code>Trash</code>) nunca se proponen.</li>
<li>Cada análisis valora de nuevo todas las entradas. Una carpeta huérfana
    no desaparece, por tanto, solo porque no haya cambiado desde el último análisis.</li>
</ul>

<a name="erkennung"></a>
<h2>¿Cómo se reconoce una entrada como «huérfana»?</h2>
<p>
Primero el programa reúne lo que está instalado en tu sistema:
</p>
<ul>
<li>Los <b>paquetes</b> del gestor de paquetes de la distribución (<code>pacman</code> en Arch, <code>dpkg</code> en Debian/Ubuntu, <code>rpm</code> en Fedora/openSUSE), además de las
    <b>aplicaciones Flatpak</b> y los <b>paquetes Snap</b>, si estas herramientas
    están presentes.</li>
<li>Las <b>entradas de escritorio</b> (archivos <code>.desktop</code> cuyo programa aún
    existe) de
    <code>/usr/share/applications</code>, <code>/usr/local/share/applications</code>,
    las carpetas de exportación de Flatpak y <code>~/.local/share/applications</code>. De
    ellas se leen el nombre visible, el nombre del archivo y el programa que realmente se inicia
    (línea <code>Exec=</code>). Así se reconoce, por ejemplo, que el
    paquete <code>code</code> pertenece a la carpeta <code>~/.config/Code</code>.</li>
<li>Los <b>archivos ejecutables</b> de todas las carpetas de la variable <code>PATH</code>.</li>
<li><b>Archivos AppImage</b> (<code>*.AppImage</code>) en las carpetas habituales:
    <code>~/Applications</code>, <code>~/AppImages</code>, <code>~/Apps</code>,
    <code>~/Downloads</code>, <code>~/Desktop</code>, <code>~/bin</code>,
    <code>~/.local/bin</code>, <code>/opt</code> y la carpeta de destino de
    AppImageLauncher (cada una con un nivel de subcarpetas; más carpetas mediante
    <code>appimage_dirs</code> en el <a href="#config">archivo de configuración</a>).
    Del nombre del archivo se lee el nombre del programa sin versión ni arquitectura:
    <code>Obsidian-1.5.3-x86_64.AppImage</code> corresponde a la carpeta
    <code>~/.config/obsidian</code>. Un AppImage existente cuenta como
    programa instalado.</li>
</ul>
<p>
Después el nombre de cada entrada encontrada se <b>normaliza</b>
(minúsculas, sin guiones, guiones bajos, puntos ni espacios) y
se comprueba en este orden:
</p>
<ol>
<li><b>Coincidencia exacta</b> con un paquete, una aplicación Flatpak, una
    entrada de escritorio, un archivo ejecutable o un alias → la entrada
    <b>sigue en uso con seguridad</b>.</li>
<li><b>Carpeta del fabricante</b>: algunos programas guardan datos con el nombre del
    fabricante (por ejemplo <code>mozilla</code> para Firefox o
    Thunderbird, <code>google</code> para Chrome, <code>jetbrains</code> para los
    IDE de JetBrains). Una pequeña lista integrada asigna estos nombres a los
    programas; si uno de ellos está instalado, la carpeta se considera en
    uso.</li>
<li><b>Archivos del sistema KDE/Plasma</b>: los archivos de configuración conocidos de
    la interfaz Plasma (por ejemplo <code>kdeglobals</code> o
    <code>kwinrc</code>) se consideran en uso - pero solo si Plasma
    está realmente instalado.</li>
<li><b>Carpeta conocida del sistema/escritorio</b>: carpetas como <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code> o <code>pulse</code> forman parte de
    la infraestructura y nunca se proponen.</li>
<li><b>Archivos KDE <code>&lt;programa&gt;rc</code> y
    <code>&lt;programa&gt;staterc</code></b>: programas como la calculadora o el
    editor de texto guardan ajustes y estado de la ventana en archivos como
    <code>kcalcrc</code> o <code>kcalcstaterc</code>. Si el programa correspondiente
    (aquí <code>kcalc</code>) está instalado, el archivo se considera en uso.</li>
<li><b>Coincidencia de parte del nombre</b>: si el nombre de un paquete instalado está contenido en el
    nombre de la carpeta (o al revés), también cuenta como coincidencia segura. Para ello
    los nombres deben tener al menos 6 caracteres, de modo que nombres cortos como
    <code>at</code> no se «encuentren» por error en nombres ajenos.</li>
<li><b>Similitud (fuzzy)</b>: si nada de esto se aplica, se calcula la similitud
    del nombre con todos los paquetes instalados. Un nombre parecido es
    un indicio, pero no una prueba - por eso solo reduce la puntuación.</li>
</ol>
<p>
Las entradas con coincidencia segura (1 a 6) <b>no se muestran en absoluto</b>,
porque está demostrado que siguen en uso. La tabla contiene solo
candidatos para los que no se encontró ninguna asignación de este tipo.
</p>

<a name="score"></a>
<h2>La puntuación</h2>
<p>
La puntuación va de <b>0 a 100</b> y significa: <i>¿cuán seguro está el
programa de que la entrada es huérfana?</i>
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Puntuación</th><th>Significado</th></tr>
<tr><td><b>100</b></td><td>Nada en el sistema hace referencia a este nombre y
    tampoco se parece a ningún paquete instalado. Muy probablemente un
    verdadero resto.</td></tr>
<tr><td><b>75</b></td><td>Similitud débil con un paquete instalado
    (similitud de nombre desde el 75 %).</td></tr>
<tr><td><b>50</b></td><td>Similitud media (desde el 85 %) - podría pertenecer a un
    programa instalado.</td></tr>
<tr><td><b>20</b></td><td>Similitud alta (desde el 92 %) - probablemente solo otra
    grafía de un programa instalado.</td></tr>
<tr><td><b>0</b></td><td>Coincidencia segura - no se muestra.</td></tr>
</table>
<p>
Cuanto mayor es la puntuación, con más tranquilidad puedes quitar la entrada. En valores
intermedios merece la pena mirar con atención el campo de detalles antes de eliminar algo.
Además intervienen el <b>registro de paquetes</b> y la <b>fecha de modificación</b>:
un paquete demostrado como desinstalado sube la puntuación, una carpeta modificada recientemente
la baja - detalles en la sección
<a href="#zusatz">Registro de paquetes y fecha de modificación</a>. Los valores indicados arriba
valen para la mera comparación de nombres.
</p>
<p>
<b>La puntuación ordena, el nivel decide:</b> no tienes que ajustar ningún umbral.
A partir de la puntuación y de otras comprobaciones, el programa deduce automáticamente
un <a href="#stufen">nivel</a> (Huérfano confirmado / Probable / Poco claro).
La puntuación sigue visible como columna y ordena dentro del nivel.
</p>

<a name="zusatz"></a>
<h2>Registro de paquetes y fecha de modificación</h2>
<p>
La comparación de nombres por sí sola es solo una suposición. Por eso el programa
recurre, después de la comparación, a dos indicios más que modifican la puntuación. Ambos
actúan solo sobre entradas que no se han asignado ya con seguridad a un programa
instalado.
</p>
<h3>1. El registro de paquetes (prueba de una desinstalación)</h3>
<p>
El registro de paquetes de la distribución (Arch: <code>/var/log/pacman.log</code>, Debian/Ubuntu: <code>/var/log/dpkg.log</code> y archivos rotados, openSUSE: <code>/var/log/zypp/history</code>, Fedora: <code>/var/log/dnf.rpm.log</code>) registra cada instalación y eliminación
de paquetes. Si una carpeta tiene el nombre de un paquete que, según el registro, fue <b>eliminado
por última vez</b> y hoy no está instalado (también variantes como
<code>foo-bin</code> o <code>foo-git</code> para una carpeta <code>foo</code>, y en
los archivos KDE el nombre sin <code>rc</code>/<code>staterc</code>: <code>kjotsstaterc</code>
pertenece al paquete <code>kjots</code>), esa es
una prueba directa de un resto:
</p>
<ul>
<li>La puntuación se eleva a <b>al menos 90</b> - pero solo si no es
    ya muy baja (por debajo de 51). Un nombre muy parecido al de un paquete
    <i>instalado</i> puede indicar un paquete renombrado; en ese caso el
    programa se mantiene cauto.</li>
<li>En el campo de detalles aparece el motivo, por ejemplo
    «Desinstalado según el registro de paquetes: foo-bin (2026-03-05)».</li>
<li>Con la misma puntuación, los restos confirmados aparecen más arriba en la tabla.</li>
</ul>
<p>
Si falta el registro o no es legible, el programa trabaja como antes solo con la
comparación de nombres.
</p>
<h3>2. La fecha de modificación (rebaja de las carpetas modificadas recientemente)</h3>
<p>
Una carpeta en la que se ha escrito recientemente probablemente aún la usa
algo - por ejemplo un programa que instalaste a mano y que el
programa no conoce. Lo que cuenta es el <b>archivo más reciente de la carpeta</b>, no solo la fecha de
la propia carpeta:
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Última modificación</th><th>Descuento de la puntuación</th></tr>
<tr><td>en los últimos 7 días</td><td>-40</td></tr>
<tr><td>en los últimos 30 días</td><td>-25</td></tr>
<tr><td>en los últimos 90 días</td><td>-10</td></tr>
<tr><td>hace más tiempo</td><td>sin descuento</td></tr>
</table>
<p>
La puntuación nunca baja de 1, por lo que la entrada sigue visible con un
ajuste de visualización bajo. <b>Excepción:</b> si el registro de paquetes demuestra la
desinstalación y la carpeta no se modificó después, el descuento
no se aplica - la última modificación es entonces solo la última señal de vida del programa antes de la
desinstalación (etiqueta «Sin modificar desde la desinstalación»). Si la
carpeta se modificó <i>después</i> de la desinstalación, el descuento se aplica y el
campo de detalles lo indica.
</p>
<p>
La columna <b>Última modificación</b> usa la misma fecha. La fecha de acceso
(atime) no se usa a propósito: incluso el simple listado de una carpeta
- lo que este programa hace al analizar - puede actualizarla; después del
primer análisis todo parecería «recién usado».
</p>

<a name="stufen"></a>
<h2>Niveles: Confirmado, Probable, Poco claro</h2>
<p>
En lugar de un control numérico, el programa <b>asigna automáticamente cada candidato
a un nivel durante el análisis</b>. La clasificación usa la puntuación y, para los
candidatos restantes, comprueba además procesos en ejecución, archivos lanzadores y archivos de
configuración. El nivel aparece en color en la columna <b>Nivel</b>; la
<b>puntuación</b> se mantiene como columna y ordena las entradas dentro de un
nivel.
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Nivel</th><th>Significado</th></tr>
<tr><td><b>Huérfano confirmado</b></td><td>Existe una <b>prueba concreta</b> de un
    resto <i>y</i> nada indica uso. Las pruebas son: el registro de paquetes muestra la desinstalación; la aplicación Flatpak/Snap de una carpeta de datos ya no está instalada; una entrada de lanzador apunta a un programa que ya no
    existe; o los archivos de configuración nombran rutas del sistema que ya no
    existen.</td></tr>
<tr><td><b>Probable</b></td><td>Sin prueba firme, pero tampoco un programa instalado con
    nombre parecido (puntuación de al menos 80), no modificado
    recientemente, sin uso.</td></tr>
<tr><td><b>Poco claro</b></td><td>Indicios contradictorios: modificado en los últimos 30 días
    o después de la desinstalación, nombre parecido al de un
    programa instalado, en ejecución, o una entrada activa de inicio automático/servicio
    apunta a un programa existente.</td></tr>
</table>
<h3>Visualización y eliminación: el cuadro de selección «Mostrar»</h3>
<p>En la parte superior de la barra decides qué niveles ves:</p>
<ul>
<li><b>Solo restos confirmados</b> - lo más seguro.</li>
<li><b>Confirmados + probables</b> - predeterminado.</li>
<li><b>Todos los candidatos</b> - muestra también las entradas poco claras para que puedas revisarlas
    tú mismo.</li>
</ul>
<p>
La selección <b>también vale para eliminar</b>: lo que ves puede eliminarse;
las entradas de un nivel oculto se omiten y el programa
te lo indica en un aviso. El valor inicial procede del
<a href="#config">archivo de configuración</a> (<code>default_view</code>).
</p>
<h3>Qué se comprueba además</h3>
<ul>
<li><b>Archivos lanzadores</b> en <code>~/.config/autostart</code>,
    <code>~/.local/share/applications</code> y
    <code>~/.config/systemd/user</code>: cada lanzador nombra el programa que
    inicia. Si ya no existe, el propio lanzador es un resto y
    demuestra la desinstalación; estos lanzadores <b>ya no</b> cuentan como «programa
    instalado». Si el programa aún existe, eso apunta a uso
    (nivel Poco claro). Si el destino no puede valorarse con seguridad (envoltorios como
    <code>env</code> o <code>flatpak</code>, variables en la ruta), el lanzador no se
    cuenta ni a favor ni en contra de la entrada.</li>
<li><b>Procesos en ejecución</b> (solo los tuyos): si un proceso tiene su
    carpeta de trabajo o archivos abiertos en la carpeta, o se ejecuta con el
    mismo nombre, la entrada está en uso (nivel Poco claro).</li>
<li><b>Referencias en archivos de configuración</b>: en hasta 150 archivos de texto pequeños por
    candidato se buscan rutas del sistema como <code>/usr/bin/foo</code> o
    <code>/opt/foo</code>. Si falta al menos la mitad de las rutas nombradas,
    cuenta como prueba de un resto.</li>
<li><b>Carpetas conocidas del sistema y del escritorio</b> como <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code>, <code>pulse</code>,
    <code>systemd</code> o <code>autostart</code> no pertenecen a un único
    programa. Nunca se proponen.</li>
</ul>
<p>
Junto con el <a href="#zusatz">registro de paquetes y la fecha de modificación</a> resulta
una clasificación que prescinde de umbrales. Sigue siendo una
<b>ayuda para decidir</b>: incluso «Huérfano confirmado» solo significa «ya no pertenece a ningún
programa instalado», no «se puede eliminar sin pensarlo». Sobre todo las carpetas de la
categoría <i>data</i> pueden contener datos personales - el programa avisa de ello
en el diálogo de confirmación.
</p>

<a name="kategorien"></a>
<h2>Categorías</h2>
<ul>
<li><b>config</b> - ajustes de programas (<code>~/.config</code>);
    <b>riesgo medio</b>: al reinstalar se pierden los ajustes.</li>
<li><b>cache</b> - memoria temporal; <b>riesgo bajo</b>, porque puede reconstruirse
    (<code>~/.cache</code>).</li>
<li><b>data</b> - datos de programas, por ejemplo bases de datos, historiales,
    partidas guardadas (<code>~/.local/share</code>). <b>Riesgo más alto</b>: aquí es más probable
    que haya algo valioso. Al eliminar, el programa avisa expresamente
    sobre las entradas de <i>data</i>.</li>
<li><b>state</b> - estado de ejecución como registros e historiales
    (<code>~/.local/state</code>).</li>
<li><b>flatpak</b> - datos de aplicaciones Flatpak (<code>~/.var/app</code>, una carpeta por
    ID de aplicación). Contiene ajustes <i>y</i> datos de usuario de la aplicación; es un resto solo si
    la aplicación ya no está instalada. Al eliminar, el programa avisa como con
    <i>data</i>.</li>
<li><b>snap</b> - datos de paquetes Snap (<code>~/snap</code>, una carpeta por
    nombre de paquete); las mismas reglas que <i>flatpak</i>.</li>
</ul>

<a name="oberflaeche"></a>
<h2>La interfaz</h2>
<h3>Barra superior</h3>
<ul>
<li><b>Cuadro de búsqueda</b> - filtra la tabla en directo por nombre o categoría.</li>
<li><b>Mostrar</b> - elige los niveles visibles: solo restos confirmados,
    confirmados + probables (predeterminado) o todos los candidatos. La selección también vale
    para eliminar. La barra de estado muestra cuántos candidatos hay por nivel.</li>
<li><b>Seleccionar todo lo visible</b> - marca todas las entradas visibles en ese momento según
    la búsqueda y el nivel. Las entradas protegidas se omiten.</li>
</ul>
<h3>Tabla</h3>
<ul>
<li><b>Casilla</b> - marcar la entrada para eliminarla.</li>
<li><b>Nivel, Puntuación, Ruta, Categoría, Última modificación, Tamaño, Elementos</b> - un clic
    en el encabezado de la columna ordena; si pasas el ratón sobre un
    encabezado, aparece una breve explicación.</li>
<li>La columna <b>Ruta</b> muestra la ubicación; las rutas muy largas se acortan por el
    medio, la ruta completa aparece en la información emergente y en el campo de detalles.</li>
<li>Las <b>filas grises</b> están protegidas (lista blanca) y no pueden
    marcarse.</li>
<li>El <b>clic derecho</b> en una entrada abre el menú: <b>Verificar...</b> y
    <b>Proteger</b>.</li>
</ul>
<h3>Barra lateral</h3>
<ul>
<li><b>Analizar</b> - inicia la búsqueda. Mientras se ejecuta, el botón está
    bloqueado.</li>
<li><b>Verificar entrada...</b> - examina a fondo la entrada seleccionada,
    véase <a href="#pruefen">Verificar entradas</a>.</li>
<li><b>Eliminar (a la papelera)</b> - mueve las entradas marcadas a la
    papelera. Si no hay nada marcado, se usa la entrada actualmente
    seleccionada.</li>
<li><b>Papelera / Restaurar</b> - abre la vista de la papelera.</li>
<li><b>Barra de progreso</b> (visible solo durante un análisis) y <b>barra de estado</b> - muestran el estado y el resultado
    del análisis.</li>
<li><b>Seleccionadas: n entradas (tamaño)</b> - número y tamaño total de las
    entradas marcadas, es decir, el espacio que se mueve a la
    papelera al eliminar.</li>
<li><b>Campo de detalles</b> - muestra nombre, <b>ubicación</b> (carpeta) y ruta completa,
    <b>tamaño</b> con el número de elementos, nivel, puntuación, categoría, última
    modificación y los <b>motivos</b> de la valoración, por ejemplo
    «El nombre es un 88 % similar a un paquete instalado» o «Desinstalado
    según el registro de paquetes». Si solo dice «No se encontró ningún programa instalado
    con nombre parecido», nada apunta a un uso.</li>
</ul>

<a name="pruefen"></a>
<h2>Verificar entradas (Verificar...)</h2>
<p>
La puntuación es una rápida preclasificación de todas las entradas. Para las entradas de las que
no estás seguro existe una <b>comprobación individual</b> a fondo. Sustituye
la comprobación manual en el terminal (<code>pacman -Qs</code>,
<code>grep</code> en el registro de paquetes, <code>which</code>, <code>ls -la</code>).
</p>
<p>
<b>Cómo iniciarla:</b> selecciona una entrada y haz clic en <b>Verificar entrada...</b>, o
clic derecho → <b>Verificar...</b>. La comprobación se ejecuta en segundo plano; en carpetas
muy grandes puede tardar unos segundos.
</p>
<p>
<b>Buscar en Internet:</b> ¿no sabes qué es una carpeta? Selecciona una entrada y haz clic en
<b>Buscar en Internet...</b> (o clic derecho → <b>Buscar en Internet...</b>). El programa consulta los
repositorios oficiales de Arch y el AUR con el nombre de la carpeta y muestra nombre, descripción y enlaces
de los resultados. También se puede abrir una búsqueda web en el navegador. <b>Solo se envía el nombre de la
carpeta</b> - ni rutas, ni nombres de archivo, ni contenidos - y únicamente cuando tú mismo llamas a la
función. Un paquete con el mismo nombre es un indicio, no una prueba.
</p>
<p>Qué se comprueba:</p>
<ul>
<li><b>Paquetes instalados</b> (pacman/dpkg/rpm): ¿hay un paquete con exactamente este nombre
    o paquetes con nombres parecidos?</li>
<li><b>Flatpak y Snap</b>: ¿hay instalada una aplicación con este nombre?</li>
<li><b>Programa en el PATH</b>: ¿existe un programa ejecutable con este nombre?</li>
<li><b>Entrada del menú de inicio</b> (archivo <code>.desktop</code>) con este nombre.</li>
<li><b>Registro de paquetes</b>: primera instalación, último evento y - si el
    paquete se eliminó por última vez - la fecha de la desinstalación.</li>
<li><b>Contenido de la carpeta</b>: número de archivos, tamaño total, las entradas más grandes,
    el archivo más reciente y su fecha.</li>
<li><b>Referencias en archivos de configuración</b>: los archivos de configuración suelen nombrar
    rutas del sistema del programa, como <code>/usr/bin/foo</code> o
    <code>/opt/foo</code>. Si estas rutas ya no existen, es un
    indicio fuerte de un resto. Las rutas existentes, en cambio, no dicen nada
    (<code>/usr/bin/env</code> siempre existe) y solo se mencionan de forma
    neutral. Se leen hasta 150 archivos de texto pequeños.</li>
<li><b>Procesos en ejecución</b>: ¿se está ejecutando un proceso con este nombre, o tiene
    alguno archivos o su carpeta de trabajo en esta carpeta? Entonces la
    entrada está en uso. (Solo pueden comprobarse tus propios procesos.)</li>
</ul>
<p>
Cada indicio se marca en color como <b>A favor</b> (resto), <b>Más bien a favor</b>,
<b>Más bien en contra</b>, <b>En contra</b> o <b>Info</b>. Arriba
aparece una <b>valoración global</b>:
</p>
<ul>
<li><b>Mejor conservar</b> - al menos una prueba sólida de uso actual
    (paquete instalado, Flatpak, programa en el PATH, entrada del menú de inicio, proceso
    en ejecución).</li>
<li><b>Indica con fuerza un resto</b> - pruebas de desinstalación o de
    rutas del sistema inexistentes, y nada apunta a uso.</li>
<li><b>Apunta más bien a un resto</b> - solo indicios débiles (ningún paquete
    coincidente, sin cambios desde hace mucho).</li>
<li><b>Mixto / Poco claro</b> - indicios contradictorios o insuficientes.</li>
</ul>
<p>
La valoración es una <b>ayuda para decidir, no una garantía</b>. Con el
botón <b>Abrir carpeta</b> ves el contenido en el administrador de archivos.
</p>
<p>
Además existe la <b>prueba práctica</b>: elimina (a la papelera) y haz
un nuevo análisis al cabo de unos días. Si una carpeta reaparece por sí sola,
un programa la ha creado de nuevo - no era huérfana y puedes
recuperarla desde la papelera.
</p>

<a name="schutz"></a>
<h2>Protección, lista blanca y lista negra</h2>
<p>
Con un <b>clic derecho → «Proteger (añadir a la lista blanca)»</b> pones el
nombre de la carpeta en la <b>lista blanca</b>. Las entradas protegidas
</p>
<ul>
<li>se muestran en gris,</li>
<li>no pueden marcarse y son omitidas por «Seleccionar todo lo visible»,</li>
<li>se rechazan <b>siempre</b> al eliminar - sin importar la puntuación.</li>
</ul>
<p>
La lista blanca se guarda en el <a href="#config">archivo de configuración</a>
y también vale para todos los análisis futuros. El nombre de la carpeta se compara en
minúsculas; una protección para <code>Steam</code> vale, por tanto, con independencia de
en qué carpeta de análisis esté la entrada.
</p>
<p>
La <b>lista negra</b> es la contrapartida: los nombres incluidos pueden procesarse al eliminar incluso
si su nivel está oculto en la vista actual. Solo puede
mantenerse a mano en el archivo de configuración. La lista blanca tiene siempre
prioridad sobre la lista negra.
</p>

<a name="loeschen"></a>
<h2>Eliminar y restaurar</h2>
<p>
<b>Eliminar significa aquí: mover a la papelera.</b> El programa no elimina
nada definitivamente. El procedimiento:
</p>
<ol>
<li>Cada entrada seleccionada se comprueba con las reglas de protección (lista blanca,
    lista negra, nivel de visualización elegido). Las entradas rechazadas se listan y
    se omiten.</li>
<li>Para las demás aparece un <b>diálogo de confirmación</b> con el número,
    el tamaño total y las rutas con su nivel (las primeras 15). Solo tras «Sí» ocurre
    algo; «No» está preseleccionado. Si la selección contiene entradas de <i>data</i>,
    aparece un claro <b>aviso</b> con el tamaño, igual que con las
    entradas «Poco claro».</li>
<li>Las entradas se mueven a la <b>papelera según el estándar Freedesktop</b>
    (<code>~/.local/share/Trash</code>). De cada entrada se guarda la
    ruta original. Si la papelera ya contiene una entrada
    con el mismo nombre, se añade automáticamente un contador.</li>
<li>Después la barra de estado muestra un resumen, también de los posibles
    errores.</li>
</ol>
<p>
En <b>Papelera / Restaurar</b> ves las entradas eliminadas con su
fecha de eliminación. Marca una o varias (Ctrl / Mayús) y haz clic en
<b>Restaurar</b>: vuelven a su <b>ubicación original</b>.
Si allí ya existe algo con el mismo nombre, <b>no se
sobrescribe nada</b> - la entrada permanece en la papelera y recibes un
mensaje de error. Cuando estés seguro de que ya no necesitas algo, vacías
la papelera como de costumbre con tu administrador de archivos - solo entonces se libera
realmente el espacio.
</p>

<a name="config"></a>
<h2>Archivo de configuración</h2>
<p>
Los ajustes están en <code>~/.config/orphan-detector/config.toml</code>.
Si el archivo falta o no es legible, se usan los valores predeterminados.
Las versiones anteriores se llamaban <i>orphan-cleaner</i> y guardaban el archivo en
<code>~/.config/orphan-cleaner/</code>. En el primer inicio, si en la
nueva ubicación aún no hay nada, se <b>copia</b> automáticamente - la lista blanca y los
ajustes se conservan, la carpeta antigua queda sin cambios y no se
analiza.
Ejemplo:
</p>
<pre>
dry_run = true
confirm_delete = true
default_view = "likely"
language = "es"
appimage_dirs = ["~/Programas"]
whitelist = ["steam", "wine"]
blacklist = []
</pre>
<ul>
<li><code>default_view</code> - nivel de visualización al iniciar el programa:
    <code>"confirmed"</code> (solo confirmados), <code>"likely"</code> (confirmados +
    probables, predeterminado) o <code>"all"</code>. La selección en el programa
    vale para la sesión en curso.</li>
<li><code>language</code> - idioma de la interfaz:
    <code>"de"</code>, <code>"en"</code>, <code>"fr"</code>, <code>"it"</code>,
    <code>"es"</code> o <code>"pt_BR"</code>. Se ajusta en el menú
    <i>Idioma</i> y se guarda automáticamente.</li>
<li><code>appimage_dirs</code> - carpetas adicionales en las que están tus archivos
    AppImage, por ejemplo <code>["~/Programas"]</code>. Las carpetas predeterminadas
    (véase <a href="#erkennung">Reconocimiento</a>) siempre se exploran.</li>
<li><code>min_delete_score</code> / <code>max_delete_score</code> - proceden del
    antiguo control de puntuación y ya no se usan; los archivos antiguos con estas
    líneas siguen funcionando.</li>
<li><code>whitelist</code> - nombres que nunca se eliminan. También se rellena con
    «Proteger» en el menú del clic derecho.</li>
<li><code>blacklist</code> - nombres que pueden eliminarse independientemente del
    nivel de visualización.</li>
<li><code>dry_run</code> y <code>confirm_delete</code> son opciones de seguridad
    de la configuración.</li>
</ul>
<p>
Los valores fuera de 0-100 (por ejemplo de una versión antigua) se restablecen automáticamente a los
valores predeterminados al cargar.
</p>

<a name="konsole"></a>
<h2>Modos de consola</h2>
<p>Sin argumentos, <code>python orphan_detector.py</code> inicia la interfaz
gráfica. Para scripts y pruebas existen además modos de consola puros que
no eliminan nada:</p>
<ul>
<li><code>python orphan_detector.py --report</code> - informe de texto con resumen
    (número por nivel) y las 20 primeras entradas con nivel, puntuación y motivos.</li>
<li><code>python orphan_detector.py --json</code> - todos los resultados como JSON.</li>
<li><code>--limit N</code> - limita la salida a los primeros N resultados.</li>
<li><code>python orphan_detector.py --verify ~/.config/foo</code> - comprueba una
    única carpeta a fondo (como <b>Verificar...</b> en la GUI) y muestra el
    resultado como texto.</li>
<li><code>python orphan_detector.py --version</code> - muestra el número de versión.</li>
</ul>

<a name="grenzen"></a>
<h2>Límites y precauciones</h2>
<ul>
<li><b>Es una heurística.</b> La puntuación se basa en nombres, el registro de paquetes y
    la fecha de modificación, no en el contenido. Una puntuación alta significa «nada
    de lo instalado coincide con el nombre» - no «sin importancia». Los programas
    que guardan sus datos con un nombre inusual pueden valorarse por error
    muy alto.</li>
<li><b>No instalado no significa inútil.</b> Los programas instalados manualmente o
    compilados por uno mismo que no figuran en ningún gestor de paquetes ni en el
    <code>PATH</code> no se reconocen como instalados. Los AppImages solo se encuentran si
    el archivo está en una de las carpetas exploradas (véase <code>appimage_dirs</code>).
    Los datos de otros programas aparecen si no como «huérfanos».</li>
<li><b>Fuentes reconocidas:</b> el gestor de paquetes de la distribución (pacman, dpkg o rpm), Flatpak, Snap, archivos AppImage,
    entradas de escritorio y <code>PATH</code>. Otros sistemas de paquetes (por ejemplo cachés
    de ayudantes de AUR, Nix, Homebrew) no se tienen en cuenta de forma especial, mientras sus
    programas no sean visibles mediante entradas de escritorio o <code>PATH</code>.</li>
<li><b>Distribuciones compatibles:</b> Arch (también Manjaro, EndeavourOS, CachyOS ...), Debian (también Ubuntu, Linux Mint, Pop!_OS ...), Fedora (también RHEL, Rocky, AlmaLinux ...) y openSUSE/SLES. La familia se detecta a partir de <code>/etc/os-release</code> y determina la consulta de paquetes (<code>pacman</code>, <code>dpkg</code>, <code>rpm</code>), el registro de paquetes y las fuentes de la búsqueda en línea (Arch/AUR o Repology). En otras distribuciones (por ejemplo NixOS o Void) no hay lista de paquetes: solo cuentan Flatpak, Snap, entradas de escritorio y <code>PATH</code>, y la puntuación es menos significativa. Los formatos de registro de Fedora (dnf) y openSUSE (zypp) solo se han probado de forma limitada; si un registro no se puede leer, el programa continúa sin esa prueba.</li>
<li><b>Solo el nivel superior</b> de las carpetas de análisis se valora. En
    <code>~/.var/app</code> y <code>~/snap</code> es una carpeta por aplicación;
    sus subcarpetas no se examinan individualmente.</li>
<li><b>Datos y partidas guardadas:</b> revisa con especial cuidado las entradas de la categoría <i>data</i>
    antes de eliminar - a menudo contienen cosas que no pueden
    volver a generarse.</li>
<li><b>Registro de paquetes:</b> solo conoce paquetes instalados con el gestor de paquetes,
    y solo hasta donde llega el registro (si se borró o
    rotó, faltan las desinstalaciones más antiguas). Un paquete que solo se <i>renombró</i>
    aparece allí como «eliminado» - por eso el programa no eleva la puntuación en
    nombres muy parecidos.</li>
<li><b>Verificar...</b> es una ayuda para decidir: incluso con la valoración «Indica
    con fuerza un resto», en caso de duda mira el contenido.</li>
<li><b>Antes de eliminar</b>, revisa siempre la lista en el diálogo de confirmación. En caso
    de duda: protege primero, decide después - o elimina y deshaz con
    la restauración.</li>
</ul>

<a name="pakete"></a>
<h2>Paquetes huérfanos</h2>
<p>Además de buscar en el directorio personal, el programa puede encontrar y eliminar
<b>paquetes huérfanos</b>: paquetes instalados como dependencia que ya nada necesita.
Se abre desde <i>Paquetes huérfanos...</i> o con el botón del mismo nombre.
Solo está disponible en distribuciones que usan pacman.</p>
<p>Como eliminar paquetes requiere derechos de administrador y no se puede deshacer
mediante una papelera, se aplican reglas más estrictas:</p>
<ol>
<li><b>Dos niveles.</b> <i>Huérfano seguro</i>: nada necesita el paquete, ni siquiera de
    forma opcional. <i>Solo necesario de forma opcional</i>: un programa instalado lo usa
    para una función adicional (p. ej. compatibilidad con la GPU). Estos paquetes están
    ocultos, nunca preseleccionados y hay que mostrarlos deliberadamente. Los paquetes
    externos (AUR) están marcados y tampoco se preseleccionan.</li>
<li><b>Comprobación detallada.</b> Al seleccionar un paquete se muestran descripción,
    tamaño, motivo de la instalación y quién lo requiere o lo usa de forma opcional.</li>
<li><b>En cascada (opción).</b> Por defecto se elimina exactamente lo marcado. Con «Eliminar también las dependencias que ya no se necesitan» se van además las dependencias que después nada necesita <i>de forma estricta</i>; el uso opcional no cuenta, así que puede desaparecer toda una pila (p. ej. ROCm). La simulación lo muestra antes.</li>
<li><b>Simulación.</b> Antes de eliminar se calcula qué desaparecería <i>realmente</i>,
    incluidas las dependencias que dejan de ser necesarias. Si afectara a un paquete
    instalado explícitamente o del núcleo del sistema, se rechaza la eliminación.</li>
<li><b>Confirmación.</b> Verá la lista, las advertencias y el comando exacto, y debe
    confirmar expresamente.</li>
<li><b>Copia y restauración.</b> La lista se guarda antes
    (<code>~/.local/state/orphan-detector/removed-packages/</code>). <i>Restaurar...</i>
    vuelve a instalar los paquetes, marcados como dependencias; los externos solo si su
    archivo sigue en la caché de paquetes.</li>
<li><b>Verificación final.</b> Después se comprueba que los paquetes realmente han
    desaparecido y se ofrece un nuevo escaneo para hallar restos en el directorio personal.</li>
</ol>
<p>Solo para mirar sin cambiar nada: <code>orphan_detector.py --packages</code>.</p>

<a name="faq"></a>
<h2>Preguntas frecuentes</h2>
<p><b>¿Por qué la tabla muestra pocas entradas tras el análisis?</b><br>
De forma predeterminada se ven «Confirmados + probables». Elige arriba en
<b>Mostrar</b> «Todos los candidatos» para ver también las entradas poco claras. La
barra de estado indica el número de entradas por nivel. Ten en cuenta: la selección también vale
para eliminar - con «Todos los candidatos» deberías revisar cada entrada con
especial cuidado.</p>

<p><b>¿Puedo eliminar «Huérfano confirmado» sin preocupaciones?</b><br>
Es el nivel más seguro, pero no una garantía. «Huérfano» solo significa: ya no pertenece a
ningún programa instalado. La carpeta puede contener, aun así, datos que
quieras conservar - sobre todo en <i>data</i>. La papelera permite corregir
los errores.</p>

<p><b>¿Por qué una entrada es «Poco claro»?</b><br>
El campo de detalles indica los motivos: por ejemplo modificado en los últimos 30 días,
en ejecución, una entrada de inicio automático apunta a un programa
existente o el nombre es muy parecido al de un paquete instalado. Con
<b>Verificar...</b> puedes examinarlo con más detalle.</p>

<p><b>Un programa que uso aparece como «huérfano». ¿Qué hago?</b><br>
Clic derecho → «Proteger». El nombre pasa a la lista blanca y nunca más se
propone para eliminar.</p>

<p><b>Falta en la lista una carpeta de un programa desinstalado.</b><br>
Entonces el programa encontró una coincidencia segura, por ejemplo porque existe un paquete con nombre
parecido, una entrada de escritorio o un archivo en el <code>PATH</code>,
o porque el nombre aparece como parte de un nombre instalado. Estas
entradas se ocultan a propósito para no proponer nada importante.</p>

<p><b>¿Es definitivo eliminar?</b><br>
No. Todo va primero a la papelera y puede recuperarse mediante
«Papelera / Restaurar» hasta que vacíes la papelera.</p>

<p><b>El análisis tarda mucho.</b><br>
Para cada entrada se calcula el tamaño de forma recursiva. En carpetas muy grandes
(por ejemplo cachés con muchos archivos) puede tardar. El análisis se ejecuta en
segundo plano, la interfaz sigue siendo utilizable.</p>

<p><b>¿Dónde veo por qué se valoró así una entrada?</b><br>
En el campo de detalles de la derecha (sección «Motivos»), después de hacer clic en la entrada de la
tabla.</p>

<p><b>¿Cómo puedo verificar un resultado?</b><br>
Selecciona la entrada y haz clic en <b>Verificar entrada...</b> (o clic derecho →
Verificar...). El programa consulta entonces paquetes, registro de paquetes, procesos en ejecución,
contenido de la carpeta y referencias en archivos de configuración, y da una
valoración. Detalles en la sección <a href="#pruefen">Verificar entradas</a>.</p>

<p><b>¿Por qué una entrada dice «modificado recientemente» y la puntuación es
más baja de lo esperado?</b><br>
En esa carpeta se escribió un archivo hace poco. Eso apunta a un
uso actual y baja la puntuación. Si el paquete se desinstaló según el registro de paquetes
antes y la carpeta no se modificó después, el
descuento no se aplica.</p>

<p><b>¿Cómo cambio el idioma?</b><br>
Menú <i>Idioma</i>. El cambio se aplica de inmediato y se
recuerda.</p>

<p><b>Mi programa AppImage aparece como «huérfano».</b><br>
El programa solo encuentra archivos AppImage en las carpetas habituales. Si tu archivo está
en otro sitio, añade la carpeta en <code>appimage_dirs</code> en el
<a href="#config">archivo de configuración</a> - o protege la entrada con
clic derecho → «Proteger».</p>

<p><b>¿Por qué el programa muestra carpetas de <code>~/.var/app</code> o <code>~/snap</code>?</b><br>
Ahí están los datos de las aplicaciones Flatpak y de los paquetes Snap. Si la aplicación se
desinstala, la carpeta suele quedarse. La categoría se llama <i>flatpak</i>
o <i>snap</i>; pueden contener datos de usuario, por eso el programa avisa al
eliminar.</p>
"""
