import * as THREE from './three.module.min.js';

const vuelta = 2 * Math.PI;
const lados = 24;

// Dos familias de fibras diagonales. En cada cruce se alterna la fibra superior.
function altura(u, v) {
  const a = 2 * (u + v), b = 2 * (u - v);
  const ca = Math.cos(Math.PI * a), cb = Math.cos(Math.PI * b);
  const cruce = ca * cb;
  const fibra = (fase, cresta, alza) =>
    cresta * cresta * (0.68 + alza + 0.055 * Math.cos(vuelta * 3 * fase));
  return Math.max(fibra(a, ca, 0.26 * cruce), fibra(b, cb, -0.26 * cruce));
}

function mapasDeTrenza() {
  const n = 128;
  const color = new Uint8Array(4 * n * n), normal = new Uint8Array(color.length);
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const u = x / n, v = y / n, d = 1 / n;
      const dx = (altura(u - d, v) - altura(u + d, v)) / (2 * d);
      const dy = (altura(u, v - d) - altura(u, v + d)) / (2 * d);
      const nz = 15, len = Math.hypot(dx, dy, nz);
      const i = 4 * (y * n + x), tono = Math.round(215 + 40 * altura(u, v));
      color.set([tono, tono, tono, 255], i);
      normal.set([dx, dy, nz].map(k => Math.round(127.5 * (1 + k / len))).concat(255), i);
    }
  }
  function mapa(datos) {
    const t = new THREE.DataTexture(datos, n, n);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.magFilter = THREE.LinearFilter;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    t.generateMipmaps = true;
    t.needsUpdate = true;
    return t;
  }
  const map = mapa(color);
  map.colorSpace = THREE.SRGBColorSpace;
  return {map, normalMap: mapa(normal)};
}

// Cada anillo pasa por una muestra original. El transporte paralelo mueve el
// marco transversal con la tangente sin introducir giros en los puntos de inflexión.
function tubo(pts, radio, cerrado) {
  const total = pts.length, s = [0], tangentes = [], normales = [];
  const unidad = (a,b) => new THREE.Vector3().subVectors(b,a).normalize();
  for (let i = 0; i < total; i++) {
    const p = pts[i];
    if (i) s.push(s[i-1] + p.distanceTo(pts[i-1]));
    const anterior = pts[i-1] || (cerrado ? pts[total-1] : null);
    const siguiente = pts[i+1] || (cerrado ? pts[0] : null);
    const entra = anterior && unidad(anterior,p), sale = siguiente && unidad(p,siguiente);
    const t = entra && sale ? entra.clone().add(sale) : (sale || entra).clone();
    tangentes.push(t.lengthSq() < 1e-10 ? sale : t.normalize());
  }
  const t0 = tangentes[0];
  const ref = Math.abs(t0.z) < 0.985 ? new THREE.Vector3(0,0,1) : new THREE.Vector3(0,1,0);
  normales.push(ref.addScaledVector(t0,-ref.dot(t0)).normalize());
  const giro = new THREE.Quaternion();
  function transportar(n,a,b) {
    return n.clone().applyQuaternion(giro.setFromUnitVectors(a,b));
  }
  for (let i = 1; i < total; i++) {
    normales.push(transportar(normales[i-1], tangentes[i-1], tangentes[i]));
  }
  let longitud = s.at(-1), ajuste = 0;
  if (cerrado) {
    longitud += pts.at(-1).distanceTo(pts[0]);
    const fin = transportar(normales.at(-1), tangentes.at(-1), t0);
    ajuste = Math.atan2(t0.dot(fin.clone().cross(normales[0])), fin.dot(normales[0]));
  }

  const pos = [], nor = [], uv = [], indices = [];
  const anillos = total + (cerrado ? 1 : 0), stride = lados + 1;
  const paso = vuelta * radio / 4;
  // Cierra la costura de la textura en un número entero de repeticiones.
  const frecuencia = cerrado ? Math.max(1,Math.round(longitud/paso)) / longitud : 1/paso;
  const radial = new THREE.Vector3();
  for (let i = 0; i < anillos; i++) {
    const k = i % total, arco = i === total ? longitud : s[k];
    const n = normales[k].clone();
    if (cerrado && i !== total) n.applyAxisAngle(tangentes[k], ajuste * arco / longitud);
    const binormal = new THREE.Vector3().crossVectors(tangentes[k],n).normalize();
    for (let j = 0; j <= lados; j++) {
      const ang = vuelta * j / lados;
      radial.copy(n).multiplyScalar(Math.cos(ang)).addScaledVector(binormal,Math.sin(ang));
      pos.push(pts[k].x + radio*radial.x, pts[k].y + radio*radial.y, pts[k].z + radio*radial.z);
      nor.push(radial.x,radial.y,radial.z);
      uv.push(4*j/lados, arco*frecuencia);
      if (i + 1 < anillos && j < lados) {
        const a = i*stride+j, b = a+stride;
        indices.push(a,a+1,b, a+1,b+1,b);
      }
    }
  }
  const cuerpo = indices.length;
  if (!cerrado) {
    for (const k of [0,total-1]) {
      const centro = pos.length/3, signo = k === 0 ? -1 : 1, t = tangentes[k];
      pos.push(pts[k].x,pts[k].y,pts[k].z);
      nor.push(signo*t.x,signo*t.y,signo*t.z);
      uv.push(0.5,0.5);
      for (let j = 0; j <= lados; j++) {
        const b = 3 * (k*stride+j);
        pos.push(pos[b],pos[b+1],pos[b+2]);
        nor.push(signo*t.x,signo*t.y,signo*t.z);
        uv.push(0.5,0.5);
        if (j < lados) {
          const a = centro+j+1;
          if (signo < 0) indices.push(centro,a+1,a);
          else indices.push(centro,a,a+1);
        }
      }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));
  g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
  g.setIndex(indices);
  g.addGroup(0,cuerpo,0);
  if (!cerrado) g.addGroup(cuerpo,indices.length-cuerpo,1);
  return g;
}

export function preparar(datos, salida) {
  const gpu = new THREE.WebGLRenderer({alpha:true, antialias:true});
  gpu.setSize(datos.size*2,datos.size*2,false);
  gpu.setClearColor(0,0);
  gpu.shadowMap.enabled = true;
  gpu.shadowMap.type = THREE.PCFSoftShadowMap;
  salida.width = salida.height = datos.size;
  const pincel = salida.getContext('2d');
  pincel.imageSmoothingQuality = 'high';

  const escena = new THREE.Scene(), cuerdas = new THREE.Group();
  escena.add(cuerdas);
  // Solo se ajusta la profundidad de recorte y la cobertura de la luz.
  // La cámara conserva la proyección [-200,200] en ambos ejes de la imagen.
  let alcance = 225;
  for (const f of datos.frames) for (const h of f.strands) {
    for (const [x,y,z] of h.pts) alcance = Math.max(alcance, Math.hypot(x-200,y-200,z)+(h.radius ?? datos.radius)+4);
  }
  const cam = new THREE.OrthographicCamera(-200,200,200,-200,0.1,6*alcance);
  cam.position.z = 3*alcance;
  escena.add(new THREE.HemisphereLight(0xfffaf2,0xb4c8d6,1.0));
  const luz = new THREE.DirectionalLight(0xfff5e9,2.45);
  luz.position.set(-0.62,0.90,1.24).normalize().multiplyScalar(3*alcance);
  luz.castShadow = true;
  luz.shadow.mapSize.set(2048,2048);
  Object.assign(luz.shadow.camera,{left:-alcance,right:alcance,top:alcance,bottom:-alcance,near:0.1,far:6*alcance});
  luz.shadow.camera.updateProjectionMatrix();
  luz.shadow.normalBias = 0.16;
  luz.shadow.bias = -0.000055;
  escena.add(luz);
  const relleno = new THREE.DirectionalLight(0xe1edff,0.36);
  relleno.position.set(1,-0.15,0.45);
  escena.add(relleno);

  let trenza, anterior;
  const materiales = new Map();
  function material(color,textura) {
    const clave = color + textura;
    if (!materiales.has(clave)) {
      const m = new THREE.MeshStandardMaterial({color,roughness:textura === 'braid' ? 0.65 : 0.43});
      if (textura === 'braid') Object.assign(m,trenza ||= mapasDeTrenza());
      materiales.set(clave,m);
    }
    return materiales.get(clave);
  }
  function limpiar() {
    for (const m of cuerdas.children) m.geometry.dispose();
    cuerdas.clear();
  }
  return {
    pintar(indice,angulo) {
      if (indice !== anterior) {
        limpiar();
        for (const h of datos.frames[indice].strands) {
          const pts = [];
          for (const [x,y,z] of h.pts) {
            const p = new THREE.Vector3(x-200,200-y,z);
            if (!pts.length || p.distanceToSquared(pts.at(-1)) > 1e-14) pts.push(p);
          }
          if (!pts.length) continue;
          const cerrado = pts.length > 3 && pts[0].distanceToSquared(pts.at(-1)) < 1e-14;
          if (cerrado) pts.pop();
          const r = h.radius ?? datos.radius, textura = h.texture ?? datos.texture;
          const cara = material(h.color,textura), tapa = material(h.color,'smooth');
          const punto = pts.length === 1;
          const g = punto ? new THREE.SphereGeometry(r,lados,12) : tubo(pts,r,cerrado);
          const m = new THREE.Mesh(g,punto ? tapa : [cara,tapa]);
          if (punto) m.position.copy(pts[0]);
          m.castShadow = m.receiveShadow = true;
          cuerdas.add(m);
        }
        anterior = indice;
      }
      cuerdas.rotation.y = angulo;
      gpu.render(escena,cam);
      pincel.clearRect(0,0,salida.width,salida.height);
      pincel.drawImage(gpu.domElement,0,0,salida.width,salida.height);
    },
    liberar() {
      limpiar();
      for (const m of materiales.values()) m.dispose();
      if (trenza) { trenza.map.dispose(); trenza.normalMap.dispose(); }
      luz.shadow.map?.dispose();
      gpu.dispose();
      gpu.forceContextLoss();
    }
  };
}
