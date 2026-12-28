import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const distDir = path.join(__dirname, 'dist');
const swPath = path.join(distDir, 'sw.js');
const assetsDir = path.join(distDir, 'assets');

try {
  // 1. Read dist/assets files
  if (!fs.existsSync(assetsDir)) {
    console.error('dist/assets directory does not exist. Run vite build first.');
    process.exit(1);
  }

  const assetFiles = fs.readdirSync(assetsDir);
  const precachePaths = assetFiles.map(file => `/assets/${file}`);

  console.log('Detected built assets to cache:', precachePaths);

  // 2. Read dist/sw.js
  if (!fs.existsSync(swPath)) {
    console.error('dist/sw.js does not exist.');
    process.exit(1);
  }

  let swContent = fs.readFileSync(swPath, 'utf8');

  // 3. Find the PRECACHE_ASSETS definition and replace/augment it
  // The original definition is:
  // const PRECACHE_ASSETS = [
  //   '/',
  //   '/index.html',
  //   '/favicon.svg',
  //   '/icons.svg',
  //   '/manifest.json'
  // ];

  // We can locate PRECACHE_ASSETS = [ ... ] and inject the files there.
  const regex = /(const PRECACHE_ASSETS\s*=\s*\[)([\s\S]*?)(\];)/;
  const match = swContent.match(regex);

  if (!match) {
    console.error('Could not find PRECACHE_ASSETS in sw.js');
    process.exit(1);
  }

  // Parse existing assets, filtering out empty lines or comments
  const existingAssetsStr = match[2];
  const existingAssets = existingAssetsStr
    .split(',')
    .map(line => line.trim().replace(/['",]/g, ''))
    .filter(Boolean);

  // Combine them and remove duplicates
  const allAssets = Array.from(new Set([...existingAssets, ...precachePaths]));
  
  // Format the new PRECACHE_ASSETS array
  const formattedAssets = allAssets.map(asset => `  '${asset}'`).join(',\n');
  const replacement = `${match[1]}\n${formattedAssets}\n${match[3]}`;

  swContent = swContent.replace(regex, replacement);

  // 4. Write back to dist/sw.js
  fs.writeFileSync(swPath, swContent, 'utf8');
  console.log('Successfully injected assets into dist/sw.js! All cached assets:');
  console.log(allAssets);
} catch (error) {
  console.error('Error in inject-assets.js:', error);
  process.exit(1);
}
