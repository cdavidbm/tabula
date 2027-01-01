// three.min.js: three 0.188.0 (MIT, LICENCIA.txt), solo con lo que usa esfera.js. Si hace falta algo más, se añade aquí y se rehace, en una carpeta
// aparte:  npm i three@0.188.0 && npx esbuild entrada.js --bundle --minify --format=iife --global-name=THREE --target=es2020 --outfile=three.min.js
export { WebGLRenderer, Scene, PerspectiveCamera, InstancedMesh, PlaneGeometry, SphereGeometry, BufferGeometry, BufferAttribute, TubeGeometry, CatmullRomCurve3, Mesh, LineSegments,
  LineBasicMaterial, MeshBasicMaterial, CanvasTexture, Color, Fog, Group, Matrix4, Vector2, Vector3, Raycaster, DoubleSide, LinearMipmapLinearFilter, SRGBColorSpace } from 'three';
export { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
