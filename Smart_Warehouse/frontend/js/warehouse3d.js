import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const host = document.getElementById('warehouseCanvas');
if (host) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf4f8fc);
  scene.fog = new THREE.Fog(0xf4f8fc, 48, 92);

  const camera = new THREE.PerspectiveCamera(38, host.clientWidth / host.clientHeight, 0.1, 300);
  camera.position.set(32, 28, 38);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
  renderer.setSize(host.clientWidth, host.clientHeight);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  host.appendChild(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.06;
  controls.target.set(0, 4, 0);
  controls.minDistance = 18;
  controls.maxDistance = 70;
  controls.maxPolarAngle = Math.PI / 2.08;

  scene.add(new THREE.HemisphereLight(0xffffff, 0x90a4b8, 2.1));
  const sun = new THREE.DirectionalLight(0xffffff, 3.2);
  sun.position.set(18, 38, 20);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -35; sun.shadow.camera.right = 35;
  sun.shadow.camera.top = 35; sun.shadow.camera.bottom = -35;
  scene.add(sun);

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(62, 46), new THREE.MeshStandardMaterial({ color: 0xeaf1f8, roughness: 0.72 }));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);

  const grid = new THREE.GridHelper(62, 31, 0xb7cbe0, 0xd7e3ef);
  grid.position.y = 0.015;
  scene.add(grid);

  const zoneColors = { A: 0xef4444, B: 0x10b981, C: 0x06b6d4, D: 0x2563eb };
  const zoneData = {
    A: { name: 'Zone A · Critical', occupancy: '72%', status: 'Attention required', stock: 'Critical inventory' },
    B: { name: 'Zone B · Healthy', occupancy: '88%', status: 'Operating normally', stock: 'Healthy inventory' },
    C: { name: 'Zone C · Normal', occupancy: '64%', status: 'Balanced capacity', stock: 'Normal inventory' },
    D: { name: 'Zone D · Available', occupancy: '58%', status: 'Space available', stock: 'Available capacity' }
  };

  const zoneObjects = [];
  function makeZone(name, cx, cz, w, d) {
    const zone = new THREE.Mesh(new THREE.BoxGeometry(w, 0.08, d), new THREE.MeshStandardMaterial({ color: zoneColors[name], transparent: true, opacity: 0.10, emissive: zoneColors[name], emissiveIntensity: 0.14 }));
    zone.position.set(cx, 0.06, cz);
    zone.userData.zone = name;
    zone.receiveShadow = true;
    scene.add(zone); zoneObjects.push(zone);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(zone.geometry), new THREE.LineBasicMaterial({ color: zoneColors[name], transparent: true, opacity: 0.72 }));
    edge.position.copy(zone.position);
    scene.add(edge);
  }
  makeZone('A', -16, -9, 22, 18); makeZone('B', 16, -9, 22, 18);
  makeZone('C', -16, 10, 22, 18); makeZone('D', 16, 10, 22, 18);

  const wallMat = new THREE.MeshStandardMaterial({ color: 0xfafcff, roughness: 0.45 });
  const steelMat = new THREE.MeshStandardMaterial({ color: 0x6d8297, metalness: 0.45, roughness: 0.35 });
  const backWall = new THREE.Mesh(new THREE.BoxGeometry(62, 10, 0.35), wallMat); backWall.position.set(0, 5, -22.8); backWall.receiveShadow = true; scene.add(backWall);

  const rackCenters = [-19, -7, 7, 19];
  const rackRows = [-13, 0, 13];
  const boxColors = [0x93c5fd, 0x67e8f9, 0x6ee7b7, 0xfbbf24, 0xfda4af, 0xa78bfa];

  function makeRack(x, z, zone) {
    const rackGroup = new THREE.Group(); rackGroup.position.set(x, 0, z);
    const postGeo = new THREE.BoxGeometry(.18, 7.2, .18);
    const shelfGeo = new THREE.BoxGeometry(8.8, .16, 2.1);
    [-4.15, 4.15].forEach(px => [-.9, .9].forEach(pz => { const p = new THREE.Mesh(postGeo, steelMat); p.position.set(px, 3.6, pz); p.castShadow = true; rackGroup.add(p); }));
    [1.4, 3.7, 6.0].forEach(py => { const s = new THREE.Mesh(shelfGeo, steelMat); s.position.set(0, py, 0); s.castShadow = true; s.receiveShadow = true; rackGroup.add(s); });
    for (let level = 0; level < 3; level++) {
      for (let col = 0; col < 7; col++) {
        if (Math.random() < 0.12) continue;
        const box = new THREE.Mesh(new THREE.BoxGeometry(1.05, 1.18, 1.58), new THREE.MeshStandardMaterial({ color: boxColors[(level + col + zone) % boxColors.length], roughness: 0.55 }));
        box.position.set(-3.52 + col * 1.17, 1.0 + level * 2.3, 0);
        box.castShadow = true; box.receiveShadow = true;
        rackGroup.add(box);
      }
    }
    scene.add(rackGroup);
  }
  let zoneIndex = 0;
  rackRows.forEach((z, ri) => rackCenters.forEach((x, ci) => {
    if (z === 0 && (ci === 0 || ci === 3)) return;
    makeRack(x, z, zoneIndex++);
  }));

  // Loading docks
  [-22, -16, -10].forEach((x, i) => {
    const dock = new THREE.Mesh(new THREE.BoxGeometry(4.8, 3.8, 0.18), new THREE.MeshStandardMaterial({ color: i === 1 ? 0x2563eb : 0xbfe0ef, roughness: 0.5 }));
    dock.position.set(x, 1.9, 22.7); dock.castShadow = true; scene.add(dock);
  });

  // Conveyor belts
  [-3.8, 3.8].forEach(z => {
    const belt = new THREE.Mesh(new THREE.BoxGeometry(22, 0.55, 2.0), new THREE.MeshStandardMaterial({ color: 0x334155, metalness: 0.3, roughness: 0.35 }));
    belt.position.set(0, 0.65, z); belt.castShadow = true; belt.receiveShadow = true; scene.add(belt);
    for (let x = -9.5; x <= 9.5; x += 2.0) {
      const roller = new THREE.Mesh(new THREE.CylinderGeometry(.12, .12, 1.8, 12), new THREE.MeshStandardMaterial({ color: 0x94a3b8, metalness: 0.5 }));
      roller.rotation.z = Math.PI / 2; roller.position.set(x, 1.02, z); scene.add(roller);
    }
  });

  // Forklift
  function makeForklift(color) {
    const g = new THREE.Group();
    const body = new THREE.Mesh(new THREE.BoxGeometry(2.7, 1.2, 1.7), new THREE.MeshStandardMaterial({ color, roughness: 0.35 })); body.position.y = 1.15; body.castShadow = true; g.add(body);
    const mast = new THREE.Mesh(new THREE.BoxGeometry(.15, 3.7, 1.8), steelMat); mast.position.set(1.45, 2.05, 0); mast.castShadow = true; g.add(mast);
    [-1.1, 1.1].forEach(x => [-.75, .75].forEach(z => { const wheel = new THREE.Mesh(new THREE.CylinderGeometry(.38, .38, .22, 16), new THREE.MeshStandardMaterial({ color: 0x1e293b })); wheel.rotation.x = Math.PI / 2; wheel.position.set(x, .38, z); g.add(wheel); }));
    scene.add(g); return g;
  }
  const forklift = makeForklift(0xfbbf24); forklift.position.set(-8, 0, -3.8);

  // Robotic arm
  const robot = new THREE.Group();
  const robotBase = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.25, .7, 24), new THREE.MeshStandardMaterial({ color: 0xe2e8f0, roughness: 0.35 })); robotBase.position.y = .35; robotBase.castShadow = true; robot.add(robotBase);
  const armMat = new THREE.MeshStandardMaterial({ color: 0x2563eb, roughness: 0.35 });
  const arm1 = new THREE.Mesh(new THREE.BoxGeometry(.55, 3.2, .55), armMat); arm1.position.set(.4, 2.2, 0); arm1.rotation.z = -.35; arm1.castShadow = true; robot.add(arm1);
  const arm2 = new THREE.Mesh(new THREE.BoxGeometry(.45, 2.7, .45), armMat); arm2.position.set(1.45, 4.2, 0); arm2.rotation.z = .55; arm2.castShadow = true; robot.add(arm2);
  robot.position.set(12, 0, 5); scene.add(robot);

  // Autonomous mobile robots
  const amrs = [];
  [-1.5, 1.5].forEach((z, i) => { const amr = new THREE.Group(); const body = new THREE.Mesh(new THREE.BoxGeometry(2.0, .65, 1.4), new THREE.MeshStandardMaterial({ color: 0x06b6d4, emissive: 0x06b6d4, emissiveIntensity: 0.12 })); body.position.y=.55; body.castShadow=true; amr.add(body); amr.position.set(i ? -10 : 10,0,z+16); scene.add(amr); amrs.push(amr); });

  // Navigation paths
  const pathMat = new THREE.LineDashedMaterial({ color: 0x2563eb, dashSize: .7, gapSize: .5, transparent: true, opacity: .55 });
  [[-28,0,-2,28,0,-2],[-28,0,8,28,0,8],[0,0,-20,0,0,20]].forEach(p => { const g=new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(p[0],.08,p[2]),new THREE.Vector3(p[3],.08,p[5])]); const line=new THREE.Line(g,pathMat); line.computeLineDistances(); scene.add(line); });

  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  renderer.domElement.addEventListener('click', event => {
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((event.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((event.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    const hit = raycaster.intersectObjects(zoneObjects)[0];
    if (!hit) return;
    const name = hit.object.userData.zone;
    zoneObjects.forEach(obj => obj.material.opacity = obj.userData.zone === name ? 0.30 : 0.10);
    document.querySelectorAll('.zone-card').forEach(card => card.classList.toggle('active', card.dataset.zone === name));
    const panel = document.getElementById('zoneFloatingPanel');
    if (panel) { panel.innerHTML = `<span>SELECTED ZONE</span><strong>${zoneData[name].name}</strong><div><b>${zoneData[name].occupancy}</b><small>${zoneData[name].status}</small></div>`; panel.classList.add('visible'); }
  });

  document.querySelectorAll('.zone-card').forEach(card => card.addEventListener('click', () => {
    const name = card.dataset.zone;
    zoneObjects.forEach(obj => obj.material.opacity = obj.userData.zone === name ? 0.30 : 0.10);
    document.querySelectorAll('.zone-card').forEach(c => c.classList.toggle('active', c === card));
    const panel = document.getElementById('zoneFloatingPanel');
    if (panel) panel.innerHTML = `<span>SELECTED ZONE</span><strong>${zoneData[name].name}</strong><div><b>${zoneData[name].occupancy}</b><small>${zoneData[name].status}</small></div>`;
  }));

  const clock = new THREE.Clock();
  function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();
    forklift.position.x = -8 + Math.sin(t * 0.42) * 8;
    forklift.rotation.y = Math.cos(t * 0.42) > 0 ? 0 : Math.PI;
    amrs.forEach((amr, i) => { amr.position.x = (i ? -10 : 10) + Math.sin(t * .55 + i * Math.PI) * 7; amr.rotation.y = Math.sin(t * .55 + i * Math.PI) > 0 ? Math.PI / 2 : -Math.PI / 2; });
    arm1.rotation.z = -.35 + Math.sin(t * .9) * .12;
    arm2.rotation.z = .55 - Math.sin(t * .9) * .16;
    controls.update();
    renderer.render(scene, camera);
  }
  animate();

  document.getElementById('resetWarehouseCamera')?.addEventListener('click', () => { camera.position.set(32,28,38); controls.target.set(0,4,0); controls.update(); });
  document.getElementById('warehouseZoomIn')?.addEventListener('click', () => { camera.position.multiplyScalar(.86); controls.update(); });
  document.getElementById('warehouseZoomOut')?.addEventListener('click', () => { camera.position.multiplyScalar(1.14); controls.update(); });
  document.getElementById('warehouseFullscreen')?.addEventListener('click', () => { host.requestFullscreen?.(); });

  window.addEventListener('resize', () => { if (!host.clientWidth || !host.clientHeight) return; camera.aspect=host.clientWidth/host.clientHeight; camera.updateProjectionMatrix(); renderer.setSize(host.clientWidth,host.clientHeight); });
}
