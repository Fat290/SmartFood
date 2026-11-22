// Photo checks before POST /vision/scans, mirroring the backend (body limit 10 MB, JPEG / PNG / WebP, 1920 px):
// a wrong file is refused here instead of after a 10 MB upload over a phone connection
export const PHOTO_TYPES = ["image/jpeg", "image/png", "image/webp"];
const MAX_BYTES = 10 * 1024 * 1024;
const COMPRESS_OVER = 2 * 1024 * 1024;
const MAX_SIDE = 1920;

/** The file to upload, or why not: "type" (not JPEG / PNG / WebP, or unreadable), "size" (still over 10 MB).
 * A photo over 2 MB is redrawn on a canvas at most 1920 px a side as JPEG (which also drops its EXIF). */
export async function preparePhoto(file: File): Promise<File | "type" | "size"> {
  if (!PHOTO_TYPES.includes(file.type)) return "type";
  if (file.size <= COMPRESS_OVER) return file;
  let bitmap: ImageBitmap;
  try {
    bitmap = await createImageBitmap(file, { imageOrientation: "from-image" });
  } catch {
    return "type";
  }
  const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext("2d")?.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  const blob = await new Promise<Blob | null>((done) => canvas.toBlob(done, "image/jpeg", 0.85));
  if (!blob) return file.size <= MAX_BYTES ? file : "size";
  if (blob.size > MAX_BYTES) return "size";
  return new File([blob], file.name.replace(/\.\w+$/, "") + ".jpg", { type: "image/jpeg" });
}
