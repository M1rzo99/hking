import { Asset } from 'expo-asset';
import { Directory, File, Paths } from 'expo-file-system';

import { mapFiles, mapVersion } from './files';

/**
 * Xarita fayllarini ilova ichidan doimiy papkaga ko'chiradi (bir marta, internetsiz).
 * MapLibre shrift va belgilarni nomi bo'yicha qidiradi, shuning uchun nomlar aynan saqlanadi.
 */
export async function installMap(): Promise<string> {
  const root = new Directory(Paths.document, 'map');
  const marker = new File(root, 'version.txt');
  if (marker.exists && marker.textSync() === mapVersion) {
    return root.uri;
  }
  if (root.exists) {
    root.delete();
  }
  for (const [path, module] of Object.entries(mapFiles)) {
    const { localUri } = await Asset.fromModule(module).downloadAsync();
    if (!localUri) {
      throw new Error(`Map file is missing: ${path}`);
    }
    const target = new File(root, ...path.split('/'));
    target.parentDirectory.create({ intermediates: true, idempotent: true });
    new File(localUri).copySync(target, { overwrite: true });
  }
  // Belgi oxirida yoziladi: ko'chirish yarmida uzilsa, keyingi safar qaytadan boshlanadi
  marker.write(mapVersion);
  return root.uri;
}
