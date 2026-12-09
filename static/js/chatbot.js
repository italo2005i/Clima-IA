document.addEventListener("DOMContentLoaded", () => {

    // ==========================================
    // ELEMENTOS DEL DOM
    // ==========================================

    const formulario = document.getElementById("formulario");
    const campoMensaje = document.getElementById("mensaje");
    const btnEnviar = document.getElementById("btnEnviar");

    const contenedorMensajes = document.getElementById("mensajes");
    const bienvenida = document.getElementById("bienvenida");

    const indicadorCarga = document.getElementById("indicadorCarga");
    const nuevaConversacion = document.getElementById("nuevaConversacion");
    const contenedorChat = document.querySelector(".chat-container");

    const nombreProveedor = document.getElementById("nombreProveedor");
    const nombreModelo = document.getElementById("nombreModelo");
    const tipoModelo = document.getElementById("tipoModelo");
    const costoModelo = document.getElementById("costoModelo");
    const dispositivoModelo = document.getElementById("dispositivoModelo");
    const estadoModelo = document.getElementById("estadoModelo");
    const estadoConexion = document.getElementById("estadoConexion");

    const selectoresModelo = document.querySelectorAll(
        'input[name="modelo"]'
    );

    let proveedorActual = "qwen";
    let ocupado = false;


    // ==========================================
    // INFORMACIÓN DEL PROVEEDOR
    // ==========================================

    function obtenerEtiqueta(datos) {

        if (datos.proveedor === "qwen") {
            return "QWEN | IA LOCAL GRATUITA";
        }

        if (datos.proveedor === "openai") {
            return "OPENAI | API DE PAGO";
        }

        if (datos.proveedor === "groq") {
            return "GROQ | API GRATUITA CON LÍMITES";
        }

        return "PROVEEDOR NO IDENTIFICADO";
    }


    function obtenerDispositivo(dispositivo) {

        if (!dispositivo) {
            return "No identificado";
        }

        const valor = String(dispositivo).toLowerCase();

        if (valor.includes("cuda")) {
            return "GPU NVIDIA (CUDA)";
        }

        if (valor.includes("cpu")) {
            return "CPU";
        }

        if (valor.includes("api")) {
            return "API externa";
        }

        return dispositivo;
    }


    // ==========================================
    // ACTUALIZAR INFORMACIÓN DEL MODELO
    // ==========================================

    function actualizarInformacionModelo(datos) {

        if (!datos) return;

        proveedorActual = datos.proveedor || proveedorActual;

        if (nombreProveedor) {
            nombreProveedor.textContent =
                datos.nombre_proveedor || "No identificado";
        }

        if (nombreModelo) {
            nombreModelo.textContent =
                datos.modelo || "No identificado";
        }

        if (tipoModelo) {
            tipoModelo.textContent =
                datos.tipo || "No identificado";
        }

        if (costoModelo) {
            costoModelo.textContent =
                datos.costo || "No disponible";
        }

        if (dispositivoModelo) {
            dispositivoModelo.textContent =
                obtenerDispositivo(datos.dispositivo);
        }

        if (estadoModelo) {

            const indicador = document.createElement("span");

            indicador.className = "status-dot";

            estadoModelo.replaceChildren(indicador);

            estadoModelo.appendChild(
                document.createTextNode(
                    ` ${datos.tipo || ""} - ${datos.estado || "Desconocido"}`
                )
            );
        }

        if (estadoConexion) {

            estadoConexion.textContent =
                datos.estado || "Desconocido";
        }

        selectoresModelo.forEach((selector) => {

            selector.checked =
                selector.value === proveedorActual;

        });
    }


    // ==========================================
    // DESPLAZAMIENTO AUTOMÁTICO
    // ==========================================

    function desplazarChat() {

        requestAnimationFrame(() => {

            if (contenedorChat) {

                contenedorChat.scrollTop =
                    contenedorChat.scrollHeight;

            }
        });
    }


    // ==========================================
    // BLOQUEAR CONTROLES DURANTE UNA CONSULTA
    // ==========================================

    function bloquearControles(bloquear) {

        ocupado = bloquear;

        if (btnEnviar) {
            btnEnviar.disabled = bloquear;
        }

        selectoresModelo.forEach((selector) => {
            selector.disabled = bloquear;
        });

        if (nuevaConversacion) {
            nuevaConversacion.disabled = bloquear;
        }
    }


    // ==========================================
    // INDICADOR ANIMADO DE CARGA
    // ==========================================

    function mostrarCarga(mostrar) {

        if (indicadorCarga) {
            indicadorCarga.hidden = !mostrar;
        }

        if (mostrar) {
            desplazarChat();
        }
    }


    // ==========================================
    // FORMATEAR RESPUESTAS DE LA IA
    // ==========================================

    function formatearRespuesta(elemento, texto) {

        const contenido = String(texto ?? "")
            .replace(/\\\*/g, "*")
            .replace(/\r\n/g, "\n");

        const partes = contenido.split(
            /(\*\*[\s\S]+?\*\*)/g
        );

        partes.forEach((parte) => {

            if (
                parte.startsWith("**") &&
                parte.endsWith("**") &&
                parte.length > 4
            ) {

                const negrita = document.createElement("strong");

                negrita.textContent = parte.slice(2, -2);

                elemento.appendChild(negrita);

            } else {

                elemento.appendChild(
                    document.createTextNode(parte)
                );
            }
        });
    }


    // ==========================================
    // AGREGAR MENSAJES AL CHAT
    // ==========================================

    function agregarMensaje(texto, tipo) {

        if (!contenedorMensajes) return null;

        if (bienvenida) {
            bienvenida.style.display = "none";
        }

        const mensaje = document.createElement("div");

        mensaje.className = `message ${tipo}`;

        if (tipo === "bot") {

            formatearRespuesta(mensaje, texto);

        } else {

            mensaje.textContent = texto;
        }

        contenedorMensajes.appendChild(mensaje);

        desplazarChat();

        return mensaje;
    }


    // ==========================================
    // IDENTIFICACIÓN DEL MODELO
    // ==========================================

    function agregarIdentificacionModelo(datos) {

        if (!contenedorMensajes || !datos) return;

        const identificacion = document.createElement("div");

        identificacion.className = "model-info";

        identificacion.textContent =
            `${obtenerEtiqueta(datos)} | ` +
            `Modelo: ${datos.modelo || "No identificado"} | ` +
            `Dispositivo: ${obtenerDispositivo(datos.dispositivo)}`;

        contenedorMensajes.appendChild(identificacion);

        desplazarChat();
    }


    // ==========================================
    // CONSULTAR ESTADO DEL MODELO
    // ==========================================

    async function consultarEstadoModelo() {

        try {

            const respuesta = await fetch("/estado-modelo", {
                cache: "no-store"
            });

            if (!respuesta.ok) {

                throw new Error(
                    "No se pudo obtener el estado del modelo."
                );
            }

            const datos = await respuesta.json();

            actualizarInformacionModelo(datos);

        } catch (error) {

            console.error(
                "Error consultando el modelo:",
                error
            );

            if (estadoConexion) {

                estadoConexion.textContent = "Sin conexión";
            }
        }
    }


    // ==========================================
    // ENVIAR CONSULTAS
    // ==========================================

    async function enviarConsulta(evento) {

        if (evento) {
            evento.preventDefault();
        }

        if (!campoMensaje || ocupado) return;

        const mensaje = campoMensaje.value.trim();

        if (!mensaje) return;

        agregarMensaje(mensaje, "user");

        campoMensaje.value = "";

        campoMensaje.style.height = "auto";

        bloquearControles(true);

        mostrarCarga(true);

        try {

            const respuesta = await fetch("/consultar", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    mensaje: mensaje
                })
            });

            const datos = await respuesta.json();

            if (!respuesta.ok) {

                throw new Error(
                    datos.detail ||
                    "No se pudo procesar la consulta."
                );
            }

            mostrarCarga(false);

            agregarMensaje(
                datos.respuesta ||
                "No se recibió una respuesta.",
                "bot"
            );

            if (datos.estado_modelo) {

                actualizarInformacionModelo(
                    datos.estado_modelo
                );

                agregarIdentificacionModelo(
                    datos.estado_modelo
                );
            }

        } catch (error) {

            console.error("Error:", error);

            agregarMensaje(
                error.message ||
                "Error de conexión con Clima-IA.",
                "bot error"
            );

        } finally {

            mostrarCarga(false);

            bloquearControles(false);

            campoMensaje.focus();

            desplazarChat();
        }
    }


    // ==========================================
    // CAMBIAR PROVEEDOR
    // ==========================================

    async function cambiarProveedor(proveedor) {

        if (
            !proveedor ||
            proveedor === proveedorActual ||
            ocupado
        ) {
            return;
        }

        const proveedorAnterior = proveedorActual;

        bloquearControles(true);

        if (estadoConexion) {

            estadoConexion.textContent = "Cambiando modelo...";
        }

        try {

            const respuesta = await fetch("/cambiar-proveedor", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    proveedor: proveedor
                })
            });

            const datos = await respuesta.json();

            if (!respuesta.ok) {

                throw new Error(
                    datos.detail ||
                    "No se pudo cambiar el proveedor."
                );
            }

            if (datos.estado_modelo) {

                actualizarInformacionModelo(
                    datos.estado_modelo
                );

            } else {

                await consultarEstadoModelo();
            }

        } catch (error) {

            console.error(
                "Error cambiando proveedor:",
                error
            );

            proveedorActual = proveedorAnterior;

            selectoresModelo.forEach((selector) => {

                selector.checked =
                    selector.value === proveedorAnterior;

            });

            agregarMensaje(
                error.message ||
                "No se pudo cambiar el proveedor.",
                "bot error"
            );

            await consultarEstadoModelo();

        } finally {

            bloquearControles(false);
        }
    }


    // ==========================================
    // NUEVA CONVERSACIÓN
    // ==========================================

    function limpiarConversacion() {

        if (ocupado) return;

        if (contenedorMensajes) {

            contenedorMensajes.replaceChildren();
        }

        if (bienvenida) {

            bienvenida.style.display = "";
        }

        if (campoMensaje) {

            campoMensaje.value = "";

            campoMensaje.style.height = "auto";

            campoMensaje.focus();
        }

        mostrarCarga(false);

        if (contenedorChat) {

            contenedorChat.scrollTop = 0;
        }
    }


    // ==========================================
    // PREGUNTAS SUGERIDAS
    // ==========================================

    window.preguntaRapida = function (pregunta) {

        if (ocupado || !campoMensaje) return;

        campoMensaje.value = pregunta;

        enviarConsulta();
    };


    // ==========================================
    // EVENTOS DEL FORMULARIO
    // ==========================================

    if (formulario) {

        formulario.addEventListener(
            "submit",
            enviarConsulta
        );
    }


    // ==========================================
    // ENVIAR CON ENTER
    // SHIFT + ENTER PARA SALTO DE LÍNEA
    // ==========================================

    if (campoMensaje) {

        campoMensaje.addEventListener("keydown", (evento) => {

            if (
                evento.key === "Enter" &&
                !evento.shiftKey &&
                !evento.isComposing
            ) {

                evento.preventDefault();

                if (!ocupado) {
                    enviarConsulta();
                }
            }
        });

        campoMensaje.addEventListener("input", () => {

            campoMensaje.style.height = "auto";

            campoMensaje.style.height =
                Math.min(campoMensaje.scrollHeight, 150) + "px";

        });
    }


    // ==========================================
    // EVENTOS DE LOS PROVEEDORES
    // ==========================================

    selectoresModelo.forEach((selector) => {

        selector.addEventListener("change", () => {

            if (selector.checked && !ocupado) {

                cambiarProveedor(selector.value);
            }
        });
    });


    // ==========================================
    // EVENTO DE NUEVA CONVERSACIÓN
    // ==========================================

    if (nuevaConversacion) {

        nuevaConversacion.addEventListener(
            "click",
            limpiarConversacion
        );
    }


    // ==========================================
    // INICIALIZACIÓN
    // ==========================================

    async function inicializar() {

        bloquearControles(true);

        mostrarCarga(false);

        try {

            await consultarEstadoModelo();

        } finally {

            bloquearControles(false);
        }
    }

    inicializar();

});