const API_URL = "/api/productos";

const formulario = document.getElementById("producto-form");
const productoId = document.getElementById("producto-id");
const nombre = document.getElementById("nombre");
const descripcion = document.getElementById("descripcion");
const precio = document.getElementById("precio");
const cantidad = document.getElementById("cantidad");
const tabla = document.getElementById("productos-tabla");
const mensaje = document.getElementById("mensaje");
const cancelarBtn = document.getElementById("cancelar-btn");

let productos = [];

function mostrarMensaje(texto, esError = false) {
    mensaje.textContent = texto;
    mensaje.style.color = esError ? "#dc2626" : "#15803d";
}

function limpiarFormulario() {
    formulario.reset();
    productoId.value = "";
}

async function cargarProductos() {
    try {
        const respuesta = await fetch(API_URL);

        if (!respuesta.ok) {
            throw new Error("No se pudieron cargar los productos.");
        }

        productos = await respuesta.json();

        tabla.innerHTML = "";

        productos.forEach((producto) => {
            const fila = document.createElement("tr");

            fila.innerHTML = `
                <td>${producto.id}</td>
                <td>${producto.nombre}</td>
                <td>${producto.descripcion}</td>
                <td>₡${Number(producto.precio).toFixed(2)}</td>
                <td>${producto.cantidad}</td>
                <td>
                    <button
                        class="editar"
                        onclick="editarProducto(${producto.id})"
                    >
                        Editar
                    </button>

                    <button
                        class="eliminar"
                        onclick="eliminarProducto(${producto.id})"
                    >
                        Eliminar
                    </button>
                </td>
            `;

            tabla.appendChild(fila);
        });
    } catch (error) {
        mostrarMensaje(error.message, true);
    }
}

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const datos = {
        nombre: nombre.value.trim(),
        descripcion: descripcion.value.trim(),
        precio: Number(precio.value),
        cantidad: Number(cantidad.value),
    };

    const id = productoId.value;

    const metodo = id ? "PUT" : "POST";
    const url = id ? `${API_URL}/${id}` : API_URL;

    try {
        const respuesta = await fetch(url, {
            method: metodo,
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(datos),
        });

        if (!respuesta.ok) {
            const error = await respuesta.json();

            throw new Error(
                error.detail || "No se pudo guardar el producto."
            );
        }

        mostrarMensaje(
            id
                ? "Producto actualizado correctamente."
                : "Producto creado correctamente."
        );

        limpiarFormulario();
        await cargarProductos();
    } catch (error) {
        mostrarMensaje(error.message, true);
    }
});

function editarProducto(id) {
    const producto = productos.find((item) => item.id === id);

    if (!producto) {
        return;
    }

    productoId.value = producto.id;
    nombre.value = producto.nombre;
    descripcion.value = producto.descripcion;
    precio.value = producto.precio;
    cantidad.value = producto.cantidad;

    window.scrollTo({
        top: 0,
        behavior: "smooth",
    });
}

async function eliminarProducto(id) {
    const confirmar = window.confirm(
        "¿Desea eliminar este producto?"
    );

    if (!confirmar) {
        return;
    }

    try {
        const respuesta = await fetch(`${API_URL}/${id}`, {
            method: "DELETE",
        });

        if (!respuesta.ok) {
            throw new Error("No se pudo eliminar el producto.");
        }

        mostrarMensaje("Producto eliminado correctamente.");

        await cargarProductos();
    } catch (error) {
        mostrarMensaje(error.message, true);
    }
}

cancelarBtn.addEventListener("click", () => {
    limpiarFormulario();
    mostrarMensaje("");
});

cargarProductos();