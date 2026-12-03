
import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js";

const container = document.getElementById("food-3d");

if (container) {
  const scene = new THREE.Scene();

  const camera = new THREE.PerspectiveCamera(
    45,
    container.clientWidth / container.clientHeight,
    0.1,
    100
  );
  camera.position.z = 8;

  const renderer = new THREE.WebGLRenderer({
    alpha: true,
    antialias: true
  });

  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  container.appendChild(renderer.domElement);

  scene.add(new THREE.AmbientLight(0xffffff, 2));

  const orangeLight = new THREE.PointLight(0xff6b18, 45);
  orangeLight.position.set(3, 3, 4);
  scene.add(orangeLight);

  const foodGroup = new THREE.Group();
  scene.add(foodGroup);

  // Create colorful 3D food-inspired objects.
  function addFoodShape(geometry, color, x, y, z, scale = 1) {
    const material = new THREE.MeshStandardMaterial({
      color,
      roughness: 0.35,
      metalness: 0.02
    });

    const object = new THREE.Mesh(geometry, material);
    object.position.set(x, y, z);
    object.scale.setScalar(scale);
    foodGroup.add(object);
    return object;
  }

  // Burger: bun, patty, cheese and bottom bun.
  addFoodShape(
    new THREE.CylinderGeometry(0.85, 0.85, 0.28, 48),
    0xf2a23a, 1.25, 0.35, 0, 0.8
  );

  addFoodShape(
    new THREE.CylinderGeometry(0.78, 0.78, 0.22, 48),
    0x56301c, 1.25, 0.10, 0, 0.8
  );

  addFoodShape(
    new THREE.CylinderGeometry(0.9, 0.9, 0.12, 48),
    0x4caf50, 1.25, 0.25, 0, 0.8
  );

  addFoodShape(
    new THREE.SphereGeometry(0.78, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2),
    0xffc15a, 1.25, 0.42, 0, 0.8
  );

  // Pizza: a golden round pizza with tomato-colored toppings.
  addFoodShape(
    new THREE.CylinderGeometry(0.75, 0.75, 0.12, 48),
    0xe99a35, -1.35, -0.55, 0, 0.85
  );

  addFoodShape(
    new THREE.CylinderGeometry(0.65, 0.65, 0.13, 48),
    0xe84b32, -1.35, -0.45, 0, 0.85
  );

  for (let i = 0; i < 7; i++) {
    const angle = (i / 7) * Math.PI * 2;
    addFoodShape(
      new THREE.SphereGeometry(0.12, 16, 12),
      0xffd45b,
      -1.35 + Math.cos(angle) * 0.42,
      -0.35,
      Math.sin(angle) * 0.42,
      0.8
    );
  }

  // Floating fries in a red carton.
  addFoodShape(
    new THREE.BoxGeometry(0.9, 0.7, 0.45),
    0xd9362b, 0, -1.35, 0, 0.9
  );

  for (let i = 0; i < 5; i++) {
    const fry = addFoodShape(
      new THREE.BoxGeometry(0.12, 0.8, 0.12),
      0xffd05a,
      -0.32 + i * 0.16,
      -0.85,
      0.05,
      0.9
    );
    fry.rotation.z = (i - 2) * 0.08;
  }

  // Tiny glowing particles.
  const particleGeometry = new THREE.BufferGeometry();
  const particlePositions = [];

  for (let i = 0; i < 100; i++) {
    particlePositions.push(
      (Math.random() - 0.5) * 9,
      (Math.random() - 0.5) * 6,
      (Math.random() - 0.5) * 3
    );
  }

  particleGeometry.setAttribute(
    "position",
    new THREE.Float32BufferAttribute(particlePositions, 3)
  );

  const particles = new THREE.Points(
    particleGeometry,
    new THREE.PointsMaterial({
      color: 0xffa044,
      size: 0.035,
      transparent: true,
      opacity: 0.8
    })
  );
  scene.add(particles);

  let mouseX = 0;
  let mouseY = 0;

  container.addEventListener("pointermove", (event) => {
    const rect = container.getBoundingClientRect();
    mouseX = ((event.clientX - rect.left) / rect.width - 0.5) * 0.35;
    mouseY = ((event.clientY - rect.top) / rect.height - 0.5) * 0.25;
  });

  function resizeScene() {
    const width = container.clientWidth;
    const height = container.clientHeight;
    if (!width || !height) return;

    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height);
  }

  window.addEventListener("resize", resizeScene);

  const clock = new THREE.Clock();

  function animate() {
    requestAnimationFrame(animate);

    const t = clock.getElapsedTime();
    foodGroup.rotation.y += (mouseX - foodGroup.rotation.y) * 0.05;
    foodGroup.rotation.x += (-mouseY - foodGroup.rotation.x) * 0.05;

    foodGroup.position.y = Math.sin(t * 1.5) * 0.22;
    particles.rotation.y = t * 0.15;

    renderer.render(scene, camera);
  }

  animate();
}
