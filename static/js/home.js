document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("form").forEach(f => {
    f.addEventListener("submit", e => e.preventDefault());
  });
});

console.log("JS CARGADO");


let ultimaBusqueda1 = null;
let ultimaBusqueda2 = null;

/* ================= LOADER ================= */

function mostrarLoader() {
  document.getElementById("loader").style.display = "block";
}

function ocultarLoader() {
  document.getElementById("loader").style.display = "none";
}

function limpiarTabla(containerId) {
  document.getElementById(containerId).innerHTML = "";
}

/* ================= RENDER TABLA ================= */
let datosCompletos = [];  // memoria global

function renderTabla(id, data, campo, valor, total) {
  ocultarLoader();
  const container = document.getElementById(id);

  if (!data || data.length === 0) {
    container.innerHTML = `
      <p style="color:#555;">
        ❌ No se encontraron resultados para
        <b>${campo}</b>: <b>${valor}</b>
      </p>
    `;
    return;
  }

  const LIMITE_RENDER = data.length;

  let html = "<table><thead><tr>";
  Object.keys(data[0]).forEach(c => html += `<th>${c}</th>`);
  html += "</tr></thead><tbody>";

  data.forEach(r => {
    html += "<tr>";
    Object.values(r).forEach(v => html += `<td>${v ?? ""}</td>`);
    html += "</tr>";
  });

  html += "</tbody></table>";

  if (total > data.length) {
    html += `
      <p style="color:orange; margin-top:8px;">
        ⚠ Mostrando ${data.length} de ${total} registros.
      </p>
    `;
  }

  container.innerHTML = html;
}



/* ================= BUSCAR TABLA 1 ================= */
function buscarTabla1() {
  console.log("buscarTabla1 ejecutado");

  const campo = campo1.value;
  const valor = valor1.value;
  const containerId = "tabla-container-1";

  if (!valor) {
    alert("Ingrese un valor");
    return;
  }

  ultimaBusqueda1 = { campo, valor };
  limpiarTabla(containerId);
  mostrarLoader();

  fetch(`/api/buscar?campo=${campo}&valor=${valor}`, {
    credentials: "include"
  })
  .then(async r => {
    if (!r.ok) {
      const text = await r.text();
      console.error("HTTP ERROR:", r.status, text);
      throw new Error("HTTP " + r.status);
    }

    return r.json();
  })
  .then(d => {
    if (!d || !Array.isArray(d.data)) {
      throw new Error("Estructura inesperada");
    }

    renderTabla(containerId, d.data, campo, valor, d.total);
  })
  .catch(err => {
    console.error("ERROR REAL:", err);
    ocultarLoader();
    document.getElementById(containerId).innerHTML =
      `<p style='color:red;'>Error al consultar</p>`;
  });
}


/* ================= BUSCAR TABLA 2 ================= */

function buscarTabla2() {
  console.log("buscarTabla2 ejecutado");

  const campo = campo2.value;
  const valor = valor2.value;
  const containerId = "tabla-container-2";

  if (!valor) {
    alert("Ingrese un valor");
    return;
  }

  ultimaBusqueda2 = { campo, valor };
  limpiarTabla(containerId);
  mostrarLoader();

  fetch(`/api/buscar_tabla2?campo=${campo}&valor=${valor}`, {
    credentials: "include"
  })
  .then(async r => {
    if (!r.ok) {
      const text = await r.text();
      console.error("HTTP ERROR:", r.status, text);
      throw new Error("HTTP " + r.status);
    }

    return r.json();
  })
  .then(d => {
    if (!d || !Array.isArray(d.data)) {
      throw new Error("Estructura inesperada");
    }

    renderTabla(containerId, d.data, campo, valor, d.total);
  })
  .catch(err => {
    console.error("ERROR REAL:", err);
    ocultarLoader();
    document.getElementById(containerId).innerHTML =
      `<p style='color:red;'>Error al consultar</p>`;
  });
}

/* ================= EXPORTAR ================= */

function exportarTabla1() {
  if (!ultimaBusqueda1) {
    alert("Buscar primero");
    return;
  }
  location.href =
    `/api/exportar?tabla=1&campo=${ultimaBusqueda1.campo}&valor=${ultimaBusqueda1.valor}`;  
}

function exportarTabla2() {
  if (!ultimaBusqueda2) {
    alert("Buscar primero");
    return;
  }
  location.href =
    `/api/exportar?tabla=2&campo=${ultimaBusqueda2.campo}&valor=${ultimaBusqueda2.valor}`;
}

/* ================= SUBIR TXT ================= */


function subirArchivo() {
  let fakeProgressInterval = null;
  const fileInput = document.getElementById("file");
  const tablaSelect = document.getElementById("tabla");
  const progressBar = document.getElementById("progressBar");
  const progressText = document.getElementById("progressText");

  if (!fileInput.files.length) {
    alert("Seleccione un archivo .txt");
    return;
  }

  const file = fileInput.files[0];

  if (!file.name.toLowerCase().endsWith(".txt")) {
    alert("Solo se permiten archivos .txt");
    fileInput.value = "";
  return;
  }
  const formData = new FormData();
  formData.append("tabla", tablaSelect.value);
  formData.append("file", fileInput.files[0]);

  const xhr = new XMLHttpRequest();

  // 🔄 Reset progreso
  progressBar.value = 0;
  progressText.textContent = "0%";
  mostrarLoader();

  let fakeProgress = 50;

fakeProgressInterval = setInterval(() => {
  if (fakeProgress < 80) {
    fakeProgress += 1;
    progressBar.value = fakeProgress;
    progressText.textContent = fakeProgress + "% (procesando)";
  }
}, 700);


  /* ================= SUBIDA ================= */
  xhr.upload.onprogress = function (e) {
    if (e.lengthComputable) {
      const percent = Math.round((e.loaded / e.total) * 50);
      progressBar.value = percent;
      progressText.textContent = percent + "% (subiendo)";
    }
  };

  /* ================= DESCARGA ================= */
  xhr.onprogress = function (e) {
    if (e.lengthComputable) {
      const percent = 50 + Math.round((e.loaded / e.total) * 50);
      progressBar.value = percent;
      progressText.textContent = percent + "% (descargando)";
    }
  };

  xhr.onload = function () {
    ocultarLoader();

    if (xhr.status !== 200) {
      alert("Error al procesar el archivo");
      progressBar.value = 0;
      progressText.textContent = "";
      return;
    }

      
    // 📥 Descargar CSV
    const blob = new Blob([xhr.response], { type: "text/csv" });
    const url = window.URL.createObjectURL(blob);
    let filename = "resultados.csv";
    const disposition = xhr.getResponseHeader("Content-Disposition");
    if (disposition && disposition.includes("filename=")) {
      filename = disposition
        .split("filename=")[1]
        .replace(/"/g, "")
        .trim();
}
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();

    clearInterval(fakeProgressInterval);


    // ✅ 100% SOLO AQUÍ
    progressBar.value = 100;
    progressText.textContent = "100%";

    // 🧹 LIMPIAR INPUT FILE
    fileInput.value = "";

    // 🧹 Reset visual luego de 1.5s
    setTimeout(() => {
      progressBar.value = 0;
      progressText.textContent = "";
    }, 1500);
  };

  xhr.onerror = function () {
    clearInterval(fakeProgressInterval);
    ocultarLoader();
    alert("Error en la subida");
    progressBar.value = 0;
    progressText.textContent = "";
  };

  xhr.open("POST", "/api/subir_radicados");
  xhr.responseType = "arraybuffer"; // 👈 IMPORTANTE
  xhr.send(formData);
}

