# Explicación del Código del Proyecto Financiero — Transportes Verona

Este documento contiene una explicación detallada de cada componente del sistema "Transportes Verona". Ha sido redactado específicamente para ser integrado en la documentación de una tesis, explicando la funcionalidad técnica, el propósito de cada fragmento de código y las decisiones de diseño arquitectónico. Abarca la totalidad de los archivos presentes en el directorio del proyecto.

---

## 1. Arquitectura del Sistema

El sistema fue diseñado como una **Single Page Application (SPA)** con un modelo de cliente-servidor ligero. La interfaz de usuario opera completamente en el navegador sin requerir recargas de página, mientras que un servidor local en Python actúa como API (Application Programming Interface) para procesar y persistir la información en un archivo JSON.

**Decisión de diseño:** Se eligió esta arquitectura porque permite un despliegue muy sencillo (solo requiere instalar Python) y operar de manera local, lo cual es ideal para una empresa que necesita confidencialidad en sus datos financieros y la capacidad de operar sin un almacenamiento en la nube externo.

---

## 2. Archivo `servidor.py` (Backend y Servidor Local)

Este archivo es el corazón del Backend. Su propósito es inicializar un servidor HTTP local y crear los "Endpoints" o puntos de conexión (API) para que el frontend pueda interactuar con el sistema de archivos.

### Explicación por bloques:

* **Importación de Módulos**: Utiliza librerías estándar de Python (`http.server`, `json`, `os`, `socket`) garantizando que no se requiera instalar dependencias externas complejas. `socket` se utiliza específicamente para obtener la dirección IP local de la computadora en la red WiFi, permitiendo que otros dispositivos (como un celular) se conecten.
* **Configuración (`EMPTY_DB`)**: Define el puerto (8000) y el esquema estructural base de la base de datos (arreglos vacíos para facturas, gastos, ingresos, etc.). Esto evita errores si el archivo de base de datos es borrado accidentalmente.
* **Manejo de Archivos (`load_db` y `save_db`)**: Funciones dedicadas a leer y transcribir información hacia el archivo `database.json`. Manejan excepciones y preservan la codificación UTF-8 para soportar caracteres en español (como acentos o la 'ñ').
* **Clase `FinanzasHandler` (API y CORS)**: Extiende el servidor web por defecto para:
  1. Proveer encabezados CORS (Cross-Origin Resource Sharing) permitiendo a navegadores interactuar con el servidor.
  2. Forzar la política de "no-cache" en el navegador, previniendo que la aplicación cargue una interfaz desactualizada.
  3. Controlar las solicitudes `GET` y `POST` a la ruta `/api/data` interceptando el tráfico para extraer/insertar los datos financieros de la app.
* **Método `run_server`**: Arranca el servidor e imprime en consola las instrucciones sobre cómo conectarse localmente o por la red WiFi.

---

## 3. Archivo `index.html` (Seguridad y Punto de Acceso)

Pantalla de inicio ("Login") antes de entrar al módulo financiero principal.

* **Diseño UI/UX**: Presenta un marco minimalista utilizando las clases CSS y tipografías externas (Google Fonts como `Syne` e `Inter`). 
* **Sistema de Roles (`setRole()`)**: Clasifica a los usuarios entre "Trabajador" y "Soporte (Admin)".
* **Validación Dinámica (`loadPins()`, `doLogin()`)**: No almacena contraseñas (PINS) de forma dura ("hardcoded") en el HTML. Estas se solicitan al servidor (`/api/data`). Si el PIN es correcto, inyecta un objeto temporal `tv_session` dentro de la memoria del navegador (`localStorage`) que expira en 24 horas, y redirige a la aplicación principal (`finanzas.html`).

---

## 4. Archivo `finanzas.html` (Módulo Principal y Lógica de Negocio)

Contiene la interfaz central (SPA) del software, integrando la estructura visual (HTML) y toda la interactividad, estado y algoritmia (JavaScript).

* **Paneles de la Interfaz (Estructura DOM)**: Se divide en una barra lateral (`aside.sidebar`) y un contenedor de contenido principal (`main.main`). En un enfoque SPA, en lugar de navegar hacia distintos archivos por cada pantalla, se tienen elementos `div` ocultos y un "enrutador" casero (`showPage()`) les añade la clase CSS `.active` para mostrarlas (ej. Pantalla de Dashboard, Gastos, Impuestos).
* **Gestión de Entradas (Modales)**: Emplea *Overlays* con formularios integrados que emergen por sobre la aplicación principal (`div.modal-overlay`) cuando el usuario solicita registrar un nuevo gasto, ingreso, o cliente; permitiéndole no perder de vista la vista original de la que partió.
* **State Management (El "Estado" Local)**: Declara un objeto `state` en JavaScript. Cuando el usuario carga la interfaz, se obtiene todo el archivo JSON del servidor, volcándolo a este objeto en la RAM del navegador. Esto agiliza los cálculos, ya que se filtra localmente mediante Javascript (`.map()`, `.filter()`) y en tiempo real.
* **Módulo de Cálculos Financieros (`refreshImpuestos`, `refreshDashboard`)**: Contiene la inteligencia de negocio de la tesis. Calcula utilidades (Restando la sumatoria de gastos mensuales a la de ingresos). También maneja lógica tributaria específica determinando el Impuesto Sobre la Renta (ISR) bajo "Régimen RESICO" en México y haciendo balances de diferencias de "IVA Cobrado vs IVA Pagado" por periodos mensuales.
* **Sincronización Bidireccional (`syncToDB`)**: Cualquier alteración al estado (ej. Borrar una factura) muta la memoria RAM para reflejarse instantáneamente al usuario, y manda por detrás (asíncronamente con `fetch`) un POST al servidor Python para re-escribir el disco duro sin que el usuario sufra interrupciones en la pantalla.

---

## 5. Archivo `global.css` (Capa de Estilos y Presentación)

Responsable del diseño, estética unificada y adaptabilidad visual ("responsive web design").

* **CSS Custom Properties (Variables)**: Utiliza `root:` para agrupar en cascada los colores temáticos (`--surface`, `--accent`, `--red`, `--green`). Si la empresa requiere un cambio de color de su paleta, solo se editan estas variables centrales, actualizando automágicamente el sistema completo.
* **Sistemas de Cuadrícula (Flexbox y CSS Grid)**: Administra el posicionamiento del contenido con alta predecibilidad (`.grid-2`, `.grid-4`). Para compatibilidad en celulares, se utilizan *media queries* (`@media (max-width: 900px)`) que deforman los paneles y colapsan la barra lateral dentro de un menú tipo "Hamburguesa".

---

## 6. Archivo `database.json` (Almacenamiento Físico de Datos)

El motor de almacenamiento y base de datos de la plataforma en formato de texto plano (Notación de Objetos JavaScript).

* **Propósito**: Guarda la información vital para el funcionamiento en la vida real. Emplear un archivo `.json` de estructura libre permite prescindir de servidores SQL pesados y permite realizar un ciclo de respaldo ("backup") en tan solo un bloque copiar-y-pegar.
* **Estructura Interna**:
  - Alberga arreglos (listas) específicos para cada colección (métrica principal del negocio): `"facturas"`, `"gastos"`, `"ingresos"`, `"clientes"`, `"vehiculos"` y `"creditos"`.
  - Contiene propiedades lógicas complementarias como `"currentMonth"` y `"currentYear"` para contextualizar los paneles automáticos y `"security"` que retiene los PINs del administrador y del trabajador.
  - Sostiene la sincronización mediante sellos de tiempo (`"updated_at"`).

---

## 7. Archivo `logotipo.jpeg` (Elemento Gráfico Multimedia)

* **Propósito en la App**: Es el archivo gráfico rasterizado renderizado como la identidad de marca (Transportes Verona).
* **Implementación**: Es consumido directamente a través de las etiquetas `<img>` presentes en `index.html` para la interfaz de Acceso/Login, y en `finanzas.html` como cabecera (header) en la barra de navegación lateral. Posicionarlo como recurso local asegura su disponibilidad offline en todo momento.

---

## 8. Archivo `Leeme.txt` (Documentación Técnica Base)

Archivo de formato plano destinado a usuarios u otros desarrolladores para la instalación/uso del software.

* **Propósito General**: Tradicionalmente en los proyectos de software se incluye en el directorio raíz un documento de inicio o "Readme" y este funge esa función. Actúa como el punto de referencia humano en texto sin necesidad de compilar código, resumiendo típicamente los requerimientos para la puesta en marcha inicial del servidor y especificaciones clave. En su estado base se proporciona de cara a ampliarse según evolucione el ciclo del proyecto.
