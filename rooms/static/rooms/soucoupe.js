/* Soucoupe QueenChessMeta dans #king (three.js r128 + GLTFLoader) */
(function () {
  "use strict";
  var box = document.getElementById("king");
  if (!box || !window.THREE || !THREE.GLTFLoader) return;   // le ♚ en texte reste affiché

  function toile(w, h, dessin) {
    var c = document.createElement("canvas"); c.width = w; c.height = h;
    dessin(c.getContext("2d"));
    var t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding;
    return t;
  }

  try {
    var w = box.clientWidth || 260, h = box.clientHeight || 180;
    var renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2) * 1.25);
    renderer.setSize(w, h, false);
    renderer.outputEncoding = THREE.sRGBEncoding;

    var scene = new THREE.Scene();
    var camera = new THREE.PerspectiveCamera(30, w / h, 0.1, 80);
    camera.position.set(0, 0.2, 8);
    camera.lookAt(0, 0.2, 0);
    camera.fov = 2 * Math.atan(Math.max(1.55, 2.2 / (w / h)) / 8) * 180 / Math.PI;
    camera.updateProjectionMatrix();

    // Reflets « métal » : un petit décor lumineux invisible
    var studio = new THREE.Scene();
    studio.background = new THREE.Color(0x56627a);
    [[0, 8, 3, 0xffffff], [-8, 1, 4, 0xbcd4ff], [8, 2, 2, 0xffffff], [0, -8, 2, 0x26324a]].forEach(function (p) {
      var m = new THREE.Mesh(new THREE.SphereGeometry(3, 16, 16), new THREE.MeshBasicMaterial({ color: p[3] }));
      m.position.set(p[0], p[1], p[2]); studio.add(m);
    });
    scene.environment = new THREE.PMREMGenerator(renderer).fromScene(studio, 0.04).texture;

    scene.add(new THREE.HemisphereLight(0xffffff, 0x26324a, 0.45));
    var key = new THREE.DirectionalLight(0xffffff, 0.8);
    key.position.set(-3, 5, 5);
    scene.add(key);

    function metal(color, rough) {
      return new THREE.MeshStandardMaterial({ color: color, metalness: 0.7, roughness: rough,
                                              flatShading: true, side: THREE.DoubleSide });
    }
    function plein(color) { return new THREE.MeshBasicMaterial({ color: color, side: THREE.DoubleSide }); }

    new THREE.GLTFLoader().load(box.getAttribute("data-model"), function (gltf) {
      var cavaliers = [];
      gltf.scene.traverse(function (o) {
        if (o.isPointLight) { o.intensity = 1.1; }
        if (!o.isMesh) return;
        var n = o.name;
        if (/^(knight|eye)/.test(n)) cavaliers.push(o);
        if (/^knight/.test(n)) o.material = metal(0x0b0d14, 0.45);
        else if (/^eye/.test(n)) o.material = plein(0xdbe8ff);
        else if (/^(name|trim_75)/.test(n)) o.visible = false;
        else if (/^dome/.test(n)) {
          // Seul le fond du dôme est dessiné : le cavalier noir reste net
          o.material = new THREE.MeshBasicMaterial({ color: 0x3f66a8, side: THREE.BackSide,
                                                     transparent: true, opacity: 0.55, depthWrite: false });
        }
        else if (/^(top|under)/.test(n)) o.material = metal(0x737c90, 0.3);
        else if (/^(rim|trim)/.test(n)) o.material = metal(0xd5dbe8, 0.18);
        else if (/^(deck|engine|seam|socket)/.test(n)) o.material = metal(0x3e475c, 0.35);
        else if (/^glow/.test(n)) o.material = plein(0x8fd0ff);
        else if (/^light/.test(n)) {
          o.material = plein(o.material.emissive.clone());   // couleur d’origine : bleu, jaune, rouge, vert
          o.geometry = o.geometry.clone();
          o.geometry.computeBoundingBox();
          var c = o.geometry.boundingBox.getCenter(new THREE.Vector3());
          o.geometry.translate(-c.x, -c.y, -c.z).scale(1.7, 0.9, 1.7);
          o.position.copy(c);
        }
      });

      // Position fixe et inclinée, comme sur le dessin
      var tilt = gltf.scene.getObjectByName("inclinaison");
      if (tilt) tilt.rotation.set(0, 0, 0);
      var pivot = new THREE.Group();
      pivot.add(gltf.scene);
      pivot.rotation.set(-0.13, 0, 0.09);
      scene.add(pivot);

      // Le cavalier (CavalierEchec3D) : dans le dôme, tête tournée vers la droite
      cavaliers.forEach(function (o) { o.visible = false; });     // ancien cavalier masqué
      new THREE.GLTFLoader().load(box.getAttribute("data-cavalier"), function (k) {
        k.scene.traverse(function (o) { if (o.isMesh) {
          o.material = new THREE.MeshStandardMaterial({ color: 0xb9c2d3, metalness: 0.95, roughness: 0.22,
            normalMap: o.material.normalMap || null, emissive: 0x05070d, envMapIntensity: 0.85 });
        } });   // argenté
        var boite = new THREE.Box3().setFromObject(k.scene);
        var taille = boite.getSize(new THREE.Vector3()), centre = boite.getCenter(new THREE.Vector3());
        var echelle = 0.98 / taille.y;
        k.scene.position.set(-centre.x, -boite.min.y, -centre.z);
        var cavalier = new THREE.Group();
        cavalier.add(k.scene);
        cavalier.scale.set(echelle, echelle, echelle);
        cavalier.position.y = 0.32;
        cavalier.rotation.y = Math.PI - 0.25;
        pivot.add(cavalier);
      }, undefined, function (err) { console.error("Cavalier non chargé :", err); });

      // Lumières autour du cavalier : une de face, une par derrière, et un halo
      var devant = new THREE.PointLight(0xffffff, 0.45, 2.6);
      devant.position.set(0.7, 1.1, 0.8);
      var derriere = new THREE.PointLight(0x66c4ff, 1.4, 2.2);
      derriere.position.set(-0.5, 0.7, -0.6);
      var aura = new THREE.Sprite(new THREE.SpriteMaterial({ depthWrite: false, blending: THREE.AdditiveBlending,
        map: toile(128, 128, function (g) {
          var d = g.createRadialGradient(64, 64, 0, 64, 64, 64);
          d.addColorStop(0, "rgba(120,200,255,.7)"); d.addColorStop(0.45, "rgba(80,160,255,.4)");
          d.addColorStop(1, "rgba(40,110,255,0)");
          g.fillStyle = d; g.fillRect(0, 0, 128, 128);
        }) }));
      aura.position.set(0, 0.72, -0.35);
      aura.scale.set(1.7, 1.7, 1);
      pivot.add(devant, derriere, aura);

      // Halo bleu sous le réacteur
      var halo = new THREE.Sprite(new THREE.SpriteMaterial({ depthWrite: false, blending: THREE.AdditiveBlending,
        map: toile(128, 128, function (g) {
          var d = g.createRadialGradient(64, 64, 0, 64, 64, 64);
          d.addColorStop(0, "rgba(120,200,255,.9)"); d.addColorStop(1, "rgba(40,110,255,0)");
          g.fillStyle = d; g.fillRect(0, 0, 128, 128);
        }) }));
      halo.position.set(0, -1.02, 0.3);
      halo.scale.set(1.9, 0.8, 1);
      pivot.add(halo);

      // Le nom, écrit tout autour de la ceinture : il tourne avec la soucoupe
      var texte = toile(2048, 96, function (g) {
        g.fillStyle = "#0d2f6e"; g.fillRect(0, 0, 2048, 96);
        g.fillStyle = "#cfe6ff"; g.fillRect(0, 0, 2048, 5); g.fillRect(0, 91, 2048, 5);
        g.font = "bold 76px 'Segoe UI', Arial, sans-serif";
        g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#ffffff";
        g.fillText("QueenChessMeta", 512, 51, 900);
        g.fillText("QueenChessMeta", 1536, 51, 900);
        g.beginPath(); g.arc(1024, 48, 9, 0, 7); g.arc(0, 48, 9, 0, 7); g.arc(2048, 48, 9, 0, 7); g.fill();
      });
      texte.anisotropy = renderer.capabilities.getMaxAnisotropy();
      var ceinture = new THREE.Mesh(new THREE.CylinderGeometry(1.28, 1.28, 0.36, 96, 1, true),
                                    new THREE.MeshBasicMaterial({ map: texte }));
      ceinture.position.y = 0.17;
      (gltf.scene.getObjectByName("rotation") || gltf.scene).add(ceinture);

      var mixer = new THREE.AnimationMixer(gltf.scene);
      gltf.animations.forEach(function (clip) { mixer.clipAction(clip).play(); });

      box.textContent = "";
      box.style.filter = "drop-shadow(0 0 12px rgba(120,190,255,.5))";
      box.appendChild(renderer.domElement);

      var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      var clock = new THREE.Clock(), time = 0;
      (function tick() {
        var dt = clock.getDelta();
        if (!reduce) {
          time += dt;
          mixer.update(dt);                                        // la soucoupe tourne
          pivot.position.y = 0.04 * Math.sin(time * 1.6);          // léger flottement
        }
        renderer.render(scene, camera);
        requestAnimationFrame(tick);
      })();
    }, undefined, function (err) { console.error("Soucoupe non chargée :", err); });
  } catch (e) { console.error(e); }
})();
