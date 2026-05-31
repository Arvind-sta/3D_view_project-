import React, { Suspense, useRef, useState, useEffect } from 'react';
import { Canvas, useFrame, useLoader } from '@react-three/fiber';
import { OrbitControls, Environment, ContactShadows, Html, Loader } from '@react-three/drei';
import { OBJLoader } from 'three/examples/jsm/loaders/OBJLoader.js';
import * as THREE from 'three';

interface CarViewerProps {
  modelUrl?: string;
  autoRotate?: boolean;
}

function OBJModel({ url, autoRotate }: { url: string; autoRotate: boolean }) {
  const groupRef = useRef<THREE.Group>(null);
  const obj = useLoader(OBJLoader, url);

  useEffect(() => {
    if (!obj) return;
    // Center and scale the model
    const box = new THREE.Box3().setFromObject(obj);
    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());
    const maxDim = Math.max(size.x, size.y, size.z);
    const scale = maxDim > 0 ? 4 / maxDim : 1;

    obj.position.sub(center);
    obj.scale.setScalar(scale);

    // Add point material for vertex-only OBJ (point cloud)
    obj.traverse((child) => {
      if (child instanceof THREE.Points) {
        child.material = new THREE.PointsMaterial({
          size: 0.03,
          vertexColors: true,
        });
      } else if (child instanceof THREE.Mesh) {
        if (!child.material || (child.material as THREE.MeshStandardMaterial).type === 'MeshStandardMaterial') {
          child.material = new THREE.MeshStandardMaterial({
            color: 0xaaaaaa,
            vertexColors: child.geometry.hasAttribute('color'),
          });
        }
      }
    });
  }, [obj]);

  useFrame((_, delta) => {
    if (groupRef.current && autoRotate) {
      groupRef.current.rotation.y += delta * 0.4;
    }
  });

  return <group ref={groupRef}><primitive object={obj} /></group>;
}

function PlaceholderBox({ autoRotate }: { autoRotate: boolean }) {
  const meshRef = useRef<THREE.Mesh>(null);
  useFrame((_, delta) => {
    if (meshRef.current && autoRotate) meshRef.current.rotation.y += delta * 0.4;
  });
  return (
    <mesh ref={meshRef}>
      <boxGeometry args={[2, 1, 4]} />
      <meshStandardMaterial color="#4a90d9" wireframe />
    </mesh>
  );
}

function LoadingOverlay() {
  return (
    <Html center>
      <div className="text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-2" />
        <p className="text-gray-600">Loading 3D model...</p>
      </div>
    </Html>
  );
}

function Scene({ modelUrl, autoRotate }: { modelUrl?: string; autoRotate: boolean }) {
  if (modelUrl) {
    return <OBJModel url={modelUrl} autoRotate={autoRotate} />;
  }
  return <PlaceholderBox autoRotate={autoRotate} />;
}

export const CarViewer: React.FC<CarViewerProps> = ({
  modelUrl,
  autoRotate = false,
}) => {
  const [rotate, setRotate] = useState(autoRotate);

  return (
    <div className="w-full h-full relative">
      <div className="absolute top-4 right-4 z-10 flex gap-2">
        <button
          onClick={() => setRotate(!rotate)}
          className={`rounded-lg px-3.5 py-2 text-sm font-medium shadow-lg backdrop-blur transition-colors ${
            rotate
              ? 'bg-brand-600 text-white hover:bg-brand-700'
              : 'bg-white/90 text-slate-700 hover:bg-white'
          }`}
        >
          {rotate ? '⏸ Stop rotation' : '↻ Auto rotate'}
        </button>
      </div>

      {/* Interaction hint */}
      <div className="pointer-events-none absolute bottom-4 left-1/2 z-10 -translate-x-1/2">
        <span className="rounded-full bg-slate-900/60 px-3 py-1.5 text-xs text-slate-200 backdrop-blur">
          Drag to orbit · Scroll to zoom · Right-drag to pan
        </span>
      </div>

      <Canvas
        camera={{ position: [0, 2, 8], fov: 50 }}
        className="w-full h-full bg-gradient-to-b from-gray-800 to-gray-900"
      >
        <Suspense fallback={<LoadingOverlay />}>
          <ambientLight intensity={0.8} />
          <spotLight position={[10, 10, 10]} angle={0.15} penumbra={1} intensity={1.5} castShadow />
          <pointLight position={[-10, -10, -10]} intensity={0.5} />

          <Scene modelUrl={modelUrl} autoRotate={rotate} />

          <ContactShadows position={[0, -2.5, 0]} opacity={0.3} scale={10} blur={2} far={5} />
          <Environment preset="city" />
          <OrbitControls enablePan enableZoom enableRotate minDistance={1} maxDistance={30} />
        </Suspense>
      </Canvas>

      <Loader />
    </div>
  );
};

export default CarViewer;
