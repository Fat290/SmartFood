"use client";

import { useEffect, useRef, useState, useSyncExternalStore, type FormEvent } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Barcode, Camera } from "lucide-react";
import { useTranslations } from "next-intl";
import { catalogLookupBarcodeOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { errorText } from "@/lib/auth";
import { useLabels } from "@/lib/i18n";
import { CATEGORIES, LOCATIONS, useFoodStore, type FoodLocation } from "@/store/useFoodStore";

// Barcode Detection API (Chromium on Android, ChromeOS and macOS; not Safari or Firefox): only the calls used here
type Detector = { detect(source: ImageBitmapSource): Promise<{ rawValue: string }[]> };
type DetectorClass = new (o: { formats: string[] }) => Detector;
const detectorClass = () => (typeof window !== "undefined" ? (window as unknown as { BarcodeDetector?: DetectorClass }).BarcodeDetector : undefined);
const noop = () => () => {};

const CODE = /^\d{8,14}$/;
/** EAN-8 / UPC-A / EAN-13 / GTIN-14 with a correct GS1 check digit; the backend checks the same (valid_gtin). */
const validGtin = (c: string) => {
  if (![8, 12, 13, 14].includes(c.length) || !CODE.test(c)) return false;
  const total = [...c.slice(0, -1)].reverse().reduce((sum, d, i) => sum + Number(d) * (i % 2 === 0 ? 3 : 1), 0);
  return (10 - (total % 10)) % 10 === Number(c.at(-1));
};
const TYPING_PAUSE = 600; // ms: a typed code is looked up once the typing stops, not at every digit
const BTN =
  "flex h-11 cursor-pointer items-center justify-center gap-2 rounded-full px-5 text-[14px] font-medium transition-[transform,background-color,opacity] active:scale-[0.97] disabled:cursor-wait disabled:opacity-60";

/**
 * Packaged food by barcode: read the code from a photo where the browser can (else type it), look the product up in
 * Open Food Facts, then the user types the best-before date from the pack. Packaged food is not judged from a photo,
 * so it is stored as Not checked.
 */
export function BarcodeAdd() {
  const t = useTranslations("barcode");
  const L = useLabels();
  const addFood = useFoodStore((s) => s.addFood);
  const canDetect = useSyncExternalStore(noop, () => !!detectorClass(), () => false);
  const file = useRef<HTMLInputElement>(null);
  const [code, setCode] = useState("");
  // The code to look up: follows `code` after a pause in typing, or at once when it was read from a photo
  const [settled, setSettled] = useState("");
  useEffect(() => {
    const id = setTimeout(() => setSettled(code), TYPING_PAUSE);
    return () => clearTimeout(id);
  }, [code]);
  const ready = settled === code && validGtin(code);
  const [reading, setReading] = useState(false);
  const [readError, setReadError] = useState<string | null>(null);
  const [added, setAdded] = useState<string | null>(null);
  const lookup = useQuery({ ...catalogLookupBarcodeOptions({ path: { code } }), enabled: ready, retry: false, staleTime: Infinity });
  const save = useMutation({ mutationFn: addFood, onSuccess: (_, food) => (setAdded(food.name), setCode("")) });
  const product = lookup.data;

  const readPhoto = async (f: File) => {
    const Cls = detectorClass();
    if (!Cls) return;
    setReading(true);
    setReadError(null);
    try {
      const found = await new Cls({ formats: ["ean_13", "ean_8", "upc_a", "upc_e"] }).detect(await createImageBitmap(f));
      const value = found.find((b) => validGtin(b.rawValue))?.rawValue;
      if (value) {
        setCode(value);
        setSettled(value);
      }
      else setReadError(t("noCode"));
    } catch {
      setReadError(t("readFailed"));
    } finally {
      setReading(false);
    }
  };

  const submit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const name = String(f.get("name")).trim();
    if (!name) return;
    save.mutate({
      name,
      category: String(f.get("category")),
      location: String(f.get("zone")) as FoodLocation,
      bestBefore: String(f.get("bestBefore")) || undefined,
      quantity: Number(f.get("quantity")) || 1,
      unit: "pcs",
      freshness: null,
    });
  };

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-col gap-2 rounded-2xl bg-tile p-3">
        <label htmlFor="barcode" className="flex items-center gap-2 text-[13px] font-medium leading-5">
          <Barcode size={18} strokeWidth={1.5} aria-hidden /> {t("label")}
        </label>
        <div className="flex gap-2">
          <input
            id="barcode"
            value={code}
            onChange={(e) => {
              setCode(e.target.value.replace(/\D/g, "").slice(0, 14));
              setAdded(null);
            }}
            inputMode="numeric"
            autoComplete="off"
            placeholder={t("placeholder")}
            className="field min-w-0 flex-1 font-mono tracking-wider"
          />
          {canDetect ? (
            <>
              <button type="button" disabled={reading} onClick={() => file.current?.click()} className={`${BTN} shrink-0 bg-ink px-4 text-white hover:bg-ink/85`}>
                <Camera size={18} strokeWidth={1.5} aria-hidden />
                {reading ? t("reading") : t("photo")}
              </button>
              <input
                ref={file}
                type="file"
                accept="image/*"
                capture="environment"
                hidden
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  e.target.value = "";
                  if (f) void readPhoto(f);
                }}
              />
            </>
          ) : null}
        </div>
        {!canDetect ? <p className="text-[12px] leading-4 text-body">{t("noCamera")}</p> : null}
        {readError ? (
          <p role="alert" className="text-[12px] leading-4 text-rotten-ink">
            {readError}
          </p>
        ) : null}
      </div>

      {added ? (
        <p role="status" className="rounded-2xl bg-fresh/10 px-3 py-2 text-[13px] leading-5 text-fresh-ink">
          {t("added", { name: added })}
        </p>
      ) : null}

      {settled === code && CODE.test(code) && !validGtin(code) ? (
        <p role="alert" className="rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] leading-5 text-rotten-ink">
          {t("invalid")}
        </p>
      ) : null}

      {ready ? (
        lookup.isPending ? (
          <p role="status" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">
            {t("lookingUp", { code })}
          </p>
        ) : (
          <form key={code} onSubmit={submit} className="flex flex-col gap-3 rounded-2xl bg-tile p-3">
            {product?.found ? (
              <div className="flex items-center gap-3">
                {product.image_url ? (
                  // eslint-disable-next-line @next/next/no-img-element -- a remote Open Food Facts thumbnail, not worth next/image config
                  <img src={product.image_url} alt="" className="size-14 shrink-0 rounded-lg bg-white object-contain" />
                ) : null}
                <p className="min-w-0 text-[12px] leading-4 text-body">
                  {t("found")}
                  {product.brand ? ` · ${product.brand}` : ""}
                  {product.quantity ? ` · ${product.quantity}` : ""}
                </p>
              </div>
            ) : (
              <p className="text-[12px] leading-4 text-body">
                {lookup.error ? errorText(lookup.error) : t("notFound")}
              </p>
            )}
            <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5">
              {t("name")}
              <input name="name" required maxLength={100} defaultValue={product?.name ?? ""} className="field" />
            </label>
            <div className="grid grid-cols-2 gap-2">
              <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5">
                {t("bestBefore")}
                <input name="bestBefore" type="date" className="field" />
              </label>
              <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5">
                {t("howMany")}
                <input name="quantity" type="number" min={1} max={99} defaultValue={1} className="field" />
              </label>
              <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5">
                {t("category")}
                <select name="category" defaultValue={product?.category ?? "Dry Goods"} className="field">
                  {CATEGORIES.map((c) => (
                    <option key={c} value={c}>
                      {L.category(c)}
                    </option>
                  ))}
                </select>
              </label>
              <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5">
                {t("keepIn")}
                <select name="zone" defaultValue={product?.category === "Dairy & Eggs" || product?.category === "Meat" ? "Fridge" : "Pantry"} className="field">
                  {LOCATIONS.map((l) => (
                    <option key={l} value={l}>
                      {L.zone(l)}
                    </option>
                  ))}
                </select>
              </label>
            </div>
            {save.error ? (
              <p role="alert" className="text-[12px] leading-4 text-rotten-ink">
                {errorText(save.error)}
              </p>
            ) : null}
            <button type="submit" disabled={save.isPending} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
              {t("add")}
            </button>
          </form>
        )
      ) : null}
    </div>
  );
}
