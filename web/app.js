const metodo = document.getElementById('metodo');
const formulario = document.getElementById('formulario');
const resultado = document.getElementById('resultado');

const plantillas = {
  simplex: `
    <div class="form-grid">
      ${campo('Coeficientes de Z', 'c', 'Ejemplo: 3 5', 'Una línea; un coeficiente por variable.')}
      ${campo('Lado derecho b', 'b', 'Ejemplo: 10 8', 'Una línea; un valor por restricción.')}
      ${campo('Matriz de restricciones A', 'a', 'Ejemplo:\n1 0\n0 2\n3 2', 'Un renglón por restricción y una columna por variable.', true)}
    </div>
    <div class="nota">Este Simplex resuelve problemas de maximización con restricciones del tipo ≤ y valores del lado derecho mayores o iguales a cero.</div>`,
  transporte: `
    <div class="form-grid">
      ${campo('Nombres de los orígenes', 'origenes', 'Puebla\nTorreon\nCelaya', 'Un nombre por línea.')}
      ${campo('Nombres de los destinos', 'destinos', 'Distrito Federal\nGuadalajara\nMonterrey', 'Un nombre por línea.')}
      ${campo('Oferta', 'oferta', '1500 1000 700', 'Valores en el mismo orden de los orígenes.')}
      ${campo('Demanda', 'demanda', '2000 500 500', 'Valores en el mismo orden de los destinos.')}
      ${campo('Matriz de costos', 'costos', '50 200 250\n200 150 20\n150 20 100', 'Filas = orígenes; columnas = destinos.', true)}
    </div>
    <div class="nota">La suma de la oferta debe ser igual a la suma de la demanda. Si el ejercicio no está balanceado, primero hay que agregar un origen o destino ficticio.</div>`,
  hungaro: `
    <div class="form-grid">
      ${campo('Nombres de filas / agentes', 'agentes', 'Agente 1\nAgente 2\nAgente 3', 'Un nombre por línea.')}
      ${campo('Nombres de columnas / tareas', 'tareas', 'Tarea 1\nTarea 2\nTarea 3', 'Un nombre por línea.')}
      ${campo('Matriz de costos', 'matrizHungara', '9 2 7\n6 4 3\n5 8 1', 'Un renglón por agente y una columna por tarea.', true)}
    </div>
    <div class="nota">Si la matriz no es cuadrada, el método agrega posiciones ficticias para completar la matriz.</div>`
};

function campo(titulo, id, ejemplo, ayuda, ancho = false) {
  return `<div class="campo ${ancho ? 'ancho-completo' : ''}">
    <label for="${id}">${titulo}</label>
    <textarea id="${id}" spellcheck="false" placeholder="${escapar(ejemplo)}"></textarea>
    <small>${ayuda}</small>
  </div>`;
}
function escapar(texto) {
  return texto.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
}
function renderizarFormulario() {
  formulario.innerHTML = plantillas[metodo.value] || plantillas.simplex;
  resultado.className = 'resultado-vacio';
  resultado.textContent = 'Completa los datos y selecciona Calcular.';
}
function texto(id) { return document.getElementById(id).value.trim(); }
function lineas(id) { return texto(id).split(/\r?\n/).map(x => x.trim()).filter(Boolean); }
function vector(id) {
  const valores = texto(id).replaceAll(',', ' ').split(/\s+/).filter(Boolean).map(Number);
  if (!valores.length || valores.some(x => !Number.isFinite(x))) throw Error(`Revisa los valores de ${id}.`);
  return valores;
}
function matriz(id) {
  const filas = lineas(id).map(linea => linea.replaceAll(',', ' ').split(/\s+/).filter(Boolean).map(Number));
  if (!filas.length || filas.some(f => !f.length || f.some(x => !Number.isFinite(x)))) throw Error('La matriz debe contener solamente números.');
  if (filas.some(f => f.length !== filas[0].length)) throw Error('Todas las filas de la matriz deben tener el mismo número de columnas.');
  return filas;
}
function nombres(id, tipo) {
  const lista = lineas(id);
  if (!lista.length) throw Error(`Escribe al menos un ${tipo}.`);
  return lista;
}
function validarMatriz(m, filas, columnas) {
  if (m.length !== filas || m.some(f => f.length !== columnas)) throw Error('Las dimensiones de la matriz no coinciden con los nombres ingresados.');
}
function formato(n) { return Number(n.toFixed(6)).toLocaleString('es-MX', { maximumFractionDigits: 6 }); }
function mostrarError(mensaje) {
  resultado.className = 'error';
  resultado.textContent = mensaje;
}
function mostrarTabla(titulo, encabezados, filas, totalTexto = '') {
  let html = `<div class="resultado-contenido"><h3>${titulo}</h3><table><thead><tr>${encabezados.map(x => `<th>${escapar(String(x))}</th>`).join('')}</tr></thead><tbody>`;
  for (const fila of filas) html += `<tr>${fila.map(x => `<td>${escapar(String(x))}</td>`).join('')}</tr>`;
  html += '</tbody></table>';
  if (totalTexto) html += `<div class="total">${totalTexto}</div>`;
  html += '</div>';
  resultado.className = '';
  resultado.innerHTML = html;
}

function resolverSimplex(c, A, b) {
  const m = A.length, n = c.length;
  if (!m || !n || b.length !== m || A.some(f => f.length !== n)) throw Error('Las dimensiones de c, A y b no coinciden.');
  if (b.some(x => x < 0)) throw Error('Este Simplex requiere valores de b mayores o iguales a cero.');
  const t = A.map((fila, i) => [...fila, ...Array.from({length:m}, (_,k) => i === k ? 1 : 0), b[i]]);
  t.push([...c.map(x => -x), ...Array(m).fill(0), 0]);
  const totalCols = n + m;
  let iter = 0;
  while (true) {
    if (++iter > 1000) throw Error('Se alcanzó el límite de iteraciones.');
    let col = -1, minimo = -1e-9;
    for (let j = 0; j < totalCols; j++) if (t[m][j] < minimo) { minimo = t[m][j]; col = j; }
    if (col === -1) break;
    let fila = -1, razonMin = Infinity;
    for (let i = 0; i < m; i++) if (t[i][col] > 1e-9) {
      const razon = t[i][totalCols] / t[i][col];
      if (razon < razonMin) { razonMin = razon; fila = i; }
    }
    if (fila === -1) throw Error('El problema es no acotado.');
    const pivote = t[fila][col];
    t[fila] = t[fila].map(x => x / pivote);
    for (let i = 0; i <= m; i++) if (i !== fila) {
      const factor = t[i][col];
      t[i] = t[i].map((x,k) => x - factor * t[fila][k]);
    }
  }
  const x = Array(n).fill(0);
  for (let j = 0; j < n; j++) {
    const unos = [], ceros = [];
    for (let i = 0; i < m; i++) {
      if (Math.abs(t[i][j] - 1) < 1e-7) unos.push(i);
      else if (Math.abs(t[i][j]) < 1e-7) ceros.push(i);
    }
    if (unos.length === 1 && ceros.length === m - 1) x[j] = t[unos[0]][totalCols];
  }
  return {x, z:t[m][totalCols]};
}
function resolverNoroeste(costos, oferta, demanda) {
  validarTransporte(costos, oferta, demanda);
  const o = [...oferta], d = [...demanda];
  const a = o.map(() => d.map(() => 0));
  let i = 0, j = 0;
  while (i < o.length && j < d.length) {
    const cantidad = Math.min(o[i], d[j]);
    a[i][j] = cantidad; o[i] -= cantidad; d[j] -= cantidad;
    if (Math.abs(o[i]) < 1e-9) i++;
    if (Math.abs(d[j]) < 1e-9) j++;
  }
  return {a, total:calcularCosto(a, costos)};
}
function resolverCostoMinimo(costos, oferta, demanda) {
  validarTransporte(costos, oferta, demanda);
  const o = [...oferta], d = [...demanda];
  const a = o.map(() => d.map(() => 0));
  const filas = new Set(o.map((_,i) => i)), columnas = new Set(d.map((_,j) => j));
  while (filas.size && columnas.size) {
    let menor = Infinity, fi = -1, cj = -1;
    for (const i of filas) for (const j of columnas) if (costos[i][j] < menor) { menor = costos[i][j]; fi = i; cj = j; }
    const cantidad = Math.min(o[fi], d[cj]);
    a[fi][cj] = cantidad; o[fi] -= cantidad; d[cj] -= cantidad;
    if (Math.abs(o[fi]) < 1e-9) filas.delete(fi);
    if (Math.abs(d[cj]) < 1e-9) columnas.delete(cj);
  }
  return {a, total:calcularCosto(a, costos)};
}
function validarTransporte(costos, oferta, demanda) {
  validarMatriz(costos, oferta.length, demanda.length);
  if (oferta.some(x => x < 0) || demanda.some(x => x < 0)) throw Error('La oferta y la demanda no pueden ser negativas.');
  if (Math.abs(oferta.reduce((a,b)=>a+b,0) - demanda.reduce((a,b)=>a+b,0)) > 1e-7) throw Error('El problema no está balanceado: la oferta total debe ser igual a la demanda total.');
}
function calcularCosto(a, c) { return a.reduce((s,f,i) => s + f.reduce((v,x,j) => v + x*c[i][j], 0), 0); }
function resolverHungaro(original) {
  if (!original.length || !original[0].length) throw Error('La matriz no puede estar vacía.');
  const r = original.length, c = original[0].length;
  validarMatriz(original, r, c);
  if (original.some(f => f.some(x => x < 0))) throw Error('Los costos no pueden ser negativos.');
  const n = Math.max(r,c), penalizacion = Math.max(...original.flat()) + 1;
  const costo = Array.from({length:n}, (_,i) => Array.from({length:n}, (_,j) => i<r && j<c ? original[i][j] : penalizacion));
  const u=Array(n+1).fill(0), v=Array(n+1).fill(0), p=Array(n+1).fill(0), camino=Array(n+1).fill(0);
  for(let i=1;i<=n;i++) {
    p[0]=i; let j0=0; const minv=Array(n+1).fill(Infinity), usado=Array(n+1).fill(false);
    do {
      usado[j0]=true; const i0=p[j0]; let delta=Infinity, j1=0;
      for(let j=1;j<=n;j++) if(!usado[j]) {
        const actual=costo[i0-1][j-1]-u[i0]-v[j];
        if(actual<minv[j]) {minv[j]=actual; camino[j]=j0;}
        if(minv[j]<delta) {delta=minv[j]; j1=j;}
      }
      for(let j=0;j<=n;j++) { if(usado[j]) {u[p[j]]+=delta; v[j]-=delta;} else minv[j]-=delta; }
      j0=j1;
    } while(p[j0]!==0);
    do {const j1=camino[j0]; p[j0]=p[j1]; j0=j1;} while(j0!==0);
  }
  const asignaciones=Array(r).fill(-1);
  for(let j=1;j<=n;j++) if(p[j]!==0 && p[j]<=r && j-1<c) asignaciones[p[j]-1]=j-1;
  const total=asignaciones.reduce((s,j,i)=>s+(j>=0?original[i][j]:0),0);
  return {asignaciones,total};
}

function calcular() {
  try {
    if (metodo.value === 'simplex') {
      const c=vector('c'), A=matriz('a'), b=vector('b');
      const r=resolverSimplex(c,A,b);
      mostrarTabla('Solución del método Simplex', ['Variable','Valor'], r.x.map((v,i)=>[`x${i+1}`,formato(v)]), `Valor máximo de Z: ${formato(r.z)}`);
    } else if (metodo.value === 'noroeste' || metodo.value === 'minimo') {
      const os=nombres('origenes','origen'), ds=nombres('destinos','destino'), c=matriz('costos'), o=vector('oferta'), d=vector('demanda');
      validarMatriz(c,os.length,ds.length);
      if(o.length!==os.length || d.length!==ds.length) throw Error('La cantidad de valores de oferta o demanda no coincide con los nombres.');
      const r=metodo.value==='noroeste' ? resolverNoroeste(c,o,d) : resolverCostoMinimo(c,o,d);
      const filas=r.a.map((f,i)=>[os[i],...f.map(formato)]);
      mostrarTabla(metodo.value==='noroeste'?'Asignaciones — Esquina Noroeste':'Asignaciones — Costo Mínimo', ['Origen',...ds], filas, `Costo total: $${formato(r.total)}`);
    } else {
      const os=nombres('agentes','agente'), ds=nombres('tareas','tarea'), c=matriz('matrizHungara');
      validarMatriz(c,os.length,ds.length);
      const r=resolverHungaro(c);
      const filas=r.asignaciones.map((j,i)=>[os[i],j>=0?ds[j]:'Sin asignación',j>=0?formato(c[i][j]):'—']);
      mostrarTabla('Asignaciones — Método Húngaro', ['Agente','Tarea','Costo'], filas, `Costo total mínimo: $${formato(r.total)}`);
    }
  } catch (e) { mostrarError(e.message || 'No fue posible calcular. Revisa los datos.'); }
}
function limpiar() {
  formulario.querySelectorAll('textarea').forEach(x=>x.value='');
  resultado.className='resultado-vacio';
  resultado.textContent='Todavía no se ha realizado ningún cálculo.';
}
metodo.addEventListener('change',renderizarFormulario);
document.getElementById('calcular').addEventListener('click',calcular);
document.getElementById('limpiar').addEventListener('click',limpiar);
renderizarFormulario();
