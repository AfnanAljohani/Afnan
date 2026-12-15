/* /join: the club robot as a glossy, iridescent 3D object that turns toward the cursor.
   Loaded only on this page. Phones, low-power devices and reduced motion keep the still SVG. */
const box = document.querySelector('.join-art');
const canvas = document.getElementById('bot3d');
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const phone = matchMedia('(max-width: 700px)').matches;
const weak = (navigator.deviceMemory || 8) <= 1;

if (box && canvas && !reduced && !phone && !weak) start().catch(() => {});

async function start(){
  const THREE = await import('/vendor/three.module.min.js');
  const {RoundedBoxGeometry} = await import('/vendor/RoundedBoxGeometry.js');
  const {RoomEnvironment} = await import('/vendor/RoomEnvironment.js');

  const renderer = new THREE.WebGLRenderer({canvas, antialias: true, alpha: true, powerPreference: 'high-performance'});
  renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture;
  const camera = new THREE.PerspectiveCamera(32, 1, .1, 100);
  camera.position.set(0, .35, 9.2);

  const shell = new THREE.MeshPhysicalMaterial({
    color: 0x0c2748, metalness: .45, roughness: .14, clearcoat: 1, clearcoatRoughness: .06,
    iridescence: 1, iridescenceIOR: 1.7, iridescenceThicknessRange: [180, 820], envMapIntensity: 1.35,
  });
  const visor = new THREE.MeshPhysicalMaterial({color: 0x04101f, metalness: .2, roughness: .05, clearcoat: 1, transmission: 0, envMapIntensity: 1.6});
  const glowT = new THREE.MeshStandardMaterial({color: 0x3fd6cf, emissive: 0x3fd6cf, emissiveIntensity: 2.2});
  const glowO = new THREE.MeshStandardMaterial({color: 0xf26b3a, emissive: 0xf26b3a, emissiveIntensity: 2.4});
  const white = new THREE.MeshStandardMaterial({color: 0xe8f3ff, emissive: 0xbfeeff, emissiveIntensity: .9});

  const bot = new THREE.Group(); scene.add(bot);
  const head = new THREE.Mesh(new RoundedBoxGeometry(2.6, 2.0, 1.7, 8, .5), shell); head.position.y = .9; bot.add(head);
  const face = new THREE.Mesh(new RoundedBoxGeometry(2.0, 1.15, .2, 6, .1), visor); face.position.set(0, .88, .8); bot.add(face);
  for (const x of [-.45, .45]) {
    const eye = new THREE.Mesh(new THREE.SphereGeometry(.15, 32, 16), white); eye.position.set(x, .95, .93); bot.add(eye);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(.27, .045, 16, 48), glowT); ring.position.set(x, .95, .92); bot.add(ring);
  }
  /* the little circuit between the eyes: a pentagon of glowing nodes */
  const nodes = [[0, 1.2], [.3, .62], [-.3, .62]];
  for (const [x, y] of nodes) { const n = new THREE.Mesh(new THREE.SphereGeometry(.06, 16, 8), white); n.position.set(x, y, .93); bot.add(n); }
  const pent = [[-.45, .95], [0, 1.2], [.45, .95], [.3, .62], [-.3, .62], [-.45, .95]].map(([x, y]) => new THREE.Vector3(x, y, .93));
  bot.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pent, false, 'catmullrom', 0), 64, .018, 8), white));
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(.05, .05, .55, 16), shell); stem.position.y = 2.15; bot.add(stem);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(.17, 32, 16), glowO); tip.position.y = 2.5; bot.add(tip);
  for (const s of [-1, 1]) {
    const ear = new THREE.Mesh(new THREE.CylinderGeometry(.22, .22, .22, 32), shell); ear.rotation.z = Math.PI/2; ear.position.set(s*1.4, .9, 0); bot.add(ear);
    const dot = new THREE.Mesh(new THREE.SphereGeometry(.12, 24, 12), glowT); dot.position.set(s*1.55, .9, 0); bot.add(dot);
  }
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(.42, .55, .45, 32), shell); neck.position.y = -.3; bot.add(neck);
  const body = new THREE.Mesh(new RoundedBoxGeometry(3.6, 1.9, 1.9, 8, .7), shell); body.position.y = -1.45; bot.add(body);
  const chest = new THREE.Mesh(new THREE.SphereGeometry(.16, 24, 12), glowT); chest.position.set(0, -1.1, .96); bot.add(chest);

  const rimA = new THREE.PointLight(0x3fd6cf, 40, 20); rimA.position.set(-4, 2, 3); scene.add(rimA);
  const rimB = new THREE.PointLight(0xff5fa8, 26, 20); rimB.position.set(4, 1, 2.5); scene.add(rimB);
  const top = new THREE.DirectionalLight(0xffffff, 1.4); top.position.set(1, 5, 4); scene.add(top);
  scene.add(new THREE.AmbientLight(0x6f8fb8, .35));

  let tx = 0, ty = 0;
  addEventListener('pointermove', e => { tx = (e.clientX / innerWidth - .5); ty = (e.clientY / innerHeight - .5); }, {passive: true});
  const size = () => { const w = box.clientWidth, h = box.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); };
  size(); addEventListener('resize', size, {passive: true});

  let visible = true;
  new IntersectionObserver(([en]) => { visible = en.isIntersecting; }).observe(box);
  const clock = new THREE.Clock();
  renderer.setAnimationLoop(() => {
    if (!visible || document.hidden) return;
    const t = clock.getElapsedTime();
    bot.rotation.y += ((-tx*.9 + Math.sin(t*.5)*.08) - bot.rotation.y)*.06;
    bot.rotation.x += ((ty*.35) - bot.rotation.x)*.06;
    bot.position.y = Math.sin(t*1.2)*.08;
    tip.material.emissiveIntensity = 1.8 + Math.sin(t*3)*.8;
    rimB.position.x = 4*Math.cos(t*.4); rimB.position.z = 2.5 + Math.sin(t*.4);
    renderer.render(scene, camera);
  });
  box.classList.add('live');
}
